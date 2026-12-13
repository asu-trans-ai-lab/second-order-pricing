"""Figure D (v1) for the derivation doc: aggregation (merged states) on a three-flow, one-yard example.
Three car flows pass a yard that can classify one of them (capacity constraint: uses <= 1, integer slack).
Flow k costs USE[k] through the yard and BYPASS[k] around it. Price mu = 0, penalty weight rho = 12.
State: n, the number of flows that used the yard so far. Final charge omega(n) = (rho/2) max(n - 1, 0)^2.
(a) exact states n = 0..3: least path 15 = z_IP (flow 3 uses the yard).
(b) coarse merge {0}, [1,3]: the cell keeps its cheapest path (all three use the yard, 9) and is charged the least
    omega in its box, 0: merged bound 9; the back-tracked plan has n = 3 and true value 9 + 24 = 33; understated by 24.
(c) merge split at the limit {0}, {1}, [2,3]: merged bound 15 = z_IP; the plan with n = 1 has zero residual: certificate.
Usage: python3 figD_merge_v1.py [out.png]"""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import house_style as hs
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
hs.setup()
USE, BYPASS, RHO, CAP = [2, 3, 4], [6, 5, 9], 12, 1
omega = lambda n: RHO / 2 * max(n - CAP, 0) ** 2
plans = list(itertools.product((0, 1), repeat=3))
cost = lambda p: sum(USE[k] if p[k] else BYPASS[k] for k in range(3))
z_ip = min(cost(p) for p in plans if sum(p) <= CAP)
z_au = min(cost(p) + omega(sum(p)) for p in plans)
assert z_ip == 15 and z_au == 15
def merged(cells):            # cells: list of (lo, hi) boxes of n; DP keeps cheapest path per cell
    best = {}
    for p in plans:
        n = sum(p); cell = next(c for c in cells if c[0] <= n <= c[1])
        if cell not in best or cost(p) < cost(best[cell]): best[cell] = p
    vals = {c: cost(p) + min(omega(n) for n in range(c[0], c[1] + 1)) for c, p in best.items()}
    c0 = min(vals, key=lambda c: (vals[c], c)); p = best[c0]
    return vals[c0], p, cost(p) + omega(sum(p)), vals, best
zb, pb, Ub, _, _ = merged([(0, 0), (1, 3)])
zc, pc_, Uc, valsc, bestc = merged([(0, 0), (1, 1), (2, 3)])
assert (zb, sum(pb), Ub) == (9, 3, 33)
assert zc == 15 and valsc[(1, 1)] == 15 and valsc[(2, 3)] == 15 and sum(bestc[(1, 1)]) == 1
fig, axes = plt.subplots(1, 3, figsize=(hs.WIDTH, 2.75))
def frame(ax, title):
    ax.set_xlim(-0.75, 4.2); ax.set_ylim(-0.55, 4.15); ax.axis("off")
    ax.text(-0.7, 4.1, title, fontsize=hs.FS_SMALL, va="top")
    for k in range(3):
        ax.text(k + 0.5, 3.55, f"flow {k + 1}\n{USE[k]} | {BYPASS[k]}", fontsize=hs.FS_TINY, ha="center", va="center", color=hs.GREY)
    ax.text(3.75, 3.55, "charge\nω(n)", fontsize=hs.FS_TINY, ha="center", va="center", color=hs.GREY)
    for n in range(4):
        ax.text(-0.5, n, f"n = {n}", fontsize=hs.FS_TINY, ha="center", va="center", color=hs.GREY)
def arcs(ax, path=None, col=hs.LIGHT):
    for k in range(3):
        for n in range(k + 1):
            ax.plot([k, k + 1], [n, n], color=col, lw=0.6, zorder=1)
            ax.plot([k, k + 1], [n, n + 1], color=col, lw=0.6, zorder=1)
def nodes(ax):
    for k in range(4):
        for n in range(k + 1):
            ax.plot(k, n, "o", ms=4, mfc="white", mec=hs.INK, mew=0.7, zorder=3)
def walk(ax, p, col, lw=2.0):
    n = 0
    for k in range(3):
        ax.plot([k, k + 1], [n, n + p[k]], color=col, lw=lw, zorder=2); n += p[k]
    return n
def charges(ax, cells=None):
    for n in range(4):
        if cells is None:
            ax.text(3.75, n, f"{omega(n):g}", fontsize=hs.FS_SMALL, ha="center", va="center")
    if cells:
        for lo, hi in cells:
            ax.text(3.75, (lo + hi) / 2, f"{min(omega(n) for n in range(lo, hi + 1)):g}", fontsize=hs.FS_SMALL, ha="center", va="center")
def box(ax, k, lo, hi, col):
    ax.add_patch(FancyBboxPatch((k - 0.17, lo - 0.25), 0.34, hi - lo + 0.5, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fill=False, ec=col, lw=0.9, zorder=2))
ax = axes[0]; frame(ax, "exact states")
arcs(ax); nodes(ax); charges(ax)
walk(ax, (0, 0, 1), hs.BLUE)
ax.text(1.5, -0.45, "bound 15", fontsize=hs.FS_SMALL, ha="center", color=hs.BLUE)
ax = axes[1]; frame(ax, "merged: {0}, [1, 3]")
arcs(ax); nodes(ax)
for k in range(1, 4): box(ax, k, 1, k, hs.INK)
charges(ax, [(0, 0), (1, 3)])
walk(ax, pb, hs.RUST)
ax.text(1.5, -0.45, "bound 9; its plan truly costs 33", fontsize=hs.FS_SMALL, ha="center", color=hs.RUST)
ax = axes[2]; frame(ax, "merged: {0}, {1}, [2, 3]")
arcs(ax); nodes(ax)
for k in range(2, 4): box(ax, k, 2, k, hs.INK)
charges(ax, [(0, 0), (1, 1), (2, 3)])
walk(ax, (0, 0, 1), hs.BLUE)
ax.text(1.5, -0.45, "bound 15, a certificate", fontsize=hs.FS_SMALL, ha="center", color=hs.BLUE)
for ax, l in zip(axes, "abc"):
    hs.panel(ax, l, x=-0.02, y=1.0)
fig.tight_layout(w_pad=0.6)
out = sys.argv[1] if len(sys.argv) > 1 else "figD_merge_v1.png"
fig.savefig(out); print("z_IP", z_ip, "coarse", zb, "U", Ub, "split at limit", zc, "->", out)
