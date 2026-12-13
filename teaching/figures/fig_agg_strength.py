"""Figure of Lesson 8a: the strength of state aggregation (merged states) in the joint minimum.
(a) Example 5 at rho = 1.01 rho*: gap closed by the merged bound against the states it builds (share of the exact
    program, 38,078 states), for three kinds of merge rule. Data: results/agg_ex5.txt and results/agg_ex5_value.txt,
    written by experiments/agg_ex5.py and agg_ex5_value.py and saved in experiments/reference/, read here unchanged.
(b) Generalized assignment c0520_2 (OR-Library): rho = 2(t - z) from the beam-search incumbent t; the merged bound after
    each refinement of Algorithm 2 against the tasks kept exact. Recomputed here by gap_solve.run("c0520_2").
Usage: python teaching/figures/fig_agg_strength.py [OUT.png]   (default teaching/figs/agg_strength.png)"""
import sys, re, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sop", "figures"))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import numpy as np
import house_style as hs
import matplotlib.pyplot as plt

hs.setup()
FS, FSS = 17, 15
plt.rcParams.update({"font.size": FS, "axes.labelsize": FS, "xtick.labelsize": FSS, "ytick.labelsize": FSS,
                     "lines.linewidth": 2.0, "axes.linewidth": 1.0, "savefig.dpi": 200})
RES = os.path.join(ROOT, "experiments", "reference")
EXACT = 38078


def read_agg():
    eq, kind = [], []
    for line in open(os.path.join(RES, "agg_ex5.txt")):
        m = re.match(r"(.+?): states ([\d,]+) \|.*1\.01: q [\d,.]+ \(\s*([\d.]+)%\)", line)
        if not m: continue
        name, st, pct = m.group(1), int(m.group(2).replace(",", "")), float(m.group(3))
        (eq if name.startswith(("exact", "width")) else kind).append((name, 100 * st / EXACT, pct))
    cg, on = [], False
    for line in open(os.path.join(RES, "agg_ex5_value.txt")):
        if line.startswith("rho ="): on = line.strip().startswith("rho = 1.01")
        m = re.match(r"\s*eps =\s*([\d.]+) gap: states\s+([\d,]+) \| bound [\d,.]+ \(\s*([\d.]+)%\)", line)
        if on and m:
            cg.append((float(m.group(1)), 100 * int(m.group(2).replace(",", "")) / EXACT, float(m.group(3))))
    return sorted(eq, key=lambda x: x[1]), sorted(set(cg), key=lambda x: x[1]), kind


def draw(gap):
    eq, cg, kind = read_agg()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.6, 5.2), gridspec_kw=dict(width_ratios=[1.15, 1]))
    ax.plot([p[1] for p in eq], [p[2] for p in eq], "o-", color=hs.INK, ms=9, label="equal width")
    cgu = sorted({(round(s, 3), g) for _, s, g in cg})
    ax.plot([p[0] for p in cgu], [p[1] for p in cgu], "s--", color=hs.BLUE, ms=9, label="cut by cost-to-go")
    ax.plot([p[1] for p in kind], [p[2] for p in kind], "^", color=hs.RUST, ms=11, ls="none", label="one row kind")
    keepvol = [p for p in kind if p[0].startswith("keep volume")][0]
    ax.annotate("", xy=(keepvol[1] + 5, 99), xytext=(keepvol[1] + 5, keepvol[2] + 1),
                arrowprops=dict(arrowstyle="<->", lw=1.2))
    ax.text(keepvol[1] + 8, 69, "same\n37,886\nstates:\n100%\nor 38.4%", ha="left", va="center", fontsize=FSS)
    ax.set_xlim(-4, 132); ax.set_ylim(-6, 108); ax.set_xticks(range(0, 101, 20))
    ax.set_xlabel("states built, % of the exact program"); ax.set_ylabel("gap closed, %")
    fig.legend(*ax.get_legend_handles_labels(), loc="lower left", bbox_to_anchor=(0.06, -0.01), ncol=3, fontsize=FSS, frameon=False, handlelength=1.6)
    ax.text(0.0, 1.03, "(a) Example 5, ρ = 1.01ρ*", transform=ax.transAxes, fontsize=FS, weight="bold", va="bottom")
    # (b)
    z, t, log = gap["z"], gap["t"], [x for x in gap["log"] if x[3] is not None]
    xs = [a for a, _, _, _ in log]; qs = [d for _, _, _, d in log]
    bx.axhline(t, color=hs.RUST, lw=2.0); bx.axhline(z, color=hs.GREY, lw=1.6, ls="--")
    bx.step(xs, qs, where="post", color=hs.BLUE, lw=2.2); bx.plot(xs, qs, "o", color=hs.BLUE, ms=9)
    if gap["feas"]:
        bx.plot(xs[-1], qs[-1], "o", ms=20, mfc="none", mec=hs.BLUE, mew=2.0)
    bx.text(0.2, t + 0.08, f"beam-search incumbent t = {t:.0f}", color=hs.RUST, fontsize=FSS, va="bottom")
    bx.text(0.2, z - 0.08, f"LP bound z = {z:.2f}", color=hs.GREY, fontsize=FSS, va="top")
    bx.text(xs[-1] - 0.4, qs[-1] - 0.25, "certificate", color=hs.BLUE, fontsize=FSS, ha="right", va="top")
    bx.set_xticks(xs); bx.set_xlim(-1, gap["n"]); bx.set_ylim(z - 0.6, t + 0.55)
    bx.set_xlabel(f"tasks kept exact (of {gap['n']})"); bx.set_ylabel("merged bound q̂")
    bx.text(0.0, 1.03, f"(b) GAP {gap['name']}, ρ = 2(t − z)", transform=bx.transAxes, fontsize=FS, weight="bold", va="bottom")
    fig.tight_layout(w_pad=2.0, rect=(0, 0.07, 1, 1))
    return fig


if __name__ == "__main__":
    import gap_solve
    g = gap_solve.run("c0520_2")
    print({k: g[k] for k in ("name", "m", "n", "z", "t", "th", "rho", "q", "feas", "cost", "v")}, g["log"])
    fig = draw(g); fig.savefig(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "teaching", "figs", "agg_strength.png"))
