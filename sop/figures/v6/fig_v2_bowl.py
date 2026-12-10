"""Picture 5 of the teaching doc (v1, 9 Dec 2026): the penalty on mixtures and on 0-1 choices, Example 1.

Same numbers as panels 5 and 6 of fig03_six_steps_v11.py (paper Figure 3), with the paths named L and O and the
penalty written rho*r^2, so rho = 7 here is rho/2 = 7 there.

Plane of 2 columns: x1 = share of L = 1-2-5-6 (cost 5, 1 minute late), x2 = share of O = 1-3-2-4-6 (cost 13, 1 early).
Two rows are priced and penalized:
  time      g = x1 - x2 <= 0   (price 2; slack takes the early side, so only g+ = max(g, 0) is charged)
  one path  d = x1 + x2 - 1 = 0 (price 7, the LP price of this row when time is written as t - 14)
value(x) = 5 x1 + 13 x2 + 7 (1 - x1 - x2) + 2 g+ + rho (g+)^2 + rho d^2.
(a) the bowl over all shares: its bottom is a mixture.  (b) the same 4 corners as 0-1 choices: x^2 = x turns the
square into a cost on each path and one pair cost K; the surface through the corners is bilinear, least at O.

One command:  python sop/figures/v6/fig_v2_bowl.py   (writes derivation/v2/v2r4_step4_bowl.png)
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import house_style as hs
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import proj3d
hs.setup()
plt.rcParams.update({"axes.titlesize": 8.5, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5})

BLUE, RUST, INK, GREY = hs.BLUE, hs.RUST, hs.INK, hs.GREY
MU, SIG, RHO = 2.0, 7.0, 7.0
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/derivation/v2/v2r4_step4_bowl.png"


def bowl(x1, x2, rho=RHO):
    g = np.maximum(x1 - x2, 0.0)
    d = x1 + x2 - 1.0
    return 5 * x1 + 13 * x2 + SIG * (1 - x1 - x2) + MU * g + rho * g * g + rho * d * d


# ---- checks: the corners are the 0-1 values of the board (Table 1, priced cost + rho r^2)
def path_value(c, late, rho=RHO):                     # best integer slack s >= 0
    return min(c + MU * (late + s) + rho * (late + s) ** 2 for s in range(0, 20))


assert abs(bowl(1, 0) - path_value(5, 1)) < 1e-9
assert abs(bowl(0, 1) - path_value(13, -1)) < 1e-9
F00, F10, F01, F11 = (float(bowl(0, 0)), float(bowl(1, 0)), float(bowl(0, 1)), float(bowl(1, 1)))
assert (F00, F10, F01, F11) == (14.0, 14.0, 13.0, 18.0)
K = F11 - F10 - F01 + F00                             # the pair cost
assert K == 5.0 and K == RHO - MU                     # +2 rho from the one-path row, -(rho + mu) as O covers L's minute
lo, hi = -0.35, 1.35
gf = np.linspace(lo, hi, 701)
AF, CF = np.meshgrid(gf, gf)
ZF = bowl(AF, CF)
im = np.unravel_index(ZF.argmin(), ZF.shape)
ZMIN, XMIN, YMIN = float(ZF.min()), float(AF[im]), float(CF[im])
assert abs(ZMIN - 8.7) < 0.05 and 0 < XMIN < 1 and 0 < YMIN < 1   # the bottom is a mixture, below 13


def saddle(x1, x2):
    return F00 + (F10 - F00) * x1 + (F01 - F00) * x2 + K * x1 * x2


G = np.linspace(0, 1, 101)
S1, S2 = np.meshgrid(G, G)
assert abs(saddle(S1, S2).min() - 13) < 1e-9          # least point of the 0-1 surface: a corner, O
for c in ((0, 0), (1, 0), (0, 1), (1, 1)):
    assert abs(saddle(*c) - bowl(*c)) < 1e-9

FLOOR, TOP = 6.0, 19.0
CORNERS = (((1, 0), BLUE, "L", 1), ((0, 1), RUST, "O", 1), ((0, 0), INK, "none", 0), ((1, 1), INK, "L and O", 0))


def frame3d(ax):
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_zlim(FLOOR, TOP)
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1]); ax.set_zticks([9, 13, 17])
    ax.set_xlabel("share of L", labelpad=-7); ax.set_ylabel("share of O", labelpad=-7)
    ax.tick_params(pad=-3)
    ax.view_init(elev=22, azim=-120)
    ax.set_box_aspect((1, 1, 0.9))
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor("white"); axis.pane.set_edgecolor("#bbbbbb")
    ax.grid(False)


def corners(ax, fun, labels):
    for (x, y), col, name, big in CORNERS:
        z = fun(x, y)
        ax.plot([x, x], [y, y], [FLOOR, z], color=col, lw=0.8, ls=":", zorder=9)
        if big:
            ax.plot([x], [y], [z], "o", ms=6.5, color=col, zorder=10)
        else:
            ax.plot([x], [y], [z], "o", ms=5, mfc="white", mec=INK, mew=0.9, zorder=10)
        labels.append((x, y, z, "%s %g" % (name, z), col, big))


def place(ax, labels):
    ax.figure.canvas.draw()
    for (x, y, z, txt, col, big) in labels:
        u, v, _ = proj3d.proj_transform(x, y, z, ax.get_proj())
        if txt.startswith("mixtures"):
            ax.annotate(txt, (u, v), xytext=(0, -5), textcoords="offset points", fontsize=7, ha="center", va="top",
                        zorder=20)
            continue
        name = txt.rsplit(" ", 1)[0]
        off = {"L": (7, 7), "O": (-8, 8), "none": (0, 8), "L and O": (9, 1)}.get(name, (6, -3))
        ax.annotate(txt, (u, v), xytext=off, textcoords="offset points", color=col,
                    ha="right" if off[0] < 0 else ("center" if off[0] == 0 else "left"),
                    fontsize=8.5 if big else 7.5, fontweight="bold" if big else "normal", zorder=20,
                    bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.85))


def panel_a(ax):
    g = np.linspace(lo, hi, 90); A1, C1 = np.meshgrid(g, g); Z = bowl(A1, C1)
    ax.plot_surface(AF[::2, ::2], CF[::2, ::2], np.where(ZF <= TOP, ZF, np.nan)[::2, ::2], color="#9dc3e6",
                    alpha=0.28, linewidth=0, shade=False)
    ax.contour(A1, C1, Z, levels=[9.5, 10.5, 11.5, 15, 17], colors=[BLUE], linewidths=0.5, alpha=0.7)
    ax.contour(A1, C1, Z, levels=[13], colors=[BLUE], linewidths=2.0)
    ax.plot([XMIN], [YMIN], [ZMIN], "s", ms=4, color=BLUE)
    labels = [(XMIN, YMIN, ZMIN, "%.1f" % ZMIN, BLUE, 0)]
    corners(ax, bowl, labels)
    ax.plot([1, 0], [0, 1], [FLOOR, FLOOR], color=INK, lw=1.0)
    labels.append((0.62, 0.38, FLOOR, "mixtures", INK, 0))
    frame3d(ax)
    place(ax, labels)


def panel_b(ax):
    ax.plot_surface(S1, S2, saddle(S1, S2), color="#e8c9b0", alpha=0.55, linewidth=0, shade=False)
    ax.plot_wireframe(S1, S2, saddle(S1, S2), rstride=20, cstride=20, color=RUST, lw=0.5, alpha=0.8)
    g = np.linspace(lo, hi, 60); A1, C1 = np.meshgrid(g, g); Z = bowl(A1, C1)
    ax.plot_wireframe(A1, C1, np.where(Z <= TOP, Z, np.nan), rstride=12, cstride=12, color=BLUE, lw=0.3, alpha=0.3)
    ax.plot([0, 1, 1, 0, 0], [0, 0, 1, 1, 0], [FLOOR] * 5, color=INK, lw=0.8)
    labels = []
    corners(ax, saddle, labels)
    ax.plot([0], [1], [13], "o", ms=11, mfc="none", mec=BLUE, mew=1.4, zorder=11)
    frame3d(ax)
    place(ax, labels)


fig = plt.figure(figsize=(hs.WIDTH, 3.0))
for k, (f, title) in enumerate(((panel_a, "(a) on the shares: the bowl"),
                                (panel_b, r"(b) on 0-1 choices, $x^2=x$: pair cost +5"))):
    ax = fig.add_axes([0.02 + 0.49 * k, 0.02, 0.47, 0.86], projection="3d")
    ax.patch.set_alpha(0)
    f(ax)
    fig.text(0.04 + 0.49 * k, 0.93, title, fontsize=8.5, ha="left")
fig.savefig(OUT, dpi=300)
print("rho = %g: corners none %g, L %g, O %g, L and O %g; pair cost %g; bowl bottom %.2f at (%.2f, %.2f)"
      % (RHO, F00, F10, F01, F11, K, ZMIN, XMIN, YMIN))
print("wrote", OUT)
