"""Figure 4 (v7, 9 Dec 2026; was v6): pair costs of the square marked in (b): +4 on the narrow arc, +rho at P.
Figure 4 (v6): Example 2, two vehicles, one passenger P at node 4, one narrow road (2,4 shared).
(a) the LP prices: z and the two columns the master mixes; (b) the optimum v and its two columns.
Values from v4/transition.py (TV.lp, TV.optimum). Usage: python3 fig04_example2_v6.py [out.png]"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, _os.path.join(_ROOT, 'experiments'))
import numpy as np, matplotlib.pyplot as plt
import house_style as hs, transition as TV
hs.setup()
POS = {1: (0, 0), 2: (1.3, 1), 3: (1.3, -1), 4: (2.8, 1), 5: (2.8, -1), 6: (4.1, 0)}
res, yE, yU = TV.lp(); z = res.fun; v, j1, j2 = TV.optimum()
def path(ax, p, col, off, lw, ls="-"):
    n = [int(k) for k in p.split("-")]
    for a, b in zip(n, n[1:]):
        (x1, y1), (x2, y2) = POS[a], POS[b]; dx, dy = x2 - x1, y2 - y1; L = np.hypot(dx, dy)
        ox, oy = -dy / L * off, dx / L * off
        ax.plot([x1 + ox, x2 + ox], [y1 + oy, y2 + oy], color=col, lw=lw, ls=ls, solid_capstyle="round", zorder=3)
fig, axs = plt.subplots(1, 2, figsize=(hs.WIDTH, 2.35))
for ax, letter, title in zip(axs, "ab", (f"LP prices, z = {z:g}", f"optimum, v = {v:g}")):
    ax.set_xlim(-0.4, 4.5); ax.set_ylim(-1.35, 1.6); ax.set_aspect("equal"); ax.axis("off")
    for (s, t), _ in TV.A.items():
        narrow = (s, t) == TV.LINK
        hs.arc(ax, POS[s], POS[t], color=hs.INK if narrow else hs.LIGHT, lw=1.6 if narrow else 0.8, r=0.22)
    for k, xy in POS.items():
        hs.node(ax, xy, str(k), kind="focus" if k == 4 else ("end" if k in (1, 6) else "plain"), r=0.22)
    ax.text(2.8, 1.33, "P", ha="center", va="bottom", fontsize=hs.FS, style="italic")
    ax.set_title(f"({letter}) {title}", fontsize=hs.FS)
path(axs[0], "1-2-4-6", hs.BLUE, 0.06, 2.4); path(axs[0], "1-3-2-5-6", hs.BLUE, -0.06, 2.4, ls=(0, (3, 1.5)))
path(axs[1], TV.C[j1]["path"], hs.RUST, 0.06, 2.4); path(axs[1], TV.C[j2]["path"], hs.BLUE, -0.06, 2.4)
axs[1].text(2.05, 1.18, "+4", ha="center", va="bottom", fontsize=hs.FS_SMALL, color=hs.INK)
axs[1].text(3.08, 1.36, r"+$\rho$", ha="left", va="bottom", fontsize=hs.FS_SMALL, color=hs.INK)
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig04_example2_v7.png")
print("Figure 4: z =", z, " v =", v, " optimum columns", TV.C[j1]["path"], TV.C[j2]["path"])
