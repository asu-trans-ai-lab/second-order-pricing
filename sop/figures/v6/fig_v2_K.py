"""Picture 9 of the teaching doc (v1, 9 Dec 2026): the pair matrix K of Example 2, block by block.

Example 2 (paper, Section 5): two vehicles go from node 1 to node 6 on the Example 1 network, each within 14 minutes;
exactly one picks up a passenger P at node 4 (one E row); if both use arc (2, 4) the cost rises by 4 (H, with
f(h) = 4 max{0, h - 1}). Each vehicle has 15 columns: the 9 paths, and the 6 paths through node 4 with P on board.
Between the two vehicles (Proposition 3(a)):
  E part   2 rho <e_p, e_q>  = 2 rho if both columns pick up P
  G part   2 rho <g_p, g_q>  = 0, since each time limit is one vehicle's own row
  H part   <h_p, W h_q>      = 4 if both columns use arc (2, 4)   (f(h) = -2h + 2h^2 on h in {0, 1, 2}, W = 4)
Within one vehicle K is not needed: one column per vehicle, and x^2 = x moves the diagonal into the column cost.

One command:  python sop/figures/v6/fig_v2_K.py   (writes derivation/v2/v2r4_K.png)
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import house_style as hs
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
hs.setup()
plt.rcParams.update({"axes.titlesize": 8.5, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5})

RHO = 5.0
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/derivation/v2/v2r4_K.png"
ARCS = {(1, 2): (1, 10), (1, 3): (10, 3), (2, 4): (1, 1), (2, 5): (2, 3), (3, 2): (1, 2),
        (3, 4): (5, 7), (3, 5): (12, 3), (4, 5): (10, 1), (4, 6): (1, 7), (5, 6): (2, 2)}


def paths(u, seen):
    if u == 6:
        yield [6]
        return
    for (a, b) in ARCS:
        if a == u and b not in seen:
            for p in paths(b, seen | {b}):
                yield [u] + p


P9 = [tuple(p) for p in paths(1, {1})]
assert len(P9) == 9
uses24 = lambda p: any(p[i:i + 2] == (2, 4) for i in range(len(p) - 1))
via4 = lambda p: 4 in p
# order: arc (2,4) paths, then other node-4 paths, then the rest; first without P, then with P
key = lambda p: (0 if uses24(p) else 1 if via4(p) else 2, sum(ARCS[e][1] for e in zip(p, p[1:])))
noP = sorted(P9, key=key)
withP = [p for p in noP if via4(p)]
COLS = [(p, 0) for p in noP] + [(p, 1) for p in withP]
assert len(COLS) == 15 and len(withP) == 6 and sum(uses24(p) for p in P9) == 4

e = np.array([pick for _, pick in COLS], float)            # E row: picks up P
h = np.array([1.0 if uses24(p) else 0.0 for p, _ in COLS])  # H row: uses arc (2, 4)
KE = 2 * RHO * np.outer(e, e)
KH = 4.0 * np.outer(h, h)
K12 = KE + KH                                               # G adds nothing between the vehicles
# check the H pair cost against f(h) = 4 max(0, h - 1) on two 0-1 uses
f = lambda n: 4 * max(0, n - 1)
for a in (0, 1):
    for b in (0, 1):
        assert f(a + b) - f(a) - f(b) + f(0) == 4 * a * b
vals = sorted(set(K12.ravel()))
assert vals == [0.0, 4.0, 2 * RHO, 2 * RHO + 4], vals

levels = [0, 4, 2 * RHO, 2 * RHO + 4]
cmap = ListedColormap(["white", "#e9c3a7", "#9dc3e6", "#4a6fa5"])
norm = BoundaryNorm([-0.5, 2, 7, 12, 16], cmap.N)


def panel(ax, M, title):
    ax.imshow(M, cmap=cmap, norm=norm, interpolation="none")
    n = M.shape[0]
    ax.set_xticks([]); ax.set_yticks([])
    for x in (8.5,):
        ax.axvline(x, color=hs.INK, lw=0.6); ax.axhline(x, color=hs.INK, lw=0.6)
    ax.set_xlim(-0.5, n - 0.5); ax.set_ylim(n - 0.5, -0.5)
    for s in ax.spines.values():
        s.set_linewidth(0.6)
    # group labels: without P (9) and with P (6); arc (2, 4) columns marked by a short bar
    ax.text(4, n + 0.4, "no P", ha="center", va="top", fontsize=7.5)
    ax.text(11.5, n + 0.4, "P", ha="center", va="top", fontsize=7.5)
    ax.text(-0.9, 4, "no P", ha="right", va="center", fontsize=7.5, rotation=90)
    ax.text(-0.9, 11.5, "P", ha="right", va="center", fontsize=7.5, rotation=90)
    for i in np.where(h > 0)[0]:
        ax.plot([i - 0.45, i + 0.45], [-0.85, -0.85], color=hs.RUST, lw=2.2, clip_on=False, solid_capstyle="butt")
    ax.set_title(title, loc="left", pad=10)


fig, axs = plt.subplots(1, 3, figsize=(hs.WIDTH, 2.75))
panel(axs[0], KE, r"(a) E: $2\rho\langle e_p,e_q\rangle$")
panel(axs[1], KH, r"(b) H: $\langle h_p,W h_q\rangle$")
panel(axs[2], K12, r"(c) pair cost = (a) + (b)")
for ax, m, txt in ((axs[0], 2 * RHO, "10"), (axs[1], 4, "4"), (axs[2], 2 * RHO + 4, "14")):
    i, j = np.argwhere((KE if ax is axs[0] else KH if ax is axs[1] else K12) == m)[0]
    ax.text(j, i, txt, ha="center", va="center", fontsize=7, color="white" if m > 12 else hs.INK)
fig.text(0.5, 0.01, "rows: the 15 columns of vehicle 1; columns: the 15 of vehicle 2; a bar marks a column on arc (2, 4)",
         ha="center", fontsize=7.5)
fig.subplots_adjust(left=0.05, right=0.99, top=0.86, bottom=0.14, wspace=0.28)
fig.savefig(OUT, dpi=300)
print("rho = %g: pickup pairs %d, arc pairs %d, both %d; entries %s" %
      (RHO, int((KE > 0).sum()), int((KH > 0).sum()), int(((KE > 0) & (KH > 0)).sum()), vals))
print("columns:", ["-".join(map(str, p)) + ("+P" if k else "") for p, k in COLS])
print("wrote", OUT)
