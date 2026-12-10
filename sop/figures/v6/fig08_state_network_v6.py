"""Figure 8 (v6): the cumulative service state network on Example 3 (two machines). A node holds the count of each
task 0-6 after the machines chosen so far; an arc costs its column's c_p; the arc to the sink pays the square
sum_i mu_i (n_i - 1) + (rho/2)(n_i - 1)^2 at the LP prices, rho = 4. Blue: the joint minimum. Usage: python3 ... [out.png]"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, _ROOT); sys.path.insert(0, _os.path.join(_ROOT, 'experiments'))
import numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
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
g = lambda n: sum(mu[i] * (n[i] - 1) + rho / 2 * (n[i] - 1) ** 2 for i in range(7))
s1 = ["m0:1.2.5", "m0:1.2.6"]
s2 = {"m0:1.2.5": ["m1:0.3.6", "m1:3.4.6"], "m0:1.2.6": ["m1:0.3.4.5", "m1:0.3.6"]}
fig, ax = plt.subplots(figsize=(hs.WIDTH, 2.9))
X0, X1, X2, XS, W, H = 0, 3.4, 7.0, 11.0, 1.5, 0.5
def box(x, y, txt, emph=False):
    ax.add_patch(FancyBboxPatch((x - W / 2, y - H / 2), W, H, boxstyle="round,pad=0.02", fc="white",
                                ec=hs.BLUE if emph else hs.INK, lw=1.4 if emph else 0.8, zorder=2))
    ax.text(x, y, txt, ha="center", va="center", zorder=3)
def link(p, q, emph=False):
    hs.down(ax, p, q, color=hs.BLUE if emph else hs.GREY, lw=1.6 if emph else 0.8)
vals = {(a, b): al_value(P, [idx[a], idx[b]], mu, rho) for a in s1 for b in s2[a]}
best = min(vals, key=vals.get)
box(X0, 0, "0000000"); ax.text(X0, -0.45, "origin", ha="center", va="top", color=hs.GREY)
box(XS, 0, "sink")
y1 = {s1[0]: 1.15, s1[1]: -1.15}; ys = [1.85, 0.6, -0.6, -1.85]; k = 0
for a in s1:
    on = a == best[0]
    box(X1, y1[a], "".join(map(str, counts(a))), emph=on)
    link((X0 + W / 2, 0), (X1 - W / 2, y1[a]), on)
    hs.label_on(ax, ((X0 + X1) / 2 - 0.1, y1[a] * 0.62), "{" + a.split(":")[1].replace(".", ",") + "}, " + f"{c[idx[a]].cost:g}",
                color=hs.BLUE if on else hs.INK)
    for b in s2[a]:
        n2 = counts(a, b); y2 = ys[k]; k += 1
        total = c[idx[a]].cost + c[idx[b]].cost + g(n2); assert abs(total - vals[(a, b)]) < 1e-9
        on2 = (a, b) == best
        box(X2, y2, "".join(map(str, n2)), emph=on2)
        link((X1 + W / 2, y1[a]), (X2 - W / 2, y2), on2)
        hs.label_on(ax, (X1 + W / 2 + 0.55 * (X2 - X1 - W), y1[a] + 0.55 * (y2 - y1[a])),
                    "{" + b.split(":")[1].replace(".", ",") + "}, " + f"{c[idx[b]].cost:g}", color=hs.BLUE if on2 else hs.INK)
        link((X2 + W / 2, y2), (XS - W / 2, 0), on2)
        hs.label_on(ax, (X2 + W / 2 + 0.42 * (XS - X2 - W), y2 + 0.42 * (0 - y2)), f"{g(n2):+g} → {total:g}",
                    color=hs.BLUE if on2 else hs.INK)
ax.text(X1, 2.35, "machine 0 chosen", ha="center", va="bottom")
ax.text(X2, 2.35, "machine 1 chosen", ha="center", va="bottom")
ax.set_xlim(-0.9, 11.9); ax.set_ylim(-2.25, 2.75); ax.axis("off")
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig08_state_network_v6.png")
print("Figure 8: joint minimum", vals[best], "on", best)
