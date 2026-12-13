"""Figure 1 (v7): the architecture as one row of six labelled boxes, words only (9 Dec 2026).
Steps 1 to 3 are classical (pale fill), steps 4 to 6 are this paper's (white, ink frame).
Usage: python3 fig00_strip_v7.py [out.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import house_style as hs

STEPS = [("Original\nproblem", "one column\nper subunit"),
         ("Master LP", "prices and\nfirst-order bound"),
         ("Step-size\nunit", "a miss is a\nwhole unit"),
         ("Second-order\npricing", "price plus\nsquare"),
         ("Smart merge\nDP", "cumulative\nservice state"),
         ("Certificate", "a choice that\nmisses nothing")]

hs.setup()
W, H = hs.WIDTH, 1.25
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
gap, x0 = 0.17, 0.02
bw = (W - 2 * x0 - 5 * gap) / 6
bot, bh = 0.32, 0.86
for k, (title, sub) in enumerate(STEPS):
    x = x0 + k * (bw + gap)
    new = k >= 3
    ax.add_patch(FancyBboxPatch((x, bot), bw, bh, boxstyle="round,pad=0,rounding_size=0.05",
                                fc="white" if new else hs.PALE, ec=hs.INK if new else hs.GREY,
                                lw=1.0 if new else 0.7, zorder=2))
    ax.text(x + bw / 2, bot + bh - 0.07, f"{k + 1}", ha="center", va="top", fontsize=hs.FS_SMALL,
            color=hs.GREY, zorder=3)
    ax.text(x + bw / 2, bot + bh * 0.60, title, ha="center", va="center", fontsize=hs.FS, weight="bold",
            linespacing=1.0, zorder=3)
    ax.text(x + bw / 2, bot + bh * 0.20, sub, ha="center", va="center", fontsize=hs.FS_SMALL,
            linespacing=1.0, color=hs.INK, zorder=3)
    if k < 5:
        ax.add_patch(FancyArrowPatch((x + bw, bot + bh / 2), (x + bw + gap, bot + bh / 2),
                                     arrowstyle="-|>,head_length=0.25,head_width=0.12", color=hs.GREY,
                                     lw=0.8, mutation_scale=10, shrinkA=0, shrinkB=0, zorder=1))
for (k0, k1, label) in [(0, 2, "classical"), (3, 5, "this paper")]:
    xa, xb = x0 + k0 * (bw + gap), x0 + k1 * (bw + gap) + bw
    ax.plot([xa, xa, xb, xb], [0.24, 0.18, 0.18, 0.24], color=hs.GREY, lw=0.7)
    ax.text((xa + xb) / 2, 0.12, label, ha="center", va="top", fontsize=hs.FS_SMALL, color=hs.INK)
out = sys.argv[1] if len(sys.argv) > 1 else "fig00_strip_v7.png"
fig.savefig(out)
