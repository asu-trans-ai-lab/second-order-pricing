"""Figure 3 (v11, 9 Dec 2026, also the doc variant v1) of fig03_six_steps_v10.py: the same drawing with the penalty written rho r^2 (no 1/2),
so the rho labels are halved: 4 -> 2, 14 -> 7. Numbers in the panels do not change."""
"""Figure 3 (v10, 9 Dec 2026): as v9; the four corners no longer stand on one vertical line (view turned),
the bowl's top edge is drawn on a finer grid, the floor keeps only the line of mixtures, and no text crosses a line.
Figure 3 (v9, 9 Dec 2026): panels 5 and 6 both in 3D over the shares of a and c, at rho = 14.
(5) the bowl, the square over mixtures: its bottom, 8.7, is a mixture; the ring, value 13, catches c.
(6) the same four corners as 0-1 choices: with x^2 = x the square leaves a cost on each path and one pair cost, +5,
a saddle that agrees with the bowl at the corners and whose least point is a corner, c at 13.
Figure 3 (v6): Example 1 in six steps, drawn the classical way (Bertsekas: min common / max crossing), house style.
Adapted from amo_steps_fig6_v12/draw_amo_steps_axis.py (same numbers and checks); panels 1-4 are the steps,
5 the bowl at rho = 14 in 3D, 6 the same bowl seen from above. Usage: python3 fig03_six_steps_v6.py [out.png]

One command:  python3 draw_amo_steps_axis.py
Writes out/amo_six_steps_v4.png/.pdf and out/numbers_steps_v4.txt.

Horizontal axis: minutes late, u = time - 14. The vertical axis stands at u = 0.
Staircase: the cheapest path that is late by at most u (the primal function).
Upper bound: where the staircase meets the vertical axis (13).
Lower bound: where the supporting line or curve meets the vertical axis (7, 9, 13).
Value of a path: cost + mu*r + rho/2*r^2, r = u + slack, slack >= 0 integer, mu = 2.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import house_style as hs
hs.setup()
plt.rcParams.update({"axes.titlesize": 8.5, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5})
BLUE, ORANGE, GREY = hs.BLUE, hs.RUST, hs.GREY
ARCS = {(1, 2): (1, 10), (1, 3): (10, 3), (2, 4): (1, 1), (2, 5): (2, 3), (3, 2): (1, 2),
        (3, 4): (5, 7), (3, 5): (12, 3), (4, 5): (10, 1), (4, 6): (1, 7), (5, 6): (2, 2)}
T, MU = 14, 2.0
out = []


def go(n, p):
    if n == 6:
        out.append((sum(ARCS[(p[i], p[i + 1])][1] for i in range(len(p) - 1)) - T,
                    sum(ARCS[(p[i], p[i + 1])][0] for i in range(len(p) - 1))))
        return
    for (a, b) in ARCS:
        if a == n and b not in p:
            go(b, p + [b])


go(1, [1])
P = out                      # (minutes late, cost)
assert len(P) == 9


def value(u, c, rho):
    return min(c + MU * (u + s) + 0.5 * rho * (u + s) ** 2 for s in range(0, 20))


def bound(rho):
    vals = [value(u, c, rho) for u, c in P]
    q = min(vals)
    return q, sorted(p for p, v in zip(P, vals) if abs(v - q) < 1e-9)


def primal(u):
    """cheapest path late by at most u"""
    ok = [c for uu, c in P if uu <= u]
    return min(ok) if ok else None


V = primal(0)
STAIR = [(-6, 24), (-4, 15), (-1, 13), (1, 5), (4, 3)]          # corners of the staircase
assert V == 13 and all(primal(u) == c for u, c in STAIR) and primal(-6.5) is None
CHECK = {0: (7, [(-4, 15), (1, 5)]), 4: (9, [(1, 5)]), 12: (13, [(-1, 13), (1, 5)]), 14: (13, [(-1, 13)])}
lines = ["paths: a = 1-2-5-6 (cost 5, late by 1); b = 1-3-2-5-6 (cost 15, early by 4); c = 1-3-2-4-6 (cost 13, early by 1, best on time); d = 1-2-4-6 (cost 3, late by 4)",
         "upper bound (staircase at 0 minutes late): %g" % V]
for rho, (q0, t0) in CHECK.items():
    q, touch = bound(rho)
    assert abs(q - q0) < 1e-9 and touch == sorted(t0), (rho, q, touch)
    lines.append("rho = %g: lower bound %g, touches %s" % (rho, q, touch))
print("\n".join(lines))
XL = (-7.5, 5.5)
# the 4 paths that carry the story; names in the caption
#   a = 1-2-5-6   cost 5,  late by 1      b = 1-3-2-5-6  cost 15, early by 4
#   c = 1-3-2-4-6 cost 13, early by 1 (best path on time)   d = 1-2-4-6 cost 3, late by 4
LETTERS = {"a": ((1, 5), (7, 8)), "b": ((-4, 15), (6, 8)), "c": ((-1, 13), (5, -11))}
assert all(pt in P for pt, _ in LETTERS.values())


def base(ax, stair=True):
    ax.spines["left"].set_position(("data", 0))
    ax.set_xlim(*XL)
    ax.set_ylim(0, 30)
    ax.set_xticks([-6, -4, -2, 2, 4])
    ax.set_yticks([])
    ax.text(0, 30.6, "cost", ha="center", va="bottom", fontsize=8)
    if stair:
        xs, ys = [], []
        pts = STAIR + [(XL[1], 3)]
        for k in range(len(STAIR)):
            xs += [pts[k][0], pts[k + 1][0]]
            ys += [pts[k][1], pts[k][1]]
        ax.plot([-6, -6], [30, 24], color=GREY, lw=1.1)
        ax.plot(xs, ys, color=GREY, lw=1.1, zorder=2)
    for u, c in P:
        ax.plot(u, c, "o", ms=4, mfc="white", mec="k", mew=0.8, zorder=5)
    ax.plot(-1, 13, "o", ms=6, color=ORANGE, zorder=7)
    for name, (pt, off) in LETTERS.items():
        ax.annotate(name, pt, xytext=off, textcoords="offset points", fontsize=8.5, fontweight="bold",
                    fontstyle="italic", ha="center", va="center", zorder=10,
                    color=ORANGE if name == "c" else "k")
    ax.plot(0, V, "D", ms=5, mfc="white", mec=ORANGE, mew=1.4, zorder=8, clip_on=False)


def curve(q, rho):
    u = np.linspace(XL[0], XL[1], 600)
    if rho == 0:
        return u, q - MU * u
    r = np.maximum(u, 0)
    return u, q - MU * r - 0.5 * rho * r * r


def rising(ax, rho):
    q, touch = bound(rho)
    for dq in (6, 4, 2):
        if q - dq > 0.5:
            u, c = curve(q - dq, rho)
            m = c > -0.5
            ax.plot(u[m], c[m], color=BLUE, lw=0.6, alpha=0.35)
    u, c = curve(q, rho)
    m = c > -0.5
    ax.plot(u[m], c[m], color=BLUE, lw=1.7, zorder=4)
    for p in touch:
        if p == (-1, 13):
            ax.plot(*p, "o", ms=9, mfc="none", mec=BLUE, mew=1.4, zorder=8)
        else:
            ax.plot(*p, "o", ms=6, color=BLUE, zorder=6)
    ax.plot(0, q, "s", ms=5, color=BLUE, zorder=9, clip_on=False)
    if V - q > 0.5:
        ax.annotate("", (0.45, V - 0.3), (0.45, q + 0.3), arrowprops=dict(arrowstyle="<->", color=GREY, lw=0.8))
        ax.text(0.95, 0.5 * (V + q), ("duality\ngap %g" if rho == 0 else "gap %g") % (V - q), color=GREY, fontsize=7.5, va="center")
    return q


def p1(ax):
    base(ax)
    ax.text(-1.9, 11.4, "best path\non time", color=ORANGE, ha="right", va="top", fontsize=8)
    ax.text(0.5, 18.2, "upper\nbound 13", color=ORANGE, fontsize=8, va="bottom")
    ax.annotate("", (0.15, 13.6), (0.9, 18.0), arrowprops=dict(arrowstyle="-", color=ORANGE, lw=0.6))
    ax.text(3.0, 9.0, "late", color=GREY, fontsize=7.5, ha="center")
    ax.text(-4.3, 27.5, "early", color=GREY, fontsize=7.5, ha="center")
    ax.set_title("1  paths and staircase", loc="left", pad=14)


def p2(ax):
    base(ax)
    rising(ax, 0)
    ax.text(-0.5, 6.2, "7", color=BLUE, fontweight="bold", ha="right", va="top")
    ax.text(0.5, 13.5, "13", color=ORANGE, fontsize=8, va="bottom")
    ax.set_title("2  price 2, a line: a and b, 7", loc="left", pad=14)


def p3(ax):
    base(ax)
    rising(ax, 4)
    ax.text(-0.5, 8.3, "9", color=BLUE, fontweight="bold", ha="right", va="top")
    ax.text(0.5, 13.5, "13", color=ORANGE, fontsize=8, va="bottom")
    ax.set_title(r"3  add the square, $\rho=2$: a, 9", loc="left", pad=14)


def p4(ax):
    base(ax)
    rising(ax, 12)
    ax.text(2.2, 6.6, "tie", color=BLUE, fontsize=8)
    ax.text(-7.2, 13.7, "13", color=BLUE, fontweight="bold", va="bottom")
    ax.set_title(r"4  $\rho=12$: 13, 2 paths tie", loc="left", pad=14)


def p5(ax):
    base(ax)
    rising(ax, 14)
    ax.text(-7.2, 13.7, "13", color=BLUE, fontweight="bold", va="bottom")
    ax.text(0.5, 20.5, "bounds\nmeet", color=ORANGE, fontsize=8, va="bottom")
    ax.annotate("", (0.15, 13.7), (0.9, 20.3), arrowprops=dict(arrowstyle="-", color=ORANGE, lw=0.6))
    ax.set_title(r"5  $\rho=14$: only the best path", loc="left", pad=14)


def p6(ax):
    rr = np.linspace(0, 20, 401)
    env = np.array([bound(r)[0] for r in rr])
    ax.plot(rr, 7 + 0.5 * rr, color=BLUE, lw=0.8, ls="--")
    ax.plot([0, 20], [V, V], color=ORANGE, lw=0.9, ls="--")
    ax.plot(rr, env, color=BLUE, lw=2.0)
    for rho in (0, 4, 12, 14):
        ax.plot(rho, bound(rho)[0], "s", ms=4.5, color=BLUE, zorder=6, clip_on=False)
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 30)
    ax.set_xticks([0, 4, 12, 14, 20])
    ax.set_yticks([0, 7, 9, 13, 20, 30])
    ax.text(14.4, 10.6, "upper bound 13", color=ORANGE, fontsize=8, va="top")
    ax.text(5.6, 7.6, "lower bound", color=BLUE, fontsize=8, va="top")
    box = ("a, late by 1:  5 + 2 + $\\rho/2$\n"
           "c, late by 0:  13")
    ax.text(0.8, 28.8, box, fontsize=8.5, va="top", ha="left", linespacing=1.4,
            bbox=dict(fc="white", ec=GREY, lw=0.6, boxstyle="square,pad=0.3"))
    ax.annotate("7: bound of\nprice alone", (0, 7), xytext=(1.2, 1.2), fontsize=7.3, color=BLUE, va="bottom",
                arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.6))
    ax.set_xlabel(r"penalty $\rho$")
    ax.set_ylabel("bound")
    ax.set_title("6  the 2 bounds against $\\rho$", loc="left", pad=14)



# ---------------------------------------------------------------- panels 7 and 8: the bowl
# Plane of 2 columns: x1 = share of path 1-2-5-6 (cost 5, late by 1), x2 = share of the best
# path 1-3-2-4-6 (cost 13, early by 1). Two penalized constraints:
#   lateness  g = x1 - x2 <= 0   (price 2; only the late part g+ = max(g, 0) is charged)
#   one path  d = x1 + x2 - 1 = 0 (price 7, the value of the convexity constraint at the LP optimum)
# value(x) = 5 x1 + 13 x2 + 7 (1 - x1 - x2) + 2 g+ + rho/2 (g+)^2 + rho/2 d^2
# At the 4 corners this equals the value with integer slack (checked below).
SIG = 7.0


def bowl(x1, x2, rho):
    g = np.maximum(x1 - x2, 0.0)
    d = x1 + x2 - 1.0
    return 5 * x1 + 13 * x2 + SIG * (1 - x1 - x2) + MU * g + 0.5 * rho * g * g + 0.5 * rho * d * d


for rho in (4, 14):
    assert abs(bowl(1, 0, rho) - value(1, 5, rho)) < 1e-9          # path late by 1
    assert abs(bowl(0, 1, rho) - value(-1, 13, rho)) < 1e-9        # best path
assert abs(bowl(1, 0, 4) - 9) < 1e-9 and abs(bowl(0, 1, 4) - 13) < 1e-9
assert abs(bowl(1, 0, 14) - 14) < 1e-9 and abs(bowl(0, 1, 14) - 13) < 1e-9
H1, H2 = np.meshgrid(np.linspace(-0.62, 1.6, 500), np.linspace(-0.62, 1.6, 500))


def bowl_panel(ax, rho, num):
    Z = bowl(H1, H2, rho)
    im = np.unravel_index(Z.argmin(), Z.shape)
    zmin = Z.min()
    corner = {(1, 0): bowl(1, 0, rho), (0, 1): bowl(0, 1, rho), (0, 0): bowl(0, 0, rho), (1, 1): bowl(1, 1, rho)}
    q = min(corner[(1, 0)], corner[(0, 1)])                       # the bound: best corner that chooses 1 path
    inner = [zmin + f * (q - zmin) for f in (0.25, 0.5, 0.75)]
    outer = [q + k for k in ((2, 5, 9, 14) if rho == 4 else (3, 8, 15, 24))]
    ax.contour(H1, H2, Z, levels=inner, colors=[BLUE], linewidths=0.6, alpha=0.45)
    ax.contour(H1, H2, Z, levels=outer, colors=[BLUE], linewidths=0.6)
    ax.contour(H1, H2, Z, levels=[q], colors=[BLUE], linewidths=1.8)
    ax.plot([-0.62, 1.6], [-0.62, 1.6], color=GREY, lw=0.8, ls=":")              # on time: x1 = x2
    ax.plot([1, 0], [0, 1], color="k", lw=1.6, zorder=3)                         # hull of the 2 paths
    ax.plot(H1[im], H2[im], "s", ms=4.5, color=BLUE, zorder=6)
    ax.plot(0, 0, "o", ms=5, mfc="white", mec="k", mew=0.9, zorder=6)
    ax.plot(1, 1, "o", ms=5, mfc="white", mec="k", mew=0.9, zorder=6)
    ax.plot(1, 0, "o", ms=6.5, color=BLUE, zorder=7)
    ax.plot(0, 1, "o", ms=6.5, color=ORANGE, zorder=7)
    touched = (1, 0) if corner[(1, 0)] < corner[(0, 1)] else (0, 1)
    ax.plot(*touched, "o", ms=11, mfc="none", mec=BLUE, mew=1.4, zorder=8)
    box = dict(fc="white", ec="none", pad=0.8)
    ax.text(1.06, -0.1, "a\n%g" % corner[(1, 0)], color=BLUE, fontsize=8, va="top", ha="left", bbox=box)
    ax.text(0.09, 1.07, "c\n%g" % corner[(0, 1)], color=ORANGE, fontsize=8, va="bottom", ha="left", bbox=box)
    ax.text(-0.07, -0.08, "none\n%g" % corner[(0, 0)], fontsize=7.5, va="top", ha="right")
    ax.text(1.06, 1.1, "a and c\n%g" % corner[(1, 1)], fontsize=7.5, va="bottom", ha="left", bbox=box)
    ax.text(H1[im] + 0.1, H2[im] - 0.01, "%.1f" % zmin, color=BLUE, fontsize=7.5, va="center", ha="left")
    ax.set_xlim(-0.62, 1.6)
    ax.set_ylim(-0.62, 1.6)
    ax.set_aspect("equal")
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xlabel("share of path a")
    ax.set_ylabel("share of path c")
    ax.set_title(r"%d  the bowl, $\rho=%g$: %s, bound %g" % (num, rho,
                 "path a" if touched == (1, 0) else "path c", q), loc="left", pad=8)
    lines.append("bowl rho = %g: corners %s, bottom %.2f, bound %g at %s" % (rho, corner, zmin, q, touched))



def bowl_3d(ax, rho):
    """the bowl as a surface: floor = shares of a and c, height = value; the ring is the level 13"""
    lo, hi, floor, top = -0.35, 1.35, 6.0, 19.0
    g = np.linspace(lo, hi, 90)
    A1, C1 = np.meshgrid(g, g)
    Z = bowl(A1, C1, rho)
    q = bowl(0, 1, rho)                                   # 13: value of c, the bound
    Zs = np.where(Z <= top, Z, np.nan)
    ax.plot_surface(A1, C1, Zs, color="#9dc3e6", alpha=0.28, linewidth=0, antialiased=True, shade=False)
    ax.contour(A1, C1, Z, levels=[9.5, 10.5, 11.5, 15, 17], colors=[BLUE], linewidths=0.5, alpha=0.7)
    ax.contour(A1, C1, Z, levels=[q], colors=[BLUE], linewidths=2.0)                    # the ring, at its height
    ax.contour(A1, C1, Z, levels=[q], colors=[BLUE], linewidths=0.8, linestyles="--", zdir="z", offset=floor)
    labels = []
    im = np.unravel_index(Z.argmin(), Z.shape)
    ax.plot([A1[im]], [C1[im]], [Z[im]], "s", ms=4, color=BLUE)
    labels.append((A1[im], C1[im], Z[im], "%.1f" % Z.min(), BLUE))
    for (x, y, col, name) in ((1, 0, BLUE, "a"), (0, 1, ORANGE, "c")):
        z = bowl(x, y, rho)
        ax.plot([x, x], [y, y], [floor, z], color=col, lw=0.9, ls=":", zorder=9)
        ax.plot([x], [y], [floor], "o", ms=3, color=col)
        ax.plot([x], [y], [z], "o", ms=6.5, color=col, zorder=10)
        labels.append((x, y, z, "%s  %g" % (name, z), col))
    ax.plot([1, 0], [0, 1], [floor, floor], color="k", lw=1.0)                          # hull on the floor
    labels.append((0.5, 0.5, floor, "mixtures of a and c", "k"))
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_zlim(floor, top)
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_zticks([9, 13, 17])
    ax.set_xlabel("share of a", labelpad=-8)
    ax.set_ylabel("share of c", labelpad=-8)
    ax.tick_params(pad=-3)
    ax.view_init(elev=22, azim=-120)          # turned so that no two corners stand on one vertical line
    ax.set_box_aspect((1, 1, 0.9))
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor("white")
        axis.pane.set_edgecolor("#bbbbbb")
    ax.grid(False)
    assert abs(q - 13) < 1e-9 and bowl(1, 0, rho) > q
    # labels in screen coordinates, so that the surface never hides them
    from mpl_toolkits.mplot3d import proj3d
    ax.figure.canvas.draw()
    for (x, y, z, txt, col) in labels:
        u, v, _ = proj3d.proj_transform(x, y, z, ax.get_proj())
        big = "  " in txt
        if txt.startswith("mixtures"):
            ax.annotate(txt, (u, v), xytext=(0, -10), textcoords="offset points", fontsize=7, ha="center", zorder=20)
            continue
        ax.annotate(txt, (u, v), xytext=(7, 7) if big else (6, -9), textcoords="offset points", color=col,
                    fontsize=8.5 if big else 7.5, fontweight="bold" if big else "normal", zorder=20,
                    bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.85))
    ax.text2D(0.5, 0.84, "ring: value %g" % q, transform=ax.transAxes, color=BLUE, fontsize=7.5, ha="center")



# ---------------------------------------------------------------- panel 6: the same corners as 0-1 choices
# On 0-1 points x^2 = x, so the square leaves a cost on each path and a cost on the pair: the surface through the four
# corners is bilinear, f00 + (f10 - f00) x1 + (f01 - f00) x2 + K x1 x2 with K = f11 - f10 - f01 + f00 (Proposition 3).
RHO = 14
F00, F10, F01, F11 = (bowl(0, 0, RHO), bowl(1, 0, RHO), bowl(0, 1, RHO), bowl(1, 1, RHO))
KAC = F11 - F10 - F01 + F00
assert (F00, F10, F01, F11) == (14, 14, 13, 18) and KAC == 5
assert KAC == RHO - (MU + RHO / 2)              # +rho from the row "one path", -(mu + rho/2) as c covers a's late minute
def saddle(x1, x2):
    return F00 + (F10 - F00) * x1 + (F01 - F00) * x2 + KAC * x1 * x2
for c in ((0, 0), (1, 0), (0, 1), (1, 1)):
    assert abs(saddle(*c) - bowl(*c, RHO)) < 1e-9
G = np.linspace(0, 1, 101); S1, S2 = np.meshgrid(G, G)
assert abs(saddle(S1, S2).min() - 13) < 1e-9                 # least point over the square: a corner, c
lines.append("rho = 14: corners none %g, a %g, c %g, a and c %g; pair cost %g; saddle least 13 at c" % (F00, F10, F01, F11, KAC))

CORNERS = (((1, 0), BLUE, "a", 1), ((0, 1), ORANGE, "c", 1), ((0, 0), "k", "none", 0), ((1, 1), "k", "a and c", 0))
FLOOR, TOP = 6.0, 19.0
MIX_AT = 0.62                                  # where the floor label "mixtures" hangs on the line from c to a
MIX_OFF = (0, -5)

def frame3d(ax, lo, hi):
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_zlim(FLOOR, TOP)
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1]); ax.set_zticks([9, 13, 17])
    ax.set_xlabel("share of a", labelpad=-8); ax.set_ylabel("share of c", labelpad=-8)
    ax.tick_params(pad=-3)
    ax.view_init(elev=22, azim=-120)          # turned so that no two corners stand on one vertical line
    ax.set_box_aspect((1, 1, 0.9))
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor("white"); axis.pane.set_edgecolor("#bbbbbb")
    ax.grid(False)

def corner_labels(ax, fun, labels):
    for (x, y), col, name, big in CORNERS:
        z = fun(x, y)
        ax.plot([x, x], [y, y], [FLOOR, z], color=col, lw=0.8, ls=":", zorder=9)
        if big:
            ax.plot([x], [y], [z], "o", ms=6.5, color=col, zorder=10)
        else:
            ax.plot([x], [y], [z], "o", ms=5, mfc="white", mec="k", mew=0.9, zorder=10)
        labels.append((x, y, z, "%s  %g" % (name, z), col, big))

def place(ax, labels):
    from mpl_toolkits.mplot3d import proj3d
    ax.figure.canvas.draw()
    for (x, y, z, txt, col, big) in labels:
        u, v, _ = proj3d.proj_transform(x, y, z, ax.get_proj())
        if txt.startswith("mixtures"):                                  # under the floor line, clear of the ring
            ax.annotate(txt, (u, v), xytext=MIX_OFF, textcoords="offset points", fontsize=7, ha="center", va="top",
                        zorder=20)
            continue
        off = {"a": (7, 7), "c": (-8, 8), "none": (0, 8), "a and c": (9, 1)}.get(txt.split("  ")[0], (6, -3))
        ax.annotate(txt, (u, v), xytext=off, textcoords="offset points", color=col, ha="right" if off[0] < 0 else ("center" if off[0] == 0 else "left"),
                    fontsize=8.5 if big else 7.5, fontweight="bold" if big else "normal", zorder=20,
                    bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.85))

def bowl3d(ax):
    lo, hi = -0.35, 1.35
    g = np.linspace(lo, hi, 90); A1, C1 = np.meshgrid(g, g)
    Z = bowl(A1, C1, RHO); q = bowl(0, 1, RHO)
    gf = np.linspace(lo, hi, 400); AF, CF = np.meshgrid(gf, gf); ZF = bowl(AF, CF, RHO)   # fine grid: a clean top edge
    ax.plot_surface(AF, CF, np.where(ZF <= TOP, ZF, np.nan), color="#9dc3e6", alpha=0.28, linewidth=0, shade=False,
                    rstride=2, cstride=2)
    ax.contour(A1, C1, Z, levels=[9.5, 10.5, 11.5, 15, 17], colors=[BLUE], linewidths=0.5, alpha=0.7)
    ax.contour(A1, C1, Z, levels=[q], colors=[BLUE], linewidths=2.0)                    # the ring, at its height
    im = np.unravel_index(Z.argmin(), Z.shape)
    ax.plot([A1[im]], [C1[im]], [Z[im]], "s", ms=4, color=BLUE)
    labels = [(A1[im], C1[im], Z[im], "%.1f" % Z.min(), BLUE, 0)]
    corner_labels(ax, lambda x, y: bowl(x, y, RHO), labels)
    ax.plot([1, 0], [0, 1], [FLOOR, FLOOR], color="k", lw=1.0)                          # mixtures on the floor
    labels.append((MIX_AT, 1 - MIX_AT, FLOOR, "mixtures", "k", 0))
    frame3d(ax, lo, hi)
    assert abs(q - 13) < 1e-9
    place(ax, labels)
    from mpl_toolkits.mplot3d import proj3d
    th = np.linspace(0, 2 * np.pi, 721); pts = []
    for t in th:                                                       # the ring, traced from the bottom outwards
        d = np.array([np.cos(t), np.sin(t)]); lo_, hi_ = 0.0, 2.0
        for _ in range(60):
            m = 0.5 * (lo_ + hi_); x, y = A1[im] + m * d[0], C1[im] + m * d[1]
            lo_, hi_ = (m, hi_) if bowl(x, y, RHO) < q else (lo_, m)
        x, y = A1[im] + lo_ * d[0], C1[im] + lo_ * d[1]
        u, v, _ = proj3d.proj_transform(x, y, q, ax.get_proj()); pts.append((v, u))
    v0, u0 = min(pts)                                                  # lowest point of the ring on the page
    ax.annotate("ring 13", (u0, v0), xytext=(-42, -16), textcoords="offset points", color=BLUE, fontsize=7.5,
                ha="right", arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.6), zorder=20)


def saddle3d(ax):
    lo, hi = -0.35, 1.35
    ax.plot_surface(S1, S2, saddle(S1, S2), color="#e8c9b0", alpha=0.55, linewidth=0, shade=False)
    ax.plot_wireframe(S1, S2, saddle(S1, S2), rstride=20, cstride=20, color=ORANGE, lw=0.5, alpha=0.8)
    g = np.linspace(lo, hi, 60); A1, C1 = np.meshgrid(g, g)
    ax.plot_wireframe(A1, C1, np.where(bowl(A1, C1, RHO) <= TOP, bowl(A1, C1, RHO), np.nan), rstride=12, cstride=12,
                      color=BLUE, lw=0.3, alpha=0.3)                                  # the bowl, faint, for comparison
    ax.plot([0, 1, 1, 0, 0], [0, 0, 1, 1, 0], [FLOOR] * 5, color="k", lw=0.8)           # the 0-1 square on the floor
    labels = []
    corner_labels(ax, saddle, labels)
    ax.plot([0], [1], [13], "o", ms=11, mfc="none", mec=BLUE, mew=1.4, zorder=11)       # least corner: the bound
    frame3d(ax, lo, hi)
    place(ax, labels)


fig, axs = plt.subplots(2, 3, figsize=(hs.WIDTH, 4.9))
ax6 = axs.ravel()
for ax, f in zip(ax6[:3], (p1, p2, p3)):
    f(ax)
    ax.set_xlabel("minutes late")
p5(ax6[3])
ax6[3].set_xlabel("minutes late")
ax6[3].set_title(r"4  $\rho=7$: only c, 13", loc="left", pad=14)
ax6[4].set_axis_off(); ax6[5].set_axis_off()
ax6[4].set_title(r"5  the bowl, $\rho=7$: mixtures", loc="left", pad=10)
ax6[5].set_title(r"6  0-1 corners, $x^2=x$: pair cost +5", loc="left", pad=10)
fig.tight_layout(h_pad=1.2, w_pad=0.8)
for k, f in ((4, bowl3d), (5, saddle3d)):
    pos = ax6[k].get_position()
    a3 = fig.add_axes([pos.x0 - 0.03, pos.y0 - 0.06, pos.width + 0.06, pos.height + 0.10], projection="3d")
    a3.patch.set_alpha(0)
    f(a3)
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig03_six_steps_v9.png")
print("\n".join(lines[-3:])); print("all checks passed")
