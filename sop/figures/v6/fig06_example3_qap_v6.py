"""Figure 6 (v6): Example 3 (generalized assignment c0207 cut to two machines) read as a quadratic assignment.
Each edge joins a column of machine 0 to a column of machine 1: K_pq = rho x tasks shared, and the pair's value at
the LP prices (rho = 4). Blue: the optimum 91; rust: the pair that leaves task 4 empty. Usage: python3 ... [out.png]"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, _ROOT); sys.path.insert(0, _os.path.join(_ROOT, 'experiments'))
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import house_style as hs
from sop.apps import gap
from sop.core import dw_lp, al_value, exact
hs.setup()
rho = 4
P = gap.build(); c = P.cols; z, lam, mu = dw_lp(P)
idx = {c[j].name: j for j in range(len(c))}
L = ["m0:1.2.5", "m0:1.2.6"]; R = ["m1:0.3.6", "m1:3.4.6", "m1:0.3.4.5"]
val = {(a, b): al_value(P, [idx[a], idx[b]], mu, rho) for a in L for b in R}
v, sel, _ = exact(P); opt = tuple(c[j].name for j in sel)
assert opt == ("m0:1.2.6", "m1:0.3.4.5") and v == 91
stall = ("m0:1.2.5", "m1:0.3.6")
tasks = lambda s: set(int(t) for t in s.split(":")[1].split("."))
fig, ax = plt.subplots(figsize=(hs.WIDTH, 2.7))
yl = {a: 2.0 - 1.6 * i for i, a in enumerate(L)}; yr = {b: 2.6 - 1.3 * i for i, b in enumerate(R)}
XL, XR, BW = 0.0, 6.0, 2.0
for a in L:
    for b in R:
        sh = len(tasks(a) & tasks(b)); isopt = (a, b) == opt; isst = (a, b) == stall
        col = hs.BLUE if isopt else (hs.RUST if isst else (hs.INK if sh else hs.GREY))
        lw = 2.4 if (isopt or isst) else (1.0 if sh else 0.7)
        ax.plot([XL + BW / 2, XR - BW / 2], [yl[a], yr[b]], color=col, lw=lw, ls="-" if (sh or isopt or isst) else ":", zorder=1)
        t = {("m0:1.2.5", "m1:0.3.6"): 0.18, ("m0:1.2.5", "m1:3.4.6"): 0.42, ("m0:1.2.5", "m1:0.3.4.5"): 0.30}.get((a, b), 0.80); xm = XL + BW / 2 + t * (XR - XL - BW); ym = yl[a] + t * (yr[b] - yl[a])
        hs.label_on(ax, (xm, ym), (f"{sh}ρ" if sh else "0") + f",  {val[(a, b)]:g}", color=col)
for a in L:
    ax.add_patch(FancyBboxPatch((XL - BW / 2, yl[a] - 0.28), BW, 0.56, boxstyle="round,pad=0.02", fc="white", ec=hs.INK, lw=0.8))
    ax.text(XL, yl[a], "{" + ", ".join(sorted(a.split(":")[1].split("."))) + "}" + f",  cost {c[idx[a]].cost:g}", ha="center", va="center")
for b in R:
    ax.add_patch(FancyBboxPatch((XR - BW / 2, yr[b] - 0.28), BW, 0.56, boxstyle="round,pad=0.02", fc="white", ec=hs.INK, lw=0.8))
    ax.text(XR, yr[b], "{" + ", ".join(sorted(b.split(":")[1].split("."))) + "}" + f",  cost {c[idx[b]].cost:g}", ha="center", va="center")
ax.text(XL, 2.75, "machine 0: its columns", ha="center", va="bottom")
ax.text(XR, 3.1, "machine 1: its columns", ha="center", va="bottom")
ax.set_xlim(-1.15, 7.15); ax.set_ylim(-0.45, 3.45); ax.axis("off")
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig06_example3_qap_v6.png")
print("Figure 6: optimum", v, "; stalled pair", val[stall], "; one machine moved:", val[("m0:1.2.6", "m1:0.3.6")], val[("m0:1.2.5", "m1:0.3.4.5")])
