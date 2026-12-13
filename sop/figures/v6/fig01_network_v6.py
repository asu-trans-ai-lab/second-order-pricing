"""Figure 1 (v6): Example 1, the network of Ahuja, Magnanti and Orlin (1993, Fig. 16.1), arcs labelled (cost, time);
thick: the optimal path c = 1-3-2-4-6 (cost 13, time 13). Usage: python3 fig01_network_v6.py [out.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import house_style as hs
hs.setup()
ARCS = {(1, 2): (1, 10), (1, 3): (10, 3), (2, 4): (1, 1), (2, 5): (2, 3), (3, 2): (1, 2), (3, 4): (5, 7),
        (3, 5): (12, 3), (4, 5): (10, 1), (4, 6): (1, 7), (5, 6): (2, 2)}
OPT = [1, 3, 2, 4, 6]
cost = lambda p: sum(ARCS[(p[i], p[i + 1])][0] for i in range(len(p) - 1))
time = lambda p: sum(ARCS[(p[i], p[i + 1])][1] for i in range(len(p) - 1))
assert (cost(OPT), time(OPT)) == (13, 13) and (cost([1, 2, 5, 6]), time([1, 2, 5, 6])) == (5, 15)
P = {1: (0, 0.9), 2: (1.9, 1.8), 3: (1.9, 0.0), 4: (4.1, 1.8), 5: (4.1, 0.0), 6: (6.0, 0.9)}
# label position: fraction along the arc and side offset (perpendicular, in data units)
LAB = {(1, 2): (0.5, 0.22), (1, 3): (0.5, -0.22), (2, 4): (0.5, 0.18), (3, 5): (0.5, -0.18), (3, 2): (0.5, -0.30),
       (4, 5): (0.5, 0.32), (4, 6): (0.5, 0.22), (5, 6): (0.5, -0.22), (2, 5): (0.22, 0.20), (3, 4): (0.22, -0.20)}
fig, ax = hs.canvas(hs.WIDTH, 2.2)
ax.set_xlim(-0.45, 6.45); ax.set_ylim(-0.45, 2.25)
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
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig01_network_v6.png")
print("Figure 1: optimal path 1-3-2-4-6, cost 13, time 13 (checked)")
