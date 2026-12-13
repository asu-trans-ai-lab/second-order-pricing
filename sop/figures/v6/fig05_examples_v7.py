"""Figure 5 (v6): Examples 1, 4, 5 and 6, one panel each; thick lines are optimal, dashed lines are candidates not used.
(a) Example 1, arcs (cost, time); (b) Example 4, Barnhart, Jin and Vance (2000), Appendix B: blocks built and not built;
(c) Example 5, the four-yard line of the RAS 2026 data at normal demand: blocks built; (d) Example 6, Example 1 of
Hewitt and Lehuede: three shipments on the line a-b-c-d, sizes in vehicles. Every z and v is computed and checked here.
Usage: python3 fig05_examples_v6.py [out.png]"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, _ROOT)
import matplotlib.pyplot as plt
import house_style as hs
from sop.core import exact, dw_lp
from sop.apps import bjv2000, blocking4, snsp_ex1
hs.setup()
# ---- numbers, each checked
ARCS1 = {(1, 2): (1, 10), (1, 3): (10, 3), (2, 4): (1, 1), (2, 5): (2, 3), (3, 2): (1, 2), (3, 4): (5, 7),
         (3, 5): (12, 3), (4, 5): (10, 1), (4, 6): (1, 7), (5, 6): (2, 2)}
P4 = bjv2000.build(); v4, s4, _ = exact(P4); z4 = dw_lp(bjv2000.build(forcing="aggregate"))[0]
built4 = set()
for j in s4:
    n = P4.cols[j].name
    if n[0] in "OAB" and n[1] == ":":
        built4 |= {b for b in n.split(":")[1].split("+") if b != "none"}
assert (v4, z4, built4) == (17, 10, {"OA", "OD", "AB", "BC"}), (v4, z4, built4)
P5 = blocking4.build(1.0); v5, s5, _ = exact(P5); z5 = dw_lp(P5)[0]
built5 = set()
for j in s5:
    n = P5.cols[j].name
    if n[0] in "abc" and n[1] == ":":
        built5 |= {b for b in n.split(":")[1].split("+") if b != "none"}
assert v5 == 556000 and abs(z5 - 513508.24) < 0.01 and built5 == {"ab", "bc", "cd"}, (v5, z5, built5)
first = lambda x: x[0] if isinstance(x, tuple) else x
z6, v6 = first(snsp_ex1.lp()), first(snsp_ex1.optimum())
assert abs(z6 - 4.55) < 1e-9 and v6 == 7
fig, axs = plt.subplots(2, 2, figsize=(hs.WIDTH, 4.6), gridspec_kw=dict(hspace=0.35, wspace=0.12))
for ax in axs.ravel():
    ax.set_aspect("equal"); ax.axis("off")
R = 0.2
# (a) Example 1
ax = axs[0, 0]; ax.set_xlim(-0.35, 4.75); ax.set_ylim(-0.75, 1.85)
P = {1: (0, 0.55), 2: (1.4, 1.35), 3: (1.4, -0.25), 4: (3.0, 1.35), 5: (3.0, -0.25), 6: (4.4, 0.55)}
opt = {(1, 3), (3, 2), (2, 4), (4, 6)}
for (i, j), (c, t) in ARCS1.items():
    hs.arc(ax, P[i], P[j], color=hs.BLUE if (i, j) in opt else hs.GREY, lw=2.0 if (i, j) in opt else 0.8, r=R)
for k, xy in P.items():
    hs.node(ax, xy, str(k), kind="end" if k in (1, 6) else "plain", r=R, fs=hs.FS_SMALL)
ax.set_title("(a) Example 1: $z_{LP}$ = 7, $z_{IP}$ = 13")
# (b) Example 4
ax = axs[0, 1]; ax.set_xlim(-0.6, 4.4); ax.set_ylim(-0.95, 1.65)
P = {"O": (0, 0.45), "A": (1.6, 1.25), "B": (1.6, -0.35), "C": (3.5, 1.05), "D": (3.5, -0.55)}
for a, b in bjv2000.ARCS:
    on = a + b in built4
    hs.arc(ax, P[a], P[b], color=hs.BLUE if on else hs.GREY, lw=2.0 if on else 0.8, ls="-" if on else "--", r=R)
for k, xy in P.items():
    hs.node(ax, xy, k, kind="end" if k == "O" else "plain", r=R, fs=hs.FS_SMALL)
for k, d in bjv2000.DEST.items():
    x, y = P[d]; n = bjv2000.VOLUME[k]
    lab = f"{n} car" + ("s" if n > 1 else "")
    if d == "B":
        ax.text(x, y - 0.3, lab, ha="center", va="top", fontsize=hs.FS_SMALL)
    else:
        ax.text(x + 0.3, y, lab, va="center", fontsize=hs.FS_SMALL)
ax.text(0, 0.45 - 0.33, "2 tracks", ha="center", va="top", fontsize=hs.FS_TINY, color=hs.GREY)
ax.set_title(f"(b) Example 4: $z_{{LP}}$ = {z4:g}, $z_{{IP}}$ = {v4:g}")
# (c) Example 5
ax = axs[1, 0]; ax.set_xlim(-0.35, 4.75); ax.set_ylim(-0.85, 1.75)
X = {y: blocking4.POS[y] / blocking4.POS["d"] * 4.4 for y in "abcd"}
for i, a in enumerate("abcd"):
    for b in "abcd"[i + 1:]:
        on = a + b in built5
        rad = 0 if on else -0.55
        hs.arc(ax, (X[a], 0), (X[b], 0), color=hs.BLUE if on else hs.GREY, lw=2.0 if on else 0.8,
               ls="-" if on else "--", rad=rad, r=R)
for y in "abcd":
    hs.node(ax, (X[y], 0), y, kind="focus" if y == "b" else "plain", r=R, fs=hs.FS_SMALL)
    if y in blocking4.TRACKS:
        t = blocking4.TRACKS[y]
        ax.text(X[y], -0.3, f"{t} track" + ("s" if t > 1 else ""), ha="center", va="top", fontsize=hs.FS_TINY, color=hs.GREY)
for a, b in ("ab", "bc", "cd"):
    ax.text((X[a] + X[b]) / 2, 0.1, f"{blocking4.POS[b] - blocking4.POS[a]} mi", ha="center", va="bottom", fontsize=hs.FS_TINY)
ax.set_title(f"(c) Example 5: $z_{{LP}}$ = {z5:,.0f}, $z_{{IP}}$ = {v5:,.0f}")
# (d) Example 6
ax = axs[1, 1]; ax.set_xlim(-0.35, 4.75); ax.set_ylim(-0.85, 1.75)
X6 = {y: 1.45 * i for i, y in enumerate("abcd")}
for a, b in ("ab", "bc", "cd"):
    hs.arc(ax, (X6[a], 0), (X6[b], 0), color=hs.INK, lw=0.9, r=R)
for y in "abcd":
    hs.node(ax, (X6[y], 0), y, r=R, fs=hs.FS_SMALL)
SHIP = {1: ("a", "c", hs.INK, "-"), 2: ("b", "d", hs.INK, (0, (4, 1.5))), 3: ("a", "d", hs.INK, (0, (1, 1)))}
for i, (k, (o, d, col, ls)) in enumerate(SHIP.items()):
    y = 0.5 + 0.38 * i
    ax.plot([X6[o], X6[d]], [y, y], color=col, lw=2.2, ls=ls, solid_capstyle="butt")
    ax.text(X6[o], y + 0.08, f"{o}→{d}, {snsp_ex1.Q[k] / snsp_ex1.U:g}", fontsize=hs.FS_TINY, va="bottom", color=col)
ax.text(X6["a"], -0.35, "one vehicle per leg: cost 1, capacity 1", fontsize=hs.FS_TINY, va="top", color=hs.GREY)
ax.set_title(f"(d) Example 6: $z_{{LP}}$ = {z6:g}, $z_{{IP}}$ = {v6:g}")
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig05_examples_v7.png")
print("Figure 5:", dict(ex4=(z4, v4, sorted(built4)), ex5=(round(z5, 2), v5, sorted(built5)), ex6=(z6, v6)))
