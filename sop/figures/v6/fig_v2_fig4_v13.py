"""v12 (9 Dec 2026, V8.3): panel (b) labels the two stages, first along the price, second along the penalty."""
"""Figure 4 of the paper-voice Section 2 (v1, 9 Dec 2026): (a) the bowl over the shares of L and O, from fig_v2_bowl.py;
(b) the bound as a landscape over the price and the penalty, from fig_v2_step5_3d.py (candidate B).
Also writes Figure EC.1: the old panel (b) of fig_v2_bowl.py, the four corners as 0-1 choices, alone.

The earlier docstring of fig_v2_bowl.py follows.
Picture 5 of the teaching doc (v1, 9 Dec 2026): the penalty on mixtures and on 0-1 choices, Example 1.

Same numbers as panels 5 and 6 of fig03_six_steps_v11.py (paper Figure 3), with the paths named L and O and the
penalty written rho*r^2, so rho = 7 here is rho/2 = 7 there.

Plane of 2 columns: x1 = share of L = 1-2-5-6 (cost 5, 1 minute late), x2 = share of O = 1-3-2-4-6 (cost 13, 1 early).
Two rows are priced and penalized:
  time      g = x1 - x2 <= 0   (price 2; slack takes the early side, so only g+ = max(g, 0) is charged)
  one path  d = x1 + x2 - 1 = 0 (price 7, the LP price of this row when time is written as t - 14)
value(x) = 5 x1 + 13 x2 + 7 (1 - x1 - x2) + 2 g+ + rho (g+)^2 + rho d^2.
(a) the bowl over all shares: its bottom is a mixture.  (b) the same 4 corners as 0-1 choices: x^2 = x turns the
square into a cost on each path and one pair cost K; the surface through the corners is bilinear, least at O.

One command:  python sop/figures/v6/fig_v2_fig4.py OUTDIR   (writes fig4_bowl_landscape.png and figEC1_corners.png)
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
OUT = sys.argv[1] if len(sys.argv) > 1 else "."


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



# ---- (b) the bound as a landscape over the price mu and the penalty rho (from fig_v2_step5_3d.py, candidate B)
from matplotlib.patches import FancyArrowPatch


class Arrow3D(FancyArrowPatch):
    """an arrow between two 3D points, drawn as a 2D arrow after projection"""
    def __init__(self, xs, ys, zs, *args, **kwargs):
        super().__init__((0, 0), (0, 0), *args, **kwargs)
        self._verts3d = xs, ys, zs

    def do_3d_projection(self, renderer=None):
        xs, ys, zs = proj3d.proj_transform(*self._verts3d, self.axes.M)
        self.set_positions((xs[0], ys[0]), (xs[1], ys[1]))
        return np.min(zs)


PATHS = [("L′", 3, 18), ("L", 5, 15), ("O", 13, 13), ("1-2-4-5-6", 14, 14), ("E", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
T, ZLP, ZIP = 14, 7, 13


def bound(mu, rho):
    return min(c + mu * r + rho * r * r for _, c, t in PATHS for r in range(t - T, t - T + 25))


assert [bound(m, 0) for m in (0, 1, 2)] == [3, 6, 7] and [bound(2, r) for r in (2, 4, 6, 8)] == [9, 11, 13, 13]
assert max(bound(m, r) for m in np.linspace(0, 3, 31) for r in np.linspace(0, 8, 33)) == ZIP
assert bound(2, RHO) == ZIP                           # the bowl of (a) sits at rho = 7, on the plateau of (b)


def panel_land(ax):
    MMAX, PMAX, ZMAX = 3, 8, 14
    ax.set_xlim(0, MMAX); ax.set_ylim(0, PMAX); ax.set_zlim(0, ZMAX)
    for a in (ax.xaxis, ax.yaxis, ax.zaxis):
        a.pane.set_facecolor("white"); a.pane.set_edgecolor("#bbbbbb")
    ax.grid(False)
    M, P = np.meshgrid(np.linspace(0, MMAX, 31), np.linspace(0, PMAX, 41))
    Z = np.vectorize(bound)(M, P)
    ax.plot_surface(M, P, Z, color="#dce6f2", edgecolor="#9fb3cf", linewidth=0.3, alpha=0.75, shade=False, zorder=1)
    mu = np.linspace(0, 2, 81)
    ax.plot(mu, np.zeros_like(mu), [bound(m, 0) for m in mu], color=GREY, lw=2.2, ls=(0, (6, 2, 1, 2)), zorder=6)
    rho = np.linspace(0, PMAX, 161)
    ax.plot(np.full_like(rho, 2), rho, [bound(2, x) for x in rho], color=BLUE, lw=2.2, zorder=6)
    for m in (0, 1, 2):
        ax.scatter([m], [0], [bound(m, 0)], color=GREY, s=12, depthshade=False, zorder=7)
    for x in (2, 4, 6):
        ax.scatter([2], [x], [bound(2, x)], color=BLUE, s=12, depthshade=False, zorder=7)
    assert bound(1.3, 0) == 6.3 and bound(1.9, 0) == 6.9 and bound(2, 4.4) == 11.4 and bound(2, 5.8) == 12.8
    for xs, ys, zs, col in (((1.3, 1.9), (0, 0), (6.3, 6.9), GREY), ((2, 2), (4.4, 5.8), (11.4, 12.8), BLUE)):
        ax.add_artist(Arrow3D(xs, ys, zs, arrowstyle="-|>,head_length=0.5,head_width=0.25", mutation_scale=8,
                              color=col, lw=2.2, zorder=8))
    ax.text(2.1, -0.4, 4.6, "$z_{LP}$ = 7: L = E", color=GREY, fontsize=7.5, zorder=8)
    ax.text(2.2, 7.4, 14.6, "$z_{IP}$ = 13: L = O", color=RUST, fontsize=7.5, zorder=8)
    ax.text(0.2, -0.4, 1.0, "first stage: along μ", color=GREY, fontsize=7.5, zorder=8)
    ax.text(2.15, 2.4, 8.2, "second stage: along ρ", color=BLUE, fontsize=7.5, zorder=8)
    ax.set_xlabel("price μ", labelpad=-7); ax.set_ylabel("penalty ρ", labelpad=-7); ax.set_zlabel("bound", labelpad=-7)
    ax.set_xticks([0, 1, 2, 3]); ax.set_yticks([0, 4, 8]); ax.set_zticks([3, 7, 13])
    ax.tick_params(pad=-3)
    ax.set_box_aspect((1, 1, 0.9))
    ax.view_init(elev=26, azim=-58)


fig = plt.figure(figsize=(hs.WIDTH, 3.0))
for k, (f, title) in enumerate(((panel_a, "(a) on the shares at μ = 2, ρ = 7: the bowl"),
                                (panel_land, "(b) the bound over the price and the penalty"))):
    ax = fig.add_axes([0.02 + 0.49 * k, 0.02, 0.47, 0.86], projection="3d", computed_zorder=(k == 0))
    ax.patch.set_alpha(0)
    f(ax)
    fig.text(0.04 + 0.49 * k, 0.93, title, fontsize=8.5, ha="left")
fig.savefig(os.path.join(OUT, "fig4_bowl_landscape.png"), dpi=300)
plt.close(fig)

fig = plt.figure(figsize=(hs.WIDTH * 0.5, 3.0))
ax = fig.add_axes([0.04, 0.02, 0.94, 0.86], projection="3d")
ax.patch.set_alpha(0)
panel_b(ax)
fig.text(0.06, 0.93, r"on 0-1 choices, $x^2=x$: pair cost +5", fontsize=8.5, ha="left")
fig.savefig(os.path.join(OUT, "figEC1_corners.png"), dpi=300)
plt.close(fig)
print("rho = %g: corners none %g, L %g, O %g, L and O %g; pair cost %g; bowl bottom %.2f at (%.2f, %.2f)"
      % (RHO, F00, F10, F01, F11, K, ZMIN, XMIN, YMIN))
print("landscape: along mu at rho = 0:", [bound(m, 0) for m in (0, 1, 2)], "; along rho at mu = 2:",
      [bound(2, r) for r in (0, 2, 4, 6, 8)])
print("wrote", os.path.join(OUT, "fig4_bowl_landscape.png"), "and", os.path.join(OUT, "figEC1_corners.png"))
