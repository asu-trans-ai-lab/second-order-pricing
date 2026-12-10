"""Pictures 6 and 7 of "Example 1 in Five Pictures" (9 Dec 2026): the minimum behind every dot is one dynamic program
on the cumulative state, and merged states keep it a lower bound. Paths L (1-2-5-6, late), L' (1-2-4-6, very late),
E (1-3-2-5-6, early), O (1-3-2-4-6, optimal). Penalty rho r^2, no 1/2; integer slack s >= 0; price mu = 2.
The final charge splits as in (3.5) of the paper: g(n) = mu (n - b) + omega(n), omega(n) = min_s mu s + rho (n + s - b)^2,
so an arc carries the priced cost c + mu t and the final state pays the bowl omega(n) >= 0.
 6  one traveler, b = 14, rho = 6: (a) the state network, node by cumulative time n; (b) at node 6, the priced cost
    F(n), the bowl omega(n) and their sum; least 13 at O (n = 13) and L (n = 15); (c), (d) merged final states
    (Lemma 2): a cell keeps the least F and pays the least omega in it; cells [8, 14], [15, 18] give 7 = z_LR,
    cells [8, 11], [12, 13], [14], [15, 18] give 13 = z_IP.
 7  two travelers sharing b = 28, rho = 4 (= rho* for them): (a) traveler 1, then traveler 2, the state n carried
    across; (b) at the end, F2(n) + omega(n); least 18 at n = 28 (L then O, L' then E).
Usage: python3 fig_v2_dp.py OUTDIR"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import house_style as hs
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
hs.setup()
OUT = sys.argv[1] if len(sys.argv) > 1 else "."

# Ahuja, Magnanti and Orlin (1993), the six-node constrained shortest path: arc (i, j): (cost, time)
ARCS = {(1, 2): (1, 10), (1, 3): (10, 3), (2, 4): (1, 1), (2, 5): (2, 3), (3, 2): (1, 2), (3, 4): (5, 7),
        (3, 5): (12, 3), (4, 5): (10, 1), (4, 6): (1, 7), (5, 6): (2, 2)}
NAMED = {"L": [1, 2, 5, 6], "L′": [1, 2, 4, 6], "E": [1, 3, 2, 5, 6], "O": [1, 3, 2, 4, 6]}
COL = {"L": hs.BLUE, "E": hs.INK, "O": hs.RUST, "L′": hs.PURPLE}
MU = 2


def walk(nodes):
    c = sum(ARCS[a][0] for a in zip(nodes, nodes[1:])); t = sum(ARCS[a][1] for a in zip(nodes, nodes[1:]))
    return c, t


def all_paths(i=1, seen=(1,)):
    if i == 6:
        yield list(seen); return
    for (a, b) in ARCS:
        if a == i and b not in seen:
            yield from all_paths(b, seen + (b,))


PATHS = [walk(p) for p in all_paths()]
assert sorted(PATHS) == sorted([(3, 18), (5, 15), (13, 13), (14, 14), (15, 10), (16, 17), (24, 9), (24, 8), (27, 13)])
assert {k: walk(v) for k, v in NAMED.items()} == {"L": (5, 15), "L′": (3, 18), "E": (15, 10), "O": (13, 13)}

# the DP on (node, n): least cost to reach node j with cumulative time n
F = {(1, 0): 0}
for _ in range(6):
    for (i, n), c in list(F.items()):
        for (a, b), (ca, ta) in ARCS.items():
            if a == i and c + ca < F.get((b, n + ta), 1e9):
                F[(b, n + ta)] = c + ca
END = {n: c for (j, n), c in F.items() if j == 6}
assert END == {8: 24, 9: 24, 10: 15, 13: 13, 14: 14, 15: 5, 17: 16, 18: 3}


def omega(n, b, rho, mu=MU):
    return min(mu * s + rho * (n + s - b) ** 2 for s in range(0, 40))


def bowl(x, b, rho, mu=MU):                     # the drawn curve, exact at the integers when rho >= mu
    return np.where(x <= b, mu * (b - x), rho * (x - b) ** 2)


# one traveler, rho = 6
B1, R1 = 14, 6
Fp = {n: c + MU * (n - B1) for n, c in END.items()}                  # priced cost at the end
tot = {n: Fp[n] + omega(n, B1, R1) for n in END}
assert min(Fp.values()) == 7 and {n for n in Fp if Fp[n] == 7} == {10, 15}          # z_LR(2) = 7: E and L
assert [omega(n, B1, R1) for n in (10, 13, 14, 15, 18)] == [8, 2, 0, 6, 96]
assert min(tot.values()) == 13 and {n for n in tot if tot[n] == 13} == {13, 15} and tot[18] == 107
assert all(omega(n, B1, R1) == bowl(n, B1, R1) for n in range(0, 25))

# two travelers sharing 28 minutes, rho = 4
B2, R2 = 28, 4
F1 = {n: c + MU * (n - B1) for n, c in END.items()}                  # each traveler's priced column, b = 14 each
F2 = {}
for n1, f1 in F1.items():
    for n2, f2 in F1.items():
        F2[n1 + n2] = min(F2.get(n1 + n2, 1e9), f1 + f2)
tot2 = {n: F2[n] + omega(n, B2, R2) for n in F2}
pairs = [(c1 + c2, t1 + t2) for c1, t1 in PATHS for c2, t2 in PATHS]
zip2 = min(c for c, t in pairs if t <= B2)
assert min(F2.values()) == 14 and zip2 == 18 and min(tot2.values()) == 18 and {n for n in tot2 if tot2[n] == 18} == {28}
assert (zip2 - 14) / 1 ** 2 == 4                                                     # rho* = 4
z2 = lambda rho: min(F2[n] + omega(n, B2, rho) for n in F2)
assert z2(1) == 18 and z2(0.99) < 18                                                  # rho_min = 1: L + L, 2 late

# merged final cells, one traveler
def merged(cells):
    out = []
    for lo, hi in cells:
        inside = [n for n in END if lo <= n <= hi]
        if inside:
            fmin = min(Fp[n] for n in inside)
            out.append((fmin + min(omega(n, B1, R1) for n in range(lo, hi + 1)), lo, hi, fmin))
    return out


CELLS_A, CELLS_B = [(8, 14), (15, 18)], [(8, 11), (12, 13), (14, 14), (15, 18)]
assert min(v for v, *_ in merged(CELLS_A)) == 7 and min(v for v, *_ in merged(CELLS_B)) == 13
assert merged([(8, 18)])[0][0] == 7

NODE_Y = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 6: 5}


def save(fig, name):
    fig.savefig(os.path.join(OUT, name)); plt.close(fig)


# ---------- Picture 6 ----------
fig, grid = plt.subplots(2, 2, figsize=(hs.WIDTH, 5.9), gridspec_kw=dict(wspace=0.28, hspace=0.42))
(ax, bx), (cx, dx) = grid
for (i, n) in F:
    for (a, b), (ca, ta) in ARCS.items():
        if a == i and (b, n + ta) in F:
            ax.plot([n, n + ta], [NODE_Y[i], NODE_Y[b]], color=hs.LIGHT, lw=0.5, zorder=1)
for (i, n) in F:
    ax.plot(n, NODE_Y[i], "o", ms=2.6, color=hs.GREY, zorder=2)
for name, nodes in NAMED.items():
    n, xs, ys = 0, [0], [0]
    for a in zip(nodes, nodes[1:]):
        n += ARCS[a][1]; xs.append(n); ys.append(NODE_Y[a[1]])
    ax.plot(xs, ys, color=COL[name], lw=1.6, zorder=3)
    ax.plot(xs[-1], ys[-1], "o", ms=4.4, color=COL[name], zorder=4)
for name, (x, y, ha) in {"E": (10, 5.25, "center"), "O": (13, 5.25, "center"), "L": (15, 5.25, "center"),
                         "L′": (18, 5.25, "center")}.items():
    ax.text(x, y, name, color=COL[name], fontsize=hs.FS_SMALL, ha=ha, va="bottom")
ax.axvline(B1, color=hs.INK, lw=0.8, ls="--", zorder=0)
ax.text(B1 + 0.2, -0.45, "14", fontsize=hs.FS_SMALL, va="center")
ax.set_yticks(range(6)); ax.set_yticklabels([f"node {k}" for k in range(1, 7)])
ax.set_xlim(-0.5, 19.5); ax.set_ylim(-0.6, 5.8); ax.set_xticks([0, 5, 10, 14, 18])
ax.set_xlabel("cumulative time n (minutes)")
nn = np.linspace(7, 19, 300)
bx.axhspan(7, 13, color=hs.PALE, zorder=0, lw=0)
bx.plot(nn, bowl(nn, B1, R1), color=hs.INK, lw=1.6, zorder=2)
for n in END:
    named = {walk(v)[1]: k for k, v in NAMED.items()}.get(n)
    col = COL.get(named, hs.GREY)
    bx.plot(n, Fp[n], "o", ms=4.0, color=col, zorder=4)
    if tot[n] <= 30:
        bx.plot(n, tot[n], "o", ms=5.0, mfc="white", mec=col, mew=1.1, zorder=5)
        if tot[n] != Fp[n]:
            bx.plot([n, n], [Fp[n] + 0.4, tot[n] - 0.4], color=col, lw=0.7, ls=":", zorder=3)
bx.annotate("", xy=(18, 29.8), xytext=(18, 11.5), arrowprops=dict(arrowstyle="-|>", color=hs.PURPLE, lw=0.7, ls=":"))
bx.text(18.2, 27.2, "107", fontsize=hs.FS_SMALL, color=hs.PURPLE, ha="left")
bx.axhline(13, color=hs.RUST, lw=0.9, ls="--", zorder=1)
bx.text(10.4, 12.4, "13: O, L", fontsize=hs.FS_SMALL, color=hs.RUST, va="top")
bx.text(7.3, 5.6, "7: E, L", fontsize=hs.FS_SMALL, color=hs.INK, va="top")
bx.text(15.6, 1.0, "bowl ω(n)", fontsize=hs.FS_SMALL, color=hs.INK, ha="left", va="bottom")
bx.text(9.4, 2.0, "μ(14 − n)", fontsize=hs.FS_SMALL, color=hs.INK, ha="left", va="bottom")
bx.text(16.2, 6.4, "ρ(n − 14)²", fontsize=hs.FS_SMALL, color=hs.INK, ha="left", va="bottom")
bx.axvline(B1, color=hs.INK, lw=0.6, ls=":", zorder=0)
bx.set_xlim(7, 19); bx.set_ylim(0, 30); bx.set_xticks([8, 10, 12, 14, 16, 18]); bx.set_yticks([0, 7, 13, 20, 30])
bx.set_xlabel("time n at node 6"); bx.set_ylabel("cost")
hs.panel(ax, "a"); hs.panel(bx, "b")
NAME_AT = {walk(v)[1]: k for k, v in NAMED.items()}
# (c), (d): merged final states, drawn as Bertsekas draws hard aggregation: each cell is a footprint set (band) and
# the merged value is a step, constant on the cell; the open dots are the true values F(n) + omega(n) of panel (b).
# Every open dot lies on or above its step: the step function is a lower bound. The ringed dot is the plan
# back-tracked from the least cell; the dotted gap is what its cell understates.
for ax, cells, lab in ((cx, CELLS_A, "c"), (dx, CELLS_B, "d")):
    for k, (lo, hi) in enumerate(cells):
        ax.axvspan(lo - 0.45, hi + 0.45, color="#e8eef7" if k % 2 == 0 else "#f4f4f4", lw=0, zorder=0)
        ax.text(17.4 if lo == 15 else (lo + hi) / 2, 29.6, f"[{lo}, {hi}]" if hi > lo else f"[{lo}]", fontsize=hs.FS_TINY,
                color=hs.GREY, ha="center", va="top")
    for n in END:
        col = COL.get(NAME_AT.get(n), hs.GREY)
        if tot[n] <= 28:
            ax.plot(n, tot[n], "o", ms=4.6, mfc="white", mec=col, mew=1.1, zorder=5)
        else:
            ax.annotate("", xy=(n, 26.6), xytext=(n, 23.2), arrowprops=dict(arrowstyle="-|>", color=col, lw=0.8))
            ax.text(n + 0.15, 23.0, f"{tot[n]:g}", fontsize=hs.FS_TINY, color=col, va="bottom")
    vals = merged(cells)
    best = min(v for v, *_ in vals)
    for v, lo, hi, fmin in vals:
        nk = min((n for n in END if lo <= n <= hi), key=lambda n: (Fp[n], n))
        w = min(omega(n, B1, R1) for n in range(lo, hi + 1))
        assert v == Fp[nk] + w and all(tot[n] >= v for n in END if lo <= n <= hi)       # the step is under every dot
        ax.plot([lo - 0.45, hi + 0.45], [v, v], color=hs.BLUE, lw=2.4 if v == best else 1.6, zorder=6)
        xl = {(8, 11): 10.1, (12, 13): 12.2}.get((lo, hi), (lo + hi) / 2)
        yl, va = (v + 1.0, "bottom") if lo == hi else (v - 0.5, "top")
        ax.text(xl, yl, f"{Fp[nk]:g} + {w:g}", fontsize=hs.FS_TINY, color=hs.BLUE, ha="center", va=va, zorder=7)
    ax.set_xlim(7, 19); ax.set_ylim(0, 30); ax.set_xticks([8, 10, 12, 14, 16, 18]); ax.set_yticks([0, 7, 13, 20, 30])
    ax.set_xlabel("time n at node 6"); ax.set_ylabel("cost")
    hs.panel(ax, lab)
# (c): the least cell [8, 14] back-tracks to E, true 15: it understates by 8
cx.plot(10, 15, "o", ms=9, mfc="none", mec=hs.INK, mew=1.0, zorder=6)
cx.plot([10, 10], [7.4, 14.4], color=hs.INK, lw=0.8, ls=":", zorder=4)
cx.text(10.3, 10.8, "E: 15 − 7 = 8", fontsize=hs.FS_TINY, color=hs.INK, va="center")
cx.text(7.3, 19.0, "2 cells: bound 7", fontsize=hs.FS_SMALL, color=hs.BLUE)
# (d): the least cells give 13; [12, 13] back-tracks to O, true 13: no gap, O is optimal
dx.plot(13, 13, "o", ms=9, mfc="none", mec=hs.RUST, mew=1.0, zorder=6)
dx.text(11.6, 16.6, "O: 13 − 13 = 0", fontsize=hs.FS_TINY, color=hs.RUST, ha="center", va="bottom")
dx.text(7.3, 19.0, "4 cells: bound 13", fontsize=hs.FS_SMALL, color=hs.BLUE)
save(fig, "v2r4_step6.png")

# ---------- Picture 7: two travelers ----------
fig, (ax, bx) = plt.subplots(1, 2, figsize=(hs.WIDTH, 3.1), gridspec_kw=dict(wspace=0.28))
for n1 in F1:
    ax.plot([0, 1], [0, n1], color=hs.LIGHT, lw=0.5, zorder=1)
    for n2 in F1:
        ax.plot([1, 2], [n1, n1 + n2], color=hs.LIGHT, lw=0.4, zorder=1)
for n1 in F1:
    ax.plot(1, n1, "o", ms=3, color=hs.GREY, zorder=2)
for n in F2:
    ax.plot(2, n, "o", ms=3, color=hs.GREY, zorder=2)
for (p1, p2), dy in ((("L", "O"), 0.0), (("L′", "E"), 0.0), (("L", "L"), 0.0)):
    t1, t2 = walk(NAMED[p1])[1], walk(NAMED[p2])[1]
    ax.plot([0, 1], [0, t1], color=COL[p1], lw=1.5, zorder=3)
    ax.plot([1, 2], [t1, t1 + t2], color=COL[p2], lw=1.5, zorder=3)
ax.plot(0, 0, "o", ms=4, color=hs.INK, zorder=4)
ax.axhline(B2, color=hs.INK, lw=0.8, ls="--", zorder=0)
ax.text(2.07, 27.4, "28: L then O,\nL′ then E", fontsize=hs.FS_SMALL, va="top", linespacing=1.0)
ax.text(2.07, 30.4, "30: L then L", fontsize=hs.FS_SMALL, color=hs.BLUE, va="bottom")
ax.text(1.06, 15, "L", fontsize=hs.FS_SMALL, color=hs.BLUE, va="center")
ax.text(1.06, 18.6, "L′", fontsize=hs.FS_SMALL, color=hs.PURPLE, va="center")
ax.set_xlim(-0.15, 3.2); ax.set_ylim(0, 37); ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["start", "traveler 1", "traveler 2"])
ax.set_yticks([0, 10, 20, 28, 36]); ax.set_ylabel("cumulative time n (minutes)")
nn = np.linspace(18, 33, 400)
bx.axhspan(14, 18, color=hs.PALE, zorder=0, lw=0)
bx.plot(nn, bowl(nn, B2, R2), color=hs.INK, lw=1.6, zorder=2)
for n in F2:
    if 18 <= n <= 33:
        bx.plot(n, F2[n], "o", ms=2.8, color=hs.LIGHT, zorder=3)
        if tot2[n] <= 32:
            bx.plot(n, tot2[n], "o", ms=3.6, mfc="white", mec=hs.LIGHT, mew=0.8, zorder=3)
for n in (20, 25, 30):                                   # E + E, L + E, L + L: priced 14, lifted by the bowl
    assert F2[n] == 14
    bx.plot(n, 14, "o", ms=4.0, color=hs.INK, zorder=5)
    bx.plot(n, tot2[n], "o", ms=5.0, mfc="white", mec=hs.INK, mew=1.1, zorder=5)
    bx.plot([n, n], [14.5, tot2[n] - 0.5], color=hs.INK, lw=0.7, ls=":", zorder=4)
assert (tot2[20], tot2[25], tot2[30]) == (30, 20, 30) and F2[28] == 18 == tot2[28]
bx.plot(28, 18, "o", ms=6.0, mfc="white", mec=hs.RUST, mew=1.4, zorder=6)
bx.plot(28, 18, "o", ms=3.0, color=hs.RUST, zorder=7)
bx.axhline(18, color=hs.RUST, lw=0.9, ls="--", zorder=1)
bx.text(20.4, 18.5, "18 at n = 28", fontsize=hs.FS_SMALL, color=hs.RUST, va="bottom")
bx.text(22.4, 12.8, "14: E+E, L+E, L+L", fontsize=hs.FS_SMALL, color=hs.INK, va="top")
bx.text(32.8, 2.0, "bowl $ω_2$(n)", fontsize=hs.FS_SMALL, color=hs.INK, ha="right")
bx.axvline(B2, color=hs.INK, lw=0.6, ls=":", zorder=0)
bx.set_xlim(18, 33); bx.set_ylim(0, 32); bx.set_xticks([20, 24, 28, 32]); bx.set_yticks([0, 14, 18, 30])
bx.set_xlabel("total time n after traveler 2"); bx.set_ylabel("cost")
for a_, l in ((ax, "a"), (bx, "b")):
    hs.panel(a_, l)
save(fig, "v2r4_step7.png")


print("Pictures 6 and 7 ->", OUT, "| final states, one traveler:", len(END), "| two travelers:", len(F2))
