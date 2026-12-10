"""Figure 3 (v8, 9 Dec 2026): panels 5 and 6 in 3D over (share of c, penalty rho), on the mixtures of a and c alone, so that the row "one path"
is met and nothing outside the paper's bound is squared: (5) mix, then penalize: a valley whose floor stays near 9 for every rho, while the bound runs along the two 0-1 edges,
7 + rho/2 on a up to rho* = 12 and 13 on c after it; (6) penalize, then mix: the ruled surface between the two edges,
never below the bound; the gap down to the valley is the term of (2.9).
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
    ax.set_title(r"3  add the square, $\rho=4$: a, 9", loc="left", pad=14)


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
    ax.view_init(elev=17, azim=-135)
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



# ---------------------------------------------------------------- panels 5 and 6: mixtures of a and c, in 3D
# A mixture takes share lam of c (cost 13, early by 1) and 1 - lam of a (cost 5, late by 1): one path in all, so the
# row "one path" is met and needs no price or square. Its lateness is g = 1 - 2 lam; only the late part is charged,
# which matches the 0-1 values with integer slack once rho >= 2 mu = 4 (a spare minute no longer earns).
#   mix, then penalize:   M(lam, rho) = 5 (1 - lam) + 13 lam + MU g+ + rho/2 (g+)^2
#   penalize, then mix:   C(lam, rho) = (1 - lam) value(a) + lam value(c)
from mpl_toolkits.mplot3d import proj3d
R0, R1 = 4.0, 20.0
LG, RG = np.meshgrid(np.linspace(0, 1, 61), np.linspace(R0, R1, 61))
def mix_first(lam, rho):
    g = np.maximum(1 - 2 * lam, 0.0)
    return 5 * (1 - lam) + 13 * lam + MU * g + 0.5 * rho * g * g
def ends(rho):
    return value(1, 5, rho), value(-1, 13, rho)
for rho in (4, 8, 12, 14, 20):
    va, vc = ends(rho)
    assert abs(mix_first(0, rho) - va) < 1e-9 and abs(mix_first(1, rho) - vc) < 1e-9
    assert abs(min(va, vc) - bound(rho)[0]) < 1e-9                 # the bound reads the two 0-1 ends
    lam = np.linspace(0, 1, 2001); m = mix_first(lam, rho)
    assert abs(m.min() - (9 - 2 / rho)) < 1e-4                      # the valley floor, 9 - 2/rho
assert abs(mix_first(3 / 7, 14) - (9 - 1 / 7)) < 1e-9
MZ = mix_first(LG, RG)
VAg, VCg = np.vectorize(lambda r: ends(r)[0])(RG), np.vectorize(lambda r: ends(r)[1])(RG)
CZ = (1 - LG) * VAg + LG * VCg
assert np.all(CZ >= MZ - 1e-9)
RR = np.linspace(R0, R1, 161)
FLOOR = np.array([9 - 2 / r for r in RR]); LSTAR = np.array([(1 - 2 / r) / 2 for r in RR])
lines.append("mixtures of a and c: valley floor 9 - 2/rho, %.2f at rho = 4 to %.2f at rho = 20; bound min(7 + rho/2, 13)" % (FLOOR[0], FLOOR[-1]))

def frame(ax, title):
    ax.set_xlim(0, 1); ax.set_ylim(R0, R1); ax.set_zlim(7, 17)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["a", "c"])
    ax.set_yticks([4, 12, 20]); ax.set_zticks([9, 13, 17])
    ax.set_xlabel("share of c", labelpad=-9); ax.set_ylabel(r"$\rho$", labelpad=-9)
    ax.tick_params(pad=-3, labelsize=7)
    ax.view_init(elev=22, azim=-128)
    ax.set_box_aspect((1, 1.2, 0.85))
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor("white"); axis.pane.set_edgecolor("#bbbbbb")
    ax.grid(False)
    ax.set_title(title, loc="left", pad=0, fontsize=8.5)

def bound_path(ax):
    ra = RR[RR <= 12]; rc = RR[RR >= 12]
    ax.plot(np.zeros_like(ra), ra, 7 + ra / 2, color=BLUE, lw=2.4, zorder=10)          # on a, up to rho* = 12
    ax.plot(np.ones_like(rc), rc, 13 + 0 * rc, color=BLUE, lw=2.4, zorder=10)          # on c after it
    ax.plot([0, 1], [12, 12], [13, 13], color=BLUE, lw=0.8, ls=":", zorder=10)
    ax.plot(np.zeros_like(RR), RR, [ends(r)[0] for r in RR], color=BLUE, lw=0.9, zorder=9)   # edge a
    ax.plot(np.ones_like(RR), RR, [ends(r)[1] for r in RR], color=ORANGE, lw=0.9, zorder=9)  # edge c

def p_mix(ax):
    frame(ax, "5  mix, then penalize")
    ax.plot_surface(LG, RG, np.where(MZ <= 17, MZ, np.nan), color="#9dc3e6", alpha=0.35, lw=0, shade=False)
    ax.plot_wireframe(LG, RG, np.where(MZ <= 17, MZ, np.nan), rstride=10, cstride=10, color=BLUE, lw=0.3, alpha=0.5)
    ax.plot(LSTAR, RR, FLOOR, color=BLUE, lw=1.3, ls="--", zorder=11)                   # the valley floor
    bound_path(ax)

def p_pen(ax):
    frame(ax, "6  penalize, then mix")
    ax.plot_surface(LG, RG, np.where(MZ <= 17, MZ, np.nan), color="#9dc3e6", alpha=0.18, lw=0, shade=False)
    ax.plot_surface(LG, RG, np.where(CZ <= 17, CZ, np.nan), color="#bbbbbb", alpha=0.45, lw=0, shade=False)
    ax.plot_wireframe(LG, RG, np.where(CZ <= 17, CZ, np.nan), rstride=10, cstride=60, color="k", lw=0.4, alpha=0.6)
    bound_path(ax)

fig, axs = plt.subplots(2, 3, figsize=(hs.WIDTH, 4.9))
ax6 = axs.ravel()
for ax, f in zip(ax6[:3], (p1, p2, p3)):
    f(ax)
    ax.set_xlabel("minutes late")
p5(ax6[3])
ax6[3].set_xlabel("minutes late")
ax6[3].set_title(r"4  $\rho=14$: only c, 13", loc="left", pad=14)
ax6[4].set_axis_off(); ax6[5].set_axis_off()
fig.tight_layout(h_pad=1.2, w_pad=0.8)
for k, f in ((4, p_mix), (5, p_pen)):
    pos = ax6[k].get_position()
    a3 = fig.add_axes([pos.x0 - 0.035, pos.y0 - 0.07, pos.width + 0.07, pos.height + 0.11], projection="3d")
    a3.patch.set_alpha(0)
    f(a3)
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig03_six_steps_v8.png")
print("\n".join(lines[-3:])); print("all checks passed")
