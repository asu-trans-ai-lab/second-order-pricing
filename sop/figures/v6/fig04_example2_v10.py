"""Figure 5 (v10, 9 Dec 2026): penalty written rho r^2, no 1/2: the labels read rho = 5 and 9 (computed as before at
rho/2-weights 10 and 18), and the pair cost of two pickups is 2 rho.
Figure 4 (v8, 9 Dec 2026): Example 2 as the penalty grows, at the LP prices: how the augmented (ASU) bound
works on two subunits. (a) the LP mixes half columns, z = 18; (b) rho = 10: the joint minimum takes whole
columns, path a without P (one minute late, pays rho/2) and path c with P, q = 25; the marks are the pair costs
of the square (+4 if both use arc (2,4), +rho if both pick up P), which this pair avoids; (c) rho = 18: the joint
minimum is the optimum with r = 0, q = 28 = v, a certificate below rho* = 20.
Values from experiments/transition.py (TV.lp, TV.optimum, TV.joint_min), checked before drawing.
Usage: python3 fig04_example2_v8.py [out.png]"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, _os.path.join(_ROOT, 'experiments'))
import numpy as np, matplotlib.pyplot as plt
import house_style as hs, transition as TV

# values, checked
res, yE, yU = TV.lp(); z = res.fun
muE, muG = -yE[2:4], -yU[0:2]
v, o1, o2 = TV.optimum()
assert abs(z - 18) < 1e-9 and v == 28
half = sorted(TV.lab(j) for j in range(TV.n) if res.x[j] > 1e-7)
assert half == ["1-2-4-6[P]", "1-3-2-5-6[]"] and all(abs(res.x[j] - 0.5) < 1e-9 for j in range(TV.n) if res.x[j] > 1e-7)
q10, a10, b10, r10 = TV.joint_min(muE, muG, 10)
q18, a18, b18, r18 = TV.joint_min(muE, muG, 18)
assert abs(q10 - 25) < 1e-9 and {TV.lab(a10), TV.lab(b10)} == {"1-2-5-6[]", "1-3-2-4-6[P]"} and sorted(r10) == [0, 0.0, 1.0]
assert abs(q18 - 28) < 1e-9 and {TV.lab(a18), TV.lab(b18)} == {"1-3-2-4-6[P]", "1-3-2-5-6[]"} and all(r == 0 for r in r18)

hs.setup()
POS = {1: (0, 0), 2: (1.3, 1), 3: (1.3, -1), 4: (2.8, 1), 5: (2.8, -1), 6: (4.1, 0)}
WITH_P, NO_P = hs.RUST, hs.BLUE

def path(ax, p, col, off, lw, ls="-"):
    n = [int(k) for k in p.split("-")]
    for a, b in zip(n, n[1:]):
        (x1, y1), (x2, y2) = POS[a], POS[b]; dx, dy = x2 - x1, y2 - y1; L = np.hypot(dx, dy)
        ox, oy = -dy / L * off, dx / L * off
        ax.plot([x1 + ox, x2 + ox], [y1 + oy, y2 + oy], color=col, lw=lw, ls=ls, solid_capstyle="round", zorder=3)

titles = (f"(a) LP: $z_{{LP}}$ = {z:g}", f"(b) ρ = 5: $z_{{AU}}$ = {q10:g}", f"(c) ρ = 9: $z_{{AU}}$ = {q18:g} = $z_{{IP}}$")
fig, axs = plt.subplots(1, 3, figsize=(hs.WIDTH, 2.05))
fig.subplots_adjust(left=0.01, right=0.99, top=0.86, bottom=0.02, wspace=0.06)
for ax, title in zip(axs, titles):
    ax.set_xlim(-0.4, 4.5); ax.set_ylim(-1.6, 1.75); ax.set_aspect("equal"); ax.axis("off")
    for (s, t), _ in TV.A.items():
        narrow = (s, t) == TV.LINK
        hs.arc(ax, POS[s], POS[t], color=hs.INK if narrow else hs.LIGHT, lw=1.6 if narrow else 0.8, r=0.22)
    for k, xy in POS.items():
        hs.node(ax, xy, str(k), kind="focus" if k == 4 else ("end" if k in (1, 6) else "plain"), r=0.22)
    ax.text(2.8, 1.33, "P", ha="center", va="bottom", fontsize=hs.FS, style="italic")
    ax.set_title(title, fontsize=hs.FS)
# (a) the LP: half of each column, both vehicles alike
path(axs[0], "1-2-4-6", WITH_P, 0.0, 2.0, ls=(0, (3, 1.5)))
path(axs[0], "1-3-2-5-6", NO_P, 0.0, 2.0, ls=(0, (3, 1.5)))
# (b) rho = 10: whole columns; path a is one minute late
path(axs[1], "1-2-5-6", NO_P, 0.0, 2.4)
path(axs[1], "1-3-2-4-6", WITH_P, 0.0, 2.4)
axs[1].text(2.05, 1.18, "+4", ha="center", va="bottom", fontsize=hs.FS_SMALL, color=hs.INK)
axs[1].text(3.08, 1.36, r"+$2\rho$", ha="left", va="bottom", fontsize=hs.FS_SMALL, color=hs.INK)
axs[1].text(3.55, -1.25, "1 min late", ha="center", va="top", fontsize=hs.FS_SMALL, color=NO_P)
def name(ax, upper, lower):
    if upper: ax.text(3.72, 0.72, upper[0], ha="left", va="center", fontsize=hs.FS_SMALL, color=upper[1])
    if lower: ax.text(3.72, -0.72, lower[0], ha="left", va="center", fontsize=hs.FS_SMALL, color=lower[1])
name(axs[0], None, ("b", NO_P)); name(axs[1], ("c", WITH_P), ("a", NO_P)); name(axs[2], ("c", WITH_P), ("b", NO_P))
# (c) rho = 18: the optimum, r = 0
path(axs[2], "1-3-2-4-6", WITH_P, 0.06, 2.4)
path(axs[2], "1-3-2-5-6", NO_P, -0.06, 2.4)
axs[2].text(3.55, -1.25, "r = 0", ha="center", va="top", fontsize=hs.FS_SMALL, color=hs.INK)
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig04_example2_v10.png")
print(f"Figure 4: z = {z:g}, q(10) = {q10:g}, q(18) = {q18:g} = v = {v:g}; residuals at 10: {r10}, at 18: {r18}")
