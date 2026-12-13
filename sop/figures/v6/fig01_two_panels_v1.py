"""Figure 1 (V8.0): Example 1 as one figure with two panels, drawn at the print width 6.5 in (house fonts 9/8/7.5 pt).
(a) the network of Ahuja, Magnanti and Orlin (1993, Fig. 16.1), arcs labelled (cost, time), the optimal path O thick;
(b) the nine paths on the board: residual r = t_p - 14 across, cost up; early paths slide on integer slack to r = 0;
    the square is O at z_IP = 13.
Panel (a) is fig01_network_v6.py and panel (b) is picture 1 of fig_v2_steps_r4.py, put side by side unchanged.
Usage: python3 fig01_two_panels_v1.py [out.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
import house_style as hs
hs.setup()

# ---------------- data and checks
ARCS = {(1, 2): (1, 10), (1, 3): (10, 3), (2, 4): (1, 1), (2, 5): (2, 3), (3, 2): (1, 2), (3, 4): (5, 7),
        (3, 5): (12, 3), (4, 5): (10, 1), (4, 6): (1, 7), (5, 6): (2, 2)}
OPT = [1, 3, 2, 4, 6]
cost = lambda p: sum(ARCS[(p[i], p[i + 1])][0] for i in range(len(p) - 1))
time = lambda p: sum(ARCS[(p[i], p[i + 1])][1] for i in range(len(p) - 1))
PATHS = [("L′", [1, 2, 4, 6]), ("L", [1, 2, 5, 6]), ("O", [1, 3, 2, 4, 6]), ("1-2-4-5-6", [1, 2, 4, 5, 6]),
         ("E", [1, 3, 2, 5, 6]), ("1-3-4-6", [1, 3, 4, 6]), ("1-3-2-4-5-6", [1, 3, 2, 4, 5, 6]),
         ("1-3-5-6", [1, 3, 5, 6]), ("1-3-4-5-6", [1, 3, 4, 5, 6])]


def all_paths(i=1, seen=(1,)):
    if i == 6:
        yield list(seen); return
    for (a, b) in ARCS:
        if a == i:
            yield from all_paths(b, seen + (b,))


assert sorted(map(tuple, all_paths())) == sorted(tuple(p) for _, p in PATHS)          # the nine paths, all of them
CT = {n: (cost(p), time(p)) for n, p in PATHS}
assert CT["O"] == (13, 13) and CT["L"] == (5, 15) and CT["E"] == (15, 10) and CT["L′"] == (3, 18)
assert min(c for c, t in CT.values() if t <= 14) == 13                                # z_IP = 13, path O
T, ZIP, YMAX = 14, 13, 20
COL = {"L": hs.BLUE, "E": hs.INK, "O": hs.RUST, "L′": hs.PURPLE}

# ---------------- canvas
fig = plt.figure(figsize=(hs.WIDTH, 2.75))
ax = fig.add_axes([0.0, 0.10, 0.50, 0.80])            # (a) network, equal aspect
bx = fig.add_axes([0.62, 0.17, 0.37, 0.66])           # (b) board

# (a) the network, as in fig01_network_v6.py
P = {1: (0, 0.9), 2: (1.9, 1.8), 3: (1.9, 0.0), 4: (4.1, 1.8), 5: (4.1, 0.0), 6: (6.0, 0.9)}
LAB = {(1, 2): (0.5, 0.22), (1, 3): (0.5, -0.22), (2, 4): (0.5, 0.18), (3, 5): (0.5, -0.18), (3, 2): (0.5, -0.30),
       (4, 5): (0.5, 0.32), (4, 6): (0.5, 0.22), (5, 6): (0.5, -0.22), (2, 5): (0.22, 0.20), (3, 4): (0.22, -0.20)}
ax.set_xlim(-0.45, 6.45); ax.set_ylim(-0.45, 2.25); ax.set_aspect("equal"); ax.axis("off")
on = {(OPT[i], OPT[i + 1]) for i in range(len(OPT) - 1)}
for (i, j), (c, t) in ARCS.items():
    opt = (i, j) in on
    hs.arc(ax, P[i], P[j], color=hs.BLUE if opt else hs.GREY, lw=2.2 if opt else 0.9, head=9 if opt else 7)
    f, off = LAB[(i, j)]
    (x0, y0), (x1, y1) = P[i], P[j]
    dx, dy = x1 - x0, y1 - y0; n = (dx * dx + dy * dy) ** 0.5
    x, y = x0 + f * dx - off * dy / n, y0 + f * dy + off * dx / n
    hs.label_on(ax, (x, y), f"({c}, {t})", color=hs.BLUE if opt else hs.INK)
for k, xy in P.items():
    hs.node(ax, xy, str(k), kind="end" if k in (1, 6) else "plain")
ax.text(0.0, 1.0, "(a)", transform=ax.transAxes, ha="left", va="bottom", fontsize=hs.FS, weight="bold")

# (b) the board, as picture 1 of fig_v2_steps_r4.py
bx.axvline(0, color=hs.INK, lw=0.8, ls="--", zorder=2)
bx.text(0.12, YMAX - 0.4, "deadline", fontsize=hs.FS_SMALL, va="top")
for name, (c, t) in CT.items():
    bx.plot(t - T, c, "o", ms=4.6 if name in COL else 3.4, color=COL.get(name, hs.GREY), zorder=5)
bx.text(1.35, 5.4, "L  (+1)", color=hs.BLUE, fontsize=hs.FS, va="bottom")
bx.text(-3.75, 15.4, "E  (−4)", color=hs.INK, fontsize=hs.FS, va="bottom")
bx.text(-1.2, 13.5, "O  (−1)", color=hs.RUST, fontsize=hs.FS, ha="right", va="bottom")
bx.text(4.0, 2.45, "L′  (+4)", color=hs.PURPLE, fontsize=hs.FS, ha="center", va="top")
for r0, c, col in ((-1, 13, hs.RUST), (-4, 15, hs.INK)):                               # integer slack to r = 0
    bx.add_patch(FancyArrowPatch((r0 + 0.15, c), (-0.12, c), arrowstyle="-|>,head_length=0.28,head_width=0.14",
                                 mutation_scale=10, color=col, lw=0.9, ls=(0, (2, 1.5)), zorder=4))
bx.plot(0, ZIP, "s", ms=5, color=hs.RUST, zorder=6)
bx.text(0.25, ZIP - 0.3, "$z_{IP}$ = 13: best on time", color=hs.RUST, fontsize=hs.FS_SMALL, va="top")
bx.set_xlim(-6.6, 4.7); bx.set_ylim(0, YMAX)
bx.set_xticks([-6, -4, -2, 0, 2, 4]); bx.set_yticks([0, 5, 10, 15, 20])
bx.set_xlabel("minutes over the limit, r"); bx.set_ylabel("cost")
sec = bx.secondary_xaxis("top", functions=(lambda r: r + T, lambda t: t - T))
sec.set_xticks([8, 10, 12, 14, 16, 18]); sec.set_xlabel("travel time t (minutes)")
bx.text(-0.30, 1.13, "(b)", transform=bx.transAxes, ha="left", va="bottom", fontsize=hs.FS, weight="bold")

out = sys.argv[1] if len(sys.argv) > 1 else "fig01_two_panels_v1.png"
fig.savefig(out)
print("Figure 1: nine paths; O = 1-3-2-4-6 at (13, 13) is the best on time; saved", out)
