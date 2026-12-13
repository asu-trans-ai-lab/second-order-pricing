"""Figures of Lesson 2c, the step-by-step proof of the augmented bound on Example 1 of the paper:
the network of Ahuja, Magnanti and Orlin (1993, Fig. 16.1), price mu = 2 on the time row, limit 14.
House style of the paper's figures (sop/figures/house_style.py), enlarged for reading on a screen.
Usage: python teaching/figures/proof_figs.py [OUTDIR]   (default teaching/figs)      (writes proof_rows.png, proof_bars_rho4.png, proof_bars_rho12.png,
                                          proof_step1.png, proof_threshold.png)"""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sop", "figures"))
import numpy as np
import house_style as hs
import matplotlib.pyplot as plt

hs.setup()
FS, FSS = 17, 15
plt.rcParams.update({"font.size": FS, "axes.labelsize": FS, "xtick.labelsize": FSS, "ytick.labelsize": FSS,
                     "lines.linewidth": 2.0, "axes.linewidth": 1.0, "savefig.dpi": 200})
PATHS = [("1-2-4-6", 3, 18), ("a", 5, 15), ("c", 13, 13), ("1-2-4-5-6", 14, 14), ("b", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
FULL = {"a": "a  1-2-5-6", "b": "b  1-3-2-5-6", "c": "c  1-3-2-4-6"}
MU, T = 2, 14
L = min(c + MU * (t - T) for _, c, t in PATHS)          # 7
V = min(c for _, c, t in PATHS if t <= T)               # 13
RSTAR = 2 * (V - L)                                     # 12
S1, S2, S3 = "#c9d5e8", "#dedede", "#f2cdb5"            # price part, room credit, square


def col(n):
    return hs.BLUE if n == "a" else hs.RUST if n == "c" else hs.GREY


def best(c, t, rho):
    """Best whole slack s >= 0 at price MU and penalty rho; a tie goes to the least slack, as in the labs. Returns (s, r, worth)."""
    room = max(T - t, 0)
    cand = [(c + MU * r + rho / 2 * r * r, -abs(r), s, r) for s in range(0, 41) for r in [t + s - T]]
    w, _, s, r = min(cand)
    return s, r, w


def fig_rows():
    """(a) the time row, a G row: each path's minutes, its whole slack, its miss; (b) an E row: no slack."""
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.4, 5.4), gridspec_kw=dict(width_ratios=[2.3, 1]))
    order = sorted(PATHS, key=lambda p: p[2])
    for y, (n, c, t) in enumerate(order):
        cc = col(n)
        if t < T:
            ax.plot([t, T], [y, y], color=hs.LIGHT, lw=5, solid_capstyle="butt", zorder=1)
        if t > T:
            ax.plot([T, t], [y, y], color=cc if n == "a" else hs.INK, lw=5, solid_capstyle="butt", zorder=2)
        ax.plot(t, y, "o", ms=9, color=cc, zorder=3)
    for y, (n, c, t) in enumerate(order):
        sl, mi = max(T - t, 0), max(t - T, 0)
        cc = col(n) if n in "abc" else hs.INK
        ax.text(19.6, y, f"{sl}", ha="center", va="center", fontsize=FSS, color=cc)
        ax.text(21.0, y, f"{mi}", ha="center", va="center", fontsize=FSS, color=cc)
    ax.text(19.6, len(order) - 0.2, "s", ha="center", va="bottom", fontsize=FSS, style="italic")
    ax.text(21.0, len(order) - 0.2, "r", ha="center", va="bottom", fontsize=FSS, style="italic")
    ax.text(19.6, -1.4, "", ha="center")
    ax.text(21.0, -1.4, "0", ha="center", va="center", fontsize=FSS)
    ax.plot(T, -1.4, "o", ms=10, mfc="white", mec=hs.INK, zorder=3)
    ax.text(13.6, -1.4, "LP: 0.8 a + 0.2 b, 14 on average", ha="right", va="center", fontsize=FSS)
    ax.axvline(T, color=hs.INK, lw=1.0, ls=":")
    ax.text(T, len(order) - 0.2, "limit 14", ha="center", va="bottom", fontsize=FSS)
    ax.set_yticks(list(range(len(order))) + [-1.4])
    ax.set_yticklabels([FULL.get(n, n) for n, _, _ in order] + [""])
    for lab, (n, _, _) in zip(ax.get_yticklabels(), order):
        lab.set_color(col(n) if n in "abc" else hs.INK)
    ax.set_xlim(7.4, 21.6); ax.set_ylim(-2.1, len(order) + 0.5)
    ax.set_xticks(range(8, 19, 2)); ax.set_xlabel("minutes used, t;  grey: whole slack s;  thick: miss r")
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    # (b) an E row: the passenger is picked up exactly once
    for k, (r, txt) in enumerate([(-1, "none"), (0, "one"), (1, "both")]):
        bx.plot(r, 0, "o", ms=11, color=hs.BLUE if r == 0 else hs.INK, zorder=3)
        bx.text(r, 0.22, {-1: "r = −1", 0: "r = 0", 1: "r = +1"}[r], ha="center", va="bottom", fontsize=FSS)
        bx.text(r, -0.25, txt, ha="center", va="top", fontsize=FSS)
    bx.axvspan(-0.94, -0.06, color=hs.PALE, lw=0); bx.axvspan(0.06, 0.94, color=hs.PALE, lw=0)
    bx.axhline(0, color=hs.INK, lw=0.8, zorder=1)
    bx.set_xlim(-1.6, 1.6); bx.set_ylim(-1.2, 1.0); bx.axis("off")
    bx.text(0, -0.85, "vehicles that pick up", ha="center", va="center", fontsize=FSS, color=hs.GREY)
    bx.text(0, 0.75, "no slack: s = 0", ha="center", va="bottom", fontsize=FSS)
    ax.text(-0.36, 1.02, "(a) a G row: time ≤ 14", transform=ax.transAxes, fontsize=FS, weight="bold", va="bottom")
    bx.text(0.0, 1.02, "(b) an E row: picked up once", transform=bx.transAxes, fontsize=FS, weight="bold", va="bottom")
    fig.tight_layout(w_pad=1.5)
    return fig


def fig_bars(rho):
    """Each path's worth at price 2 and penalty rho, split into the price part c + 2(t - 14) >= L,
    the room credit 2s >= 0 and the square (rho/2) r^2 >= 0."""
    fig, ax = plt.subplots(figsize=(10.4, 5.4))
    order = sorted(PATHS, key=lambda p: best(p[1], p[2], rho)[2], reverse=True)
    XMAX = 30
    for y, (n, c, t) in enumerate(order):
        s, r, w = best(c, t, rho)
        p1, p2, p3 = c + MU * (t - T), MU * s, rho / 2 * r * r
        assert abs(p1 + p2 + p3 - w) < 1e-9
        left = 0
        for val, fc in ((p1, S1), (p2, S2), (p3, S3)):
            if val > 0:
                ax.barh(y, min(val, XMAX - left), left=left, color=fc, edgecolor=hs.INK, lw=0.6, height=0.62)
                left += val
        if w > XMAX:
            ax.text(XMAX - 0.3, y, f"{w:.0f} →", ha="right", va="center", fontsize=FSS)
        else:
            ax.text(w + 0.3, y, f"{w:g}", va="center", fontsize=FSS, color=col(n) if n in "ac" else hs.INK)
    ax.axvline(L, color=hs.BLUE, lw=1.6, ls=":")
    ax.text(L, len(order) - 0.15, "L = 7", color=hs.BLUE, ha="center", va="bottom", fontsize=FSS)
    ax.axvline(V, color=hs.RUST, lw=1.6, ls="--")
    ax.text(V, len(order) - 0.15, "v = 13", color=hs.RUST, ha="center", va="bottom", fontsize=FSS)
    if rho < RSTAR:
        q = min(best(c, t, rho)[2] for _, c, t in PATHS)
        ax.axvline(q, color=hs.INK, lw=1.0, ls="-")
        ax.text(q, len(order) - 0.15, f"q = {q:g}", ha="center", va="bottom", fontsize=FSS)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([FULL.get(n, n) for n, _, _ in order])
    for lab, (n, _, _) in zip(ax.get_yticklabels(), order):
        lab.set_color(col(n) if n in "abc" else hs.INK)
    ax.set_xlim(0, XMAX); ax.set_ylim(-0.6, len(order) + 0.6)
    ax.set_xlabel(f"worth at price 2 and ρ = {rho:g}")
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(fc=S1, ec=hs.INK, lw=0.6, label="c + 2(t − 14)  ≥ L"),
                       Patch(fc=S2, ec=hs.INK, lw=0.6, label="2s  ≥ 0"),
                       Patch(fc=S3, ec=hs.INK, lw=0.6, label="(ρ/2) r²  ≥ 0")],
              loc="upper center", bbox_to_anchor=(0.45, -0.13), ncol=3, fontsize=FSS, frameon=False)
    fig.tight_layout()
    return fig


def fig_step1():
    """Each path at (miss r, priced cost c + 2r): no 0-1 path misses by less than 1; only the LP mix does."""
    fig, ax = plt.subplots(figsize=(9.0, 5.4))
    ax.axvspan(0.06, 0.94, color=hs.PALE, lw=0, zorder=0)
    ax.text(0.5, 20.5, "no 0-1 path\nmisses by\nless than 1", ha="center", va="center", fontsize=FSS, color=hs.GREY)
    ax.axhline(L, color=hs.BLUE, lw=1.4, ls=":")
    ax.text(4.5, L - 1.0, "L = 7", color=hs.BLUE, ha="right", va="top", fontsize=FSS)
    for n, c, t in PATHS:
        r = max(t - T, 0)
        ax.plot(r, c + MU * r, "o", ms=10, color=col(n), zorder=3)
        if n in "abc":
            ax.text(r + 0.14, c + MU * r, n, color=col(n), va="center", fontsize=FS, fontweight="bold")
    ax.plot(0, 7, "o", ms=11, mfc="white", mec=hs.INK, zorder=4)
    ax.annotate("LP: 0.8 a + 0.2 b", xy=(0, 7), xytext=(1.3, 11.0), fontsize=FSS,
                arrowprops=dict(arrowstyle="-", lw=0.9))
    ax.set_xlim(-0.4, 4.6); ax.set_ylim(3, 29); ax.set_xticks(range(5))
    ax.set_xlabel("miss r, minutes late (whole slack taken)"); ax.set_ylabel("priced cost c + 2r")
    fig.tight_layout()
    return fig


def fig_threshold():
    """Worth against rho: the bound is min(7 + rho/2, 13); at rho > 12 only c, with r = 0, is a minimizer."""
    fig, ax = plt.subplots(figsize=(9.0, 5.4))
    rho = np.linspace(0, 20, 401)
    q = np.min([[best(c, t, x)[2] for x in rho] for _, c, t in PATHS], axis=0)
    assert np.allclose(q, np.minimum(L + rho / 2, V))
    ra = rho[rho <= 18.5]
    ax.plot(ra, L + ra / 2, color=hs.BLUE, lw=1.4, ls="--")
    ax.plot(rho, [best(13, 13, x)[2] for x in rho], color=hs.RUST, lw=1.4, ls="--")
    ax.plot(rho, q, color=hs.BLUE, lw=4.0, zorder=3)
    ax.axvline(RSTAR, color=hs.INK, lw=1.0, ls=":")
    ax.annotate("", xy=(0.9, V), xytext=(0.9, L), arrowprops=dict(arrowstyle="<->", lw=1.2))
    ax.text(1.3, 10.6, "gap v − L = 6", va="center", fontsize=FSS)
    ax.text(RSTAR + 0.3, 6.0, "ρ* = 2(v − L) = 12", fontsize=FSS, va="bottom")
    ax.text(6.4, 9.0, "a: 7 + (ρ/2)·1²", color=hs.BLUE, fontsize=FSS, va="top")
    ax.text(19.8, V - 0.3, "c: r = 0, worth 13", color=hs.RUST, fontsize=FSS, ha="right", va="top")
    ax.text(0.4, 16.2, "below ρ = 4, c takes slack 0 and its spare\nminute earns back 2 − ρ/2: worth 11 + ρ/2", color=hs.RUST, fontsize=FSS, va="top")
    for x in (4, 10, 12):
        ax.plot(x, min(L + x / 2, V), "o", ms=8, color=hs.BLUE, zorder=4)
    ax.set_xlim(0, 20); ax.set_ylim(5, 16.6)
    ax.set_xlabel("penalty ρ"); ax.set_ylabel("worth at price 2")
    fig.tight_layout()
    return fig


ARCS = {(1, 2): (1, 10), (1, 3): (10, 3), (2, 4): (1, 1), (2, 5): (2, 3), (3, 2): (1, 2), (3, 4): (5, 7),
        (3, 5): (12, 3), (4, 5): (10, 1), (4, 6): (1, 7), (5, 6): (2, 2)}
POS = {1: (0, 0.9), 2: (1.9, 1.8), 3: (1.9, 0.0), 4: (4.1, 1.8), 5: (4.1, 0.0), 6: (6.0, 0.9)}
PA, PC = [1, 2, 5, 6], [1, 3, 2, 4, 6]


def fig_net_rho():
    """Where rho enters on the six nodes: path a (1 minute late) pays (rho/2)*1^2 on top of its priced cost;
    path c (1 minute early) takes a whole slack of 1 and pays no square. Rows: rho = 0, 4, 12."""
    sa = sum(ARCS[(PA[i], PA[i + 1])][0] for i in range(3)); ta = sum(ARCS[(PA[i], PA[i + 1])][1] for i in range(3))
    sc = sum(ARCS[(PC[i], PC[i + 1])][0] for i in range(4)); tc = sum(ARCS[(PC[i], PC[i + 1])][1] for i in range(4))
    assert (sa, ta, sc, tc) == (5, 15, 13, 13)
    fig, axes = plt.subplots(3, 2, figsize=(10.4, 6.0), gridspec_kw=dict(width_ratios=[1, 1.55]))
    ea = {(PA[i], PA[i + 1]) for i in range(3)}; ec = {(PC[i], PC[i + 1]) for i in range(4)}
    for row, rho in enumerate((0, 4, 12)):
        ax, tx = axes[row]
        ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-0.45, 6.45); ax.set_ylim(-0.45, 2.25)
        for (i, j) in ARCS:
            if (i, j) in ea: hs.arc(ax, POS[i], POS[j], color=hs.BLUE, lw=3.0, head=10)
            elif (i, j) in ec: hs.arc(ax, POS[i], POS[j], color=hs.RUST, lw=3.0, head=10)
            else: hs.arc(ax, POS[i], POS[j], color=hs.LIGHT, lw=1.0)
        for k, xy in POS.items():
            hs.node(ax, xy, str(k), kind="end" if k in (1, 6) else "plain", fs=FSS)
        wa = best(5, 15, rho)[2]; wc = best(13, 13, rho)[2]; q = min(best(c, t, rho)[2] for _, c, t in PATHS)
        tx.axis("off"); tx.set_xlim(0, 1); tx.set_ylim(0, 1)
        tx.text(0.0, 0.86, f"ρ = {rho}", fontsize=FS, weight="bold", va="center")
        tx.text(0.0, 0.58, f"a: 5 + 2·1 + ({rho}/2)·1² = {wa:g}", color=hs.BLUE, fontsize=FS, va="center")
        s_c, r_c, _ = best(13, 13, rho)
        rr = f"({r_c})".replace("-", "−") if r_c < 0 else f"{r_c}"
        tx.text(0.0, 0.32, f"c: 13 + 2·(−1) + 2·{s_c} + ({rho}/2)·{rr}² = {wc:g}", color=hs.RUST, fontsize=FS, va="center")
        note = {0: "q = 7: the price alone, the gap is 6", 4: "q = 9: a pays 2 for its one late minute",
                12: "q = 13 = v: a ties c; above 12 only c"}[rho]
        tx.text(0.0, 0.06, note, fontsize=FSS, va="center")
    fig.text(0.39, 0.985, "worth = cost + 2·(t − 14) + 2·s + (ρ/2)·r²,   price 2,   limit 14", fontsize=FSS, va="top")
    fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=0.4)
    return fig


FIGS = {"proof_net_rho.png": fig_net_rho, "proof_rows.png": fig_rows, "proof_bars_rho4.png": lambda: fig_bars(4),
        "proof_bars_rho12.png": lambda: fig_bars(12), "proof_step1.png": fig_step1,
        "proof_threshold.png": fig_threshold}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "teaching", "figs")
    for name, f in FIGS.items():
        fig = f(); fig.savefig(os.path.join(out, name)); plt.close(fig)
    print("L =", L, " v =", V, " rho* =", RSTAR)
