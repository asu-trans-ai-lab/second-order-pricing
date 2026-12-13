"""Figure 12 (v6): the RAS 2026 network (Li and Zhou 2026), drawn from its node file: track nodes in light grey, yards by
level; the two boxes are the coordinate windows that select the regions of Section 6.2 in v4/part2/ras_small.py
(Alabama and Georgia: -87 < x < -83, 32.5 < y < 34.5; Georgia and northeast Florida: -85 < x < -80, 29.5 < y < 34.5).
Usage: python3 fig12_ras_regions_v6.py [out.png]"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, os, csv, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import house_style as hs
hs.setup()
NODE = _os.path.join(_ROOT, "data", "ras2026", "repo", "datasets", "l1", "node.csv")
rows = list(csv.DictReader(open(NODE)))
xy = lambda r: (float(r["x_coord"]), float(r["y_coord"]))
micro = [xy(r) for r in rows if r["node_type"] in ("micro", "gate")]
yards = {lv: [xy(r) for r in rows if r["node_type"] == "yard" and r["yard_level"] == lv] for lv in ("1.0", "2.0", "3.0")}
assert {k: len(v) for k, v in yards.items()} == {"1.0": 21, "2.0": 111, "3.0": 1345}
BOX = {"Alabama and Georgia": (-87, -83, 32.5, 34.5), "Georgia and northeast Florida": (-85, -80, 29.5, 34.5)}
fig, ax = plt.subplots(figsize=(hs.WIDTH, 3.9))
ax.set_aspect(1 / math.cos(math.radians(38)))
ax.scatter(*zip(*micro), s=0.15, c=hs.LIGHT, lw=0, rasterized=True, zorder=1)
ax.scatter(*zip(*yards["3.0"]), s=3, c=hs.GREY, lw=0, zorder=2, label="level 3: local and intermodal yards (1,345)")
ax.scatter(*zip(*yards["2.0"]), s=12, facecolors="white", edgecolors=hs.BLUE, lw=0.8, zorder=3, label="level 2: major flat yards (111)")
ax.scatter(*zip(*yards["1.0"]), s=30, c=hs.RUST, edgecolors="white", lw=0.5, zorder=4, label="level 1: hump yards (21)")
for (name, (x0, x1, y0, y1)), ls in zip(BOX.items(), ("-", "--")):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=hs.INK, lw=1.0, ls=ls, zorder=5))
ax.text(-87.3, 34.9, "Alabama and Georgia", ha="right", va="bottom", fontsize=hs.FS_SMALL, bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none"), zorder=6)
ax.text(-79.6, 29.6, "Georgia and\nnortheast Florida", ha="left", va="bottom", fontsize=hs.FS_SMALL, bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none"), zorder=6)
ax.set_xlim(-125, -66); ax.set_ylim(24.5, 50)
ax.axis("off")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=3, fontsize=hs.FS_SMALL, markerscale=1.2, handletextpad=0.3, columnspacing=1.2)
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig12_ras_regions_v6.png")
print("Figure 12: nodes", len(rows), "yards by level", {k: len(v) for k, v in yards.items()})
