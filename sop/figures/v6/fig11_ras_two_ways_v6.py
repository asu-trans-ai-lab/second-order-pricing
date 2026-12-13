"""Figure 11 (v6): the RAS network solved two ways. Grey edge: a general solver, the yardstick for v.
Blue edge: ours, the master LP for the prices and no mixed-integer solver; each child of a yard split runs its own LP and
its own joint minimum. Usage: python3 fig11_ras_two_ways_v6.py [out.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import house_style as hs
hs.setup()
fig, ax = plt.subplots(figsize=(hs.WIDTH, 5.2)); ax.set_xlim(0, 12); ax.set_ylim(0.3, 12); ax.axis("off")
def box(x, y, w, h, title, body, ours):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.0,rounding_size=0.08",
                                ec={True: hs.BLUE, False: hs.GREY, None: hs.INK}[ours], fc="white",
                                lw=1.2 if ours else 0.8))
    if title:
        ax.text(x, y + h / 2 - 0.18, title, ha="center", va="top", fontsize=hs.FS, weight="bold")
        ax.text(x, y + h / 2 - 0.62, body, ha="center", va="top", fontsize=hs.FS_SMALL, linespacing=1.2)
    else:
        ax.text(x, y, body, ha="center", va="center", fontsize=hs.FS_SMALL, linespacing=1.2)
def arrow(p, q, lab=None, ls="-", rad=0.0):
    hs.down(ax, p, q, color=hs.GREY, ls=ls, rad=rad)
    if lab: ax.text((p[0] + q[0]) / 2 + 0.15, (p[1] + q[1]) / 2, lab, fontsize=hs.FS_SMALL, va="center")
box(6, 11.3, 8.0, 1.05, "RAS network, merchandise traffic", "block sequences and coupling rows: the column form of Section 3", None)
box(2.0, 8.9, 3.4, 1.7, "Way 1: the yardstick", "HiGHS branch-and-cut\non the whole 0-1 program", False)
box(2.0, 6.4, 3.4, 0.9, None, "v, the optimum", False)
box(8.2, 9.7, 6.8, 1.05, "Way 2, ours: the master LP", "the LP bound z and the row prices μ; penalty ρ = θρ*", True)
box(8.2, 7.6, 6.8, 2.3, "The joint minimum, no solver",
    "a search over the commodities; once their sequences are fixed,\neach block is built or not by comparing two numbers;\n"
    "bound at a node: fixed cost + least cost of the rest\n+ each block's and yard's least reachable row term", True)
box(8.2, 5.35, 6.8, 0.9, None, "q, and a certificate if the minimizer has r = 0", True)
box(8.2, 3.05, 6.8, 2.1, "If a gap is left: branch on a yard of interest",
    "one child per block set the yard may build (2ⁿ);\neach child re-priced by its own LP, bounded by\nmax(its LP, its q); then the next yard, layer by layer", True)
box(8.2, 0.95, 6.8, 0.9, None, "closed when every open child reaches v", True)
arrow((3.6, 10.78), (2.4, 9.75)); arrow((7.4, 10.78), (8.2, 10.22))
arrow((2.0, 8.05), (2.0, 6.85))
arrow((8.2, 9.17), (8.2, 8.75)); arrow((8.2, 6.45), (8.2, 5.8)); arrow((8.2, 4.9), (8.2, 4.1), "q < v"); arrow((8.2, 2.0), (8.2, 1.4))
arrow((4.8, 2.6), (4.8, 6.9), ls="--", rad=-0.35)
ax.text(3.2, 3.6, "each child:\nits own LP,\nits own joint\nminimum", fontsize=hs.FS_SMALL, ha="center", va="center", color=hs.GREY)
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig11_ras_two_ways_v6.png")
print("Figure 11 drawn")
