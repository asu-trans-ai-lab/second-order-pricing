"""Figure 8 (v7, 9 Dec 2026): the cumulative service state network on Example 3 (two machines, tasks 0-6), drawn in
the manner of Mahmoudi et al. (2019): one block per subunit, an opening and an ending layer per block, the state
handed from the ending layer of one subunit to the opening layer of the next, and each state drawn as a vector of
cells, one per task (Fig. 3 and Fig. 4(c) of that paper). A cell holds the count of the task so far: white 0,
grey 1, dark 2. An arc costs its column's c_p; the arc to the sink pays the priced miss and its
square, sum_i mu_i (n_i - 1) + (rho/2)(n_i - 1)^2 at the LP prices, rho = 4 (header "price + square -> total"). Blue: the least path, 91, with r = 0.
Four of the paths are drawn. Usage: python3 fig08_state_network_v7.py [out.png]"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, _ROOT); sys.path.insert(0, _os.path.join(_ROOT, 'experiments'))
import numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
import house_style as hs
from sop.apps import gap
from sop.core import dw_lp, al_value
hs.setup()
rho = 4
P = gap.build(); c = P.cols; z, lam, mu = dw_lp(P)
idx = {c[j].name: j for j in range(len(c))}
tasks = lambda s: [int(t) for t in s.split(":")[1].split(".")]


def counts(*cols):
    n = [0] * 7
    for s in cols:
        for t in tasks(s): n[t] += 1
    return n


g = lambda n: sum(mu[i] * (n[i] - 1) + rho / 2 * (n[i] - 1) ** 2 for i in range(7))      # the final arc: the square
s1 = ["m0:1.2.5", "m0:1.2.6"]
s2 = {"m0:1.2.5": ["m1:0.3.6", "m1:3.4.6"], "m0:1.2.6": ["m1:0.3.4.5", "m1:0.3.6"]}
vals = {(a, b): al_value(P, [idx[a], idx[b]], mu, rho) for a in s1 for b in s2[a]}
best = min(vals, key=vals.get)
assert abs(vals[best] - 91) < 1e-9 and counts(*best) == [1] * 7         # least path: every task once, r = 0

fig, ax = plt.subplots(figsize=(hs.WIDTH, 3.15))
X0, X1, X2, XS = 1.2, 4.55, 7.9, 11.45                                 # opening, hand-over, ending layers; sink
CW, CH = 0.21, 0.27                                                      # one cell per task
SW = 7 * CW
FILL = {0: "white", 1: "#cfcfcf", 2: "#4a4a4a"}
YB0, YB1 = -2.45, 2.45
ax.set_xlim(-0.75, 11.95); ax.set_ylim(YB0 - 0.6, YB1 + 0.45); ax.axis("off")


def strip(x, y, n, emph=False):
    """the state: one cell per task, holding the count of the task so far"""
    x0 = x - SW / 2
    for i, k in enumerate(n):
        ax.add_patch(Rectangle((x0 + i * CW, y - CH / 2), CW, CH, fc=FILL[k], ec=hs.INK, lw=0.4, zorder=3))
        ax.text(x0 + (i + 0.5) * CW, y, str(k), ha="center", va="center", fontsize=7, zorder=4,
                color="white" if k == 2 else hs.INK)
    ax.add_patch(Rectangle((x0, y - CH / 2), SW, CH, fc="none", ec=hs.BLUE if emph else hs.INK,
                           lw=1.5 if emph else 0.7, zorder=5))


def link(p, q, emph=False):
    hs.down(ax, p, q, color=hs.BLUE if emph else hs.GREY, lw=1.6 if emph else 0.8)


# the blocks, one per subunit, as in the vehicle blocks of Mahmoudi et al. (2019)
YB0, YB1 = -2.45, 2.45
for xa, xb, name in ((X0 - SW / 2 - 0.35, X1, "machine 0"), (X1, X2 + SW / 2 + 0.2, "machine 1")):
    ax.add_patch(Rectangle((xa + 0.04, YB0), xb - xa - 0.08, YB1 - YB0, fc=hs.PALE, ec="none", zorder=0))
    ax.text((xa + xb) / 2, YB1 + 0.08, name, ha="center", va="bottom")
for x, txt in ((X0, "opening layer"), (X1, "ending layer of machine 0,\nopening layer of machine 1"),
               (X2, "ending layer")):
    ax.text(x, YB0 - 0.08, txt, ha="center", va="top", fontsize=7, color=hs.GREY, linespacing=1.1)

# the vertical axis of the state, as in Fig. 4(c) of that paper
hs.down(ax, (-0.25, YB0), (-0.25, YB1), color=hs.INK, lw=0.7)
ax.text(-0.45, 0, "cumulative service state", rotation=90, ha="center", va="center", fontsize=8)

# the origin, with the task numbers over its cells
strip(X0, 0, [0] * 7)
for i in range(7):
    ax.text(X0 - SW / 2 + (i + 0.5) * CW, CH / 2 + 0.05, str(i), ha="center", va="bottom", fontsize=6, color=hs.GREY)
ax.text(X0 - SW / 2 - 0.06, CH / 2 + 0.05, "task", ha="right", va="bottom", fontsize=6, color=hs.GREY)

y1 = {s1[0]: 1.15, s1[1]: -1.15}
ys = [1.85, 0.6, -0.6, -1.85]; k = 0; ends = []
ax.add_patch(FancyBboxPatch((XS - 0.42, -0.2), 0.84, 0.4, boxstyle="round,pad=0.02", fc="white", ec=hs.INK, lw=0.8,
                            zorder=2))
ax.text(XS, 0, "sink", ha="center", va="center", zorder=3)
for a in s1:
    on = a == best[0]
    strip(X1, y1[a], counts(a), emph=on)
    link((X0 + SW / 2 + 0.05, 0.05 * np.sign(y1[a])), (X1 - SW / 2 - 0.05, y1[a]), on)
    hs.label_on(ax, (X0 + SW / 2 + 0.5 * (X1 - X0 - SW), 0.5 * y1[a] + 0.12 * np.sign(y1[a])),
                "{" + a.split(":")[1].replace(".", ",") + "}, " + f"{c[idx[a]].cost:g}", color=hs.BLUE if on else hs.INK)
    for b in s2[a]:
        n2 = counts(a, b); y2 = ys[k]; k += 1
        total = c[idx[a]].cost + c[idx[b]].cost + g(n2); assert abs(total - vals[(a, b)]) < 1e-9
        on2 = (a, b) == best
        strip(X2, y2, n2, emph=on2)
        link((X1 + SW / 2 + 0.05, y1[a]), (X2 - SW / 2 - 0.05, y2), on2)
        hs.label_on(ax, (X1 + SW / 2 + 0.5 * (X2 - X1 - SW), y1[a] + 0.5 * (y2 - y1[a])),
                    "{" + b.split(":")[1].replace(".", ",") + "}, " + f"{c[idx[b]].cost:g}", color=hs.BLUE if on2 else hs.INK)
        t = ax.text(X2 + SW / 2 + 0.12, y2, f"{g(n2):+g} → {total:g}", ha="left", va="center", fontsize=hs.FS_SMALL,
                    color=hs.BLUE if on2 else hs.INK)                   # the square, then the total of the path
        ends.append((t, y2, on2))
fig.canvas.draw()
inv = ax.transData.inverted()
for t, y2, on2 in ends:                                                  # the final arc starts where its text ends
    xe = inv.transform(t.get_window_extent(renderer=fig.canvas.get_renderer()).get_points())[1][0]
    link((xe + 0.1, y2), (XS - 0.45, 0.08 * y2), on2)
ax.text(X2 + SW / 2 + 0.12, YB1 + 0.08, "price + square → total", ha="left", va="bottom")
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig08_state_network_v7.png")
print("Figure 8: joint minimum", vals[best], "on", best, "; paths", {k: round(v, 2) for k, v in vals.items()})
