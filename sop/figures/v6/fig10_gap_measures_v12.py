"""v11 (9 Dec 2026, V8.3): panel (b) gap left removed at the author's word; (a) Example 2, (b) gap closed."""
"""Figure 8 (v9, 9 Dec 2026): penalty written rho r^2, no 1/2: rho* = v - z, every rho on the axes halves.
Figure 10 (v7, 9 Dec 2026): Example 1's panel moved into Figure 2(b); three panels in a row: (a) Example 2,
(b) gap left, (c) gap closed, one legend below; floor label reads Proposition 5 (paper-voice numbering).
Figure 10 (v6): the three gap measures. (a), (b): cost against the penalty rho on Examples 1 and 2: v (flat),
z (flat), the floor z + (v - z) rho/rho*, and q; (c) gap left (4.2) and (d) gap closed (4.3) against rho/rho* for every
example, marker at rho_v. Reads experiments/gap_measures.csv (written by gap_measures.py).
Usage: python3 fig10_gap_measures_v6.py [out.png]"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, os, csv
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt
import house_style as hs
hs.setup()
rows = list(csv.DictReader(open(_os.path.join(_ROOT, "experiments", "gap_measures.csv"))))
cur, G = {}, {}
for r in rows:
    cur.setdefault(r["example"], []).append((float(r["frac"]), float(r["gap_closed"]), float(r["bound"])))
    G.setdefault(r["example"], []).append((float(r["frac"]), float(r["gap_left"])))
# three hues only, safe for colour-blind readers (ink, blue, rust), one per problem class; within a class the line
# style and the marker tell the examples apart
SOLID, DASH, DOT = "-", (0, (5, 2)), (0, (1, 1.4))
# every curve is the augmented bound; for a colour-weak reader the class is told by colour, and within a class the
# line style and the marker tell the examples apart (ink, blue, rust only)
SER = {"1": (hs.INK, "P", SOLID), "2": (hs.INK, "o", DASH), "3": (hs.INK, "X", DOT),
       "4": (hs.BLUE, "s", SOLID), "5, normal demand": (hs.BLUE, "^", DASH), "5, double demand": (hs.BLUE, "D", DOT),
       "6": (hs.RUST, "v", SOLID)}
RV = {"1": 1.0, "3": 1.0, "2": 0.80, "4": 0.857, "5, normal demand": 0.616, "5, double demand": 0.166, "6": 0.020}
fig, (a2, b) = plt.subplots(1, 2, figsize=(hs.WIDTH, 2.9), gridspec_kw=dict(wspace=0.32))
fig.subplots_adjust(left=0.08, right=0.99, top=0.9, bottom=0.36)

def primal_dual(ax, ex, z, v, letter, mark=None):
    rs = v - z; d = v - z
    pts = sorted(cur[ex]); xs = [f * rs for f, g, B in pts]; ys = [B for f, g, B in pts]
    top = rs * 1.1
    ax.plot([0, top], [v, v], color=hs.RUST, lw=1.2, ls=(0, (5, 2))); ax.text(top, v + 0.04 * d, f"$z_{{IP}}$ = {v:g}", ha="right", va="bottom", color=hs.RUST)
    ax.plot([0, top], [z, z], color=hs.GREY, lw=1.2, ls=(0, (6, 2, 1, 2))); ax.text(top, z + 0.04 * d, f"$z_{{LP}}$ = {z:g}", ha="right", va="bottom", color=hs.GREY)
    ax.plot([0, rs], [z, v], color=hs.GREY, lw=0.9, ls=":")
    ax.plot(xs, ys, color=hs.BLUE, lw=2.0)
    ax.axvline(rs, color=hs.GREY, lw=0.7, ls=":")
    touch = min(x for x, y in zip(xs, ys) if y >= v - 1e-9)
    ax.plot([touch], [v], "o", ms=5, color=hs.BLUE, zorder=4)
    if mark:
        q0 = min(zip(xs, ys), key=lambda p: abs(p[0] - mark))[1]
        assert abs(q0 - 10) < 1e-6 and abs(100 * (q0 - z) / d - 50) < 1e-4, q0
        assert round(100 * (v - q0) / v, 1) == 23.1 and round(100 * d / v, 1) == 46.2
        ax.plot([mark, mark], [z, q0], color=hs.BLUE, lw=1.6); ax.plot([mark, mark], [q0, v], color=hs.RUST, lw=1.6)
        ax.plot([0.03 * rs] * 2, [z, v], color=hs.INK, lw=1.6)
        ax.text(0.06 * rs, z + 0.72 * d, "original gap\n46.2%", fontsize=hs.FS_SMALL)
        ax.text(mark + 0.04 * rs, z + 0.22 * d, "gap closed\n50%", fontsize=hs.FS_SMALL, color=hs.BLUE)
        ax.text(mark, v + 0.04 * d, "gap left 23.1%", fontsize=hs.FS_SMALL, color=hs.RUST, ha="center", va="bottom")
    ax.set_xlim(0, top); ax.set_ylim(z - 0.15 * d, v + 0.22 * d)
    ax.set_xticks([0, rs / 2, rs]); ax.set_xticklabels(["0", f"{rs / 2:g}", f"ρ* = {rs:g}"])
    ax.set_xlabel("penalty ρ"); ax.set_ylabel("cost")
    from matplotlib.ticker import MaxNLocator
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_title(f"({letter}) Example {ex}")

primal_dual(a2, "2", 18.0, 28.0, "a")
for ax, key, ylab, letter in ((b, "closed", "gap closed, %", "b"),):
    for ex, (col, mk, ls) in SER.items():
        if key == "closed" and ex in ("1", "3"):
            continue                         # Examples 1 and 3 lie on the floor (dashed)
        pts = sorted(G[ex]) if key == "left" else [(f, g) for f, g, B in sorted(cur[ex])]
        name = "Example " + ex.replace(", normal demand", ", normal").replace(", double demand", ", double")
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, lw=1.3, ls=ls, marker=mk, ms=3.6, mfc="white",
                mew=0.9, markevery=0.22)
        ax.plot([RV[ex]], [0 if key == "left" else 100], marker=mk, ms=5, color=col, mfc="white", mew=1.1, ls="none", zorder=3, clip_on=False)
    if key == "closed":
        ax.plot([0, 1], [0, 100], color=hs.INK, lw=0.8, ls=(0, (8, 3)), zorder=1)
        ax.text(0.58, 40, "floor of\nProposition 5\n(Examples 1, 3)", fontsize=hs.FS_SMALL, color=hs.INK, ha="left", va="top")
        ax.set_ylim(0, 104)
        from matplotlib.lines import Line2D
        hd = [Line2D([0], [0], color=col, ls=ls, lw=1.3, marker=mk, ms=5, mfc="white", mew=1.1) for col, mk, ls in SER.values()]
        nm = ["Example " + e.replace(", normal demand", ", normal").replace(", double demand", ", double") for e in SER]
        fig.legend(hd, nm, loc="lower center", ncol=4, fontsize=hs.FS_TINY, handlelength=2.8, columnspacing=1.2,
                   labelspacing=0.3, frameon=False, bbox_to_anchor=(0.53, 0.0))
    ax.set_xlim(0, 1.0); ax.set_xticks([0, 0.5, 1.0]); ax.set_xticklabels(["0", "50%", "100%"])
    ax.set_xlabel("ρ / ρ*"); ax.set_ylabel(ylab)
    ax.grid(axis="y", color=hs.PALE, lw=0.6); ax.set_axisbelow(True)
    ax.set_title(f"({letter}) {'gap left' if key == 'left' else 'gap closed'}")
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig10_gap_measures_v12.png")
print("Figure 11 v8 (two panels) written")
