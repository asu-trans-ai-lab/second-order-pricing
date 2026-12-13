"""Figure 7 (v2): Example 5, yard b as the yard of interest: build, merge, compete.
Top left, demand 1.0x: neither a->c nor b->c served, yard b builds b->d; serving either one makes yard b build b->c
and yard c build c->d, the corridor b->c->d, which the other then rides.
Top right, demand 2.0x: serving both is infeasible (yard b or segment b-c overflows).
Bottom: the rows the three columns share at yard b and their entries of K (from make_figs.py, unchanged).
Plans and values: sop.apps.blocking4 with sop.core.exact, checked below before drawing.
Version 6: house style, with the load on block b->c in each plan (800, 850, 950 cars; minimum 700).
Version 7: the top-left note in words, no second difference.
Usage: python3 fig07_yard_b_v7.py [out.png]"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, _ROOT)
import house_style as hs
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from sop.core import exact
from sop.apps import blocking4

def plan(P, si, sj):
    allowed = {k: list(P.by_k[k]) for k in P.subunits}
    for k, s in (("kac", si), ("kbc", sj)):
        allowed[k] = [c for c in P.by_k[k] if ("unserved" in P.cols[c].name) != bool(s)]
    out = exact(P, allowed=allowed)
    return out[0], (sorted(P.cols[j].name for j in out[1]) if out[1] is not None else None)

P1, P2 = blocking4.build(1.0), blocking4.build(2.0)
V = {(i, j): plan(P1, i, j) for i in (0, 1) for j in (0, 1)}
assert [V[k][0] for k in ((1, 1), (1, 0), (0, 1), (0, 0))] == [556000, 646000, 628000, 599500]
assert V[1, 1][0] - V[1, 0][0] - V[0, 1][0] + V[0, 0][0] == -118500
assert "b:bd" in V[0, 0][1] and "c:none" in V[0, 0][1]                       # neither served: yard b builds b->d
for k in ((1, 1), (1, 0), (0, 1)):
    assert "b:bc" in V[k][1] and "c:cd" in V[k][1]                            # either served: b->c and c->d built
assert plan(P2, 1, 1)[0] in (None, float("inf")) or plan(P2, 1, 1)[1] is None  # both at 2.0x: infeasible
def load_bc(cols):
    """cars on block b->c in a plan: every served flow whose block sequence contains bc."""
    return sum(blocking4.DEMAND[(n[0], n[1])] for n in cols if ":" in n and n[0] in "abcd" and n[1] in "abcd"
               and n[2] == ":" and "bc" in n.split(":")[1].split("+"))
LOAD = {k: load_bc(V[k][1]) for k in V}
assert LOAD == {(0, 0): 0, (1, 0): 800, (0, 1): 850, (1, 1): 950}, LOAD
assert blocking4.min_cars(("b", "c")) == 700

hs.setup()
INK, Q, BLUE, OR, GR, LB = hs.INK, hs.GREY, hs.BLUE, hs.RUST, hs.LIGHT, "#dce6f2"
X = {"a": 0, "b": 2.3, "c": 6.6, "d": 10}

def line(ax, y, hub=True):
    ax.plot([0, 10], [y, y], color=GR, lw=1)
    for n, x in X.items():
        h = hub and n == "b"
        ax.add_patch(Circle((x, y), 0.36, fc=(LB if h else "white"), ec=(BLUE if h else GR), lw=(1.8 if h else 1.1), zorder=3))
        ax.text(x, y, n, ha="center", va="center", fontsize=9, zorder=4)

def block(ax, u, v, y, col=INK, lw=2.0, ls="-", rad=-0.35, dy=0.25):
    ax.annotate("", xy=(X[v] - 0.38, y + dy), xytext=(X[u] + 0.38, y + dy),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=lw, ls=ls, connectionstyle=f"arc3,rad={rad}"))

fig = plt.figure(figsize=(hs.WIDTH, 5.0))
# top left: demand 1.0x
ax = fig.add_axes([0.02, 0.50, 0.47, 0.46]); ax.set_xlim(-0.6, 10.6); ax.set_ylim(-1.9, 7.4); ax.axis("off")
ax.text(-0.5, 7.2, "Demand 1.0×: either flow opens the corridor b→c→d", fontsize=9, va="top")
ax.text(-0.5, 6.45, "the other flow then rides it: they complement", fontsize=8.5, color=BLUE, weight="bold", va="top")
line(ax, 3.4)
block(ax, "b", "d", 3.4, col=GR, lw=1.6, rad=-0.3)
ax.text(6.2, 5.35, "block b→d", fontsize=8, color=Q, ha="center")
ax.text(-0.5, 2.55, "neither flow served; cost 599,500", fontsize=8, color=Q)
line(ax, 0.0)
block(ax, "b", "c", 0.0, lw=2.2, rad=-0.35)
block(ax, "c", "d", 0.0, lw=2.2, rad=-0.35)
ax.annotate("", xy=(X["c"] - 0.3, 0.4), xytext=(X["a"] + 0.3, 0.4),
            arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.4, ls="--", connectionstyle="arc3,rad=-0.42"))
ax.annotate("", xy=(X["c"] - 0.35, 0.33), xytext=(X["b"] + 0.35, 0.33),
            arrowprops=dict(arrowstyle="-|>", color=OR, lw=1.4, ls=":", connectionstyle="arc3,rad=-0.6"))
ax.text(1.0, 1.75, "a→c", color=BLUE, fontsize=8, ha="center")
ax.text(5.75, 1.7, "b→c", color=OR, fontsize=8, ha="center")
ax.text(8.3, 1.25, "blocks b→c, c→d", fontsize=8, ha="center")
ax.text(-0.5, -0.62, "a→c, b→c or both served: 800, 850 or 950 cars on b→c (min. 700)", fontsize=8, ha="left", va="top", color=INK)
ax.text(-0.5, -1.25, "cost 646,000, 628,000 or 556,000", fontsize=8, ha="left", va="top", color=Q)
# top right: demand 2.0x
ax = fig.add_axes([0.51, 0.50, 0.47, 0.46]); ax.set_xlim(-0.6, 10.6); ax.set_ylim(-1.2, 7.4); ax.axis("off")
ax.text(-0.5, 7.2, "Demand 2.0×: b→c overflows yard b or segment b–c", fontsize=9, va="top")
ax.text(-0.5, 6.45, "serving both is infeasible: they compete", fontsize=8.5, color=OR, weight="bold", va="top")
line(ax, 1.4)
block(ax, "b", "c", 1.4, lw=2.2, rad=-0.35)
ax.annotate("", xy=(X["c"] - 0.3, 1.8), xytext=(X["a"] + 0.3, 1.8),
            arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.4, ls="--", connectionstyle="arc3,rad=-0.45"))
ax.annotate("", xy=(X["c"] - 0.35, 1.73), xytext=(X["b"] + 0.35, 1.73),
            arrowprops=dict(arrowstyle="-|>", color=OR, lw=1.4, ls=":", connectionstyle="arc3,rad=-0.6"))
ax.text(2.6, 4.75, "a→c, 200 cars (via b)", color=BLUE, fontsize=8, ha="center")
ax.text(5.6, 3.95, "b→c, 300 cars", color=OR, fontsize=8, ha="center")
ax.text(X["b"] - 0.4, 0.55, "yard b: ≤ 1,000 cars\ntransferred", ha="center", fontsize=8, color=BLUE, va="top")
ax.text(7.3, 0.55, "segment b–c ≤ 1,500 cars", ha="center", fontsize=8, color=Q, va="top")
# bottom: rows shared at yard b and the entries of K (as in make_figs.py)
ax = fig.add_axes([0.02, 0.01, 0.96, 0.46]); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 5)
rows = [("G: a→c uses block b→c", "−1", "1", "0"), ("G: b→c uses block b→c", "−1", "0", "1"),
        ("G: minimum volume of b→c", "14", "−2", "−3"), ("H: cars transferred at b (≤ 20)", "0", "2", "0"),
        ("H: segment b–c (≤ 30)", "0", "2", "3")]
ax.text(0.05, 4.75, "Rows shared at yard b (demand 1.0×, units of 50 cars)", fontsize=8.5, weight="bold")
for j, h in enumerate(["y: yard b\nbuilds b→c", "p: a→c", "q: b→c"]):
    ax.text(3.75 + 0.95 * j, 4.2, h, ha="center", fontsize=8, color=[INK, BLUE, OR][j], va="center")
for i, r in enumerate(rows):
    yy = 3.5 - 0.62 * i
    ax.text(0.05, yy, r[0], fontsize=8, va="center", color=(INK if r[0][0] == "G" else Q))
    for j, v in enumerate(r[1:]):
        ax.text(3.75 + 0.95 * j, yy, v, ha="center", va="center", fontsize=8.5)
ax.plot([0.05, 6.4], [3.85, 3.85], color=GR, lw=0.8)
ax.text(7.0, 4.75, "Entries of K (times ρ)", fontsize=8.5, weight="bold")
# Entries of K (times rho) over every linking row of each column (the table above lists only the rows shared at
# yard b, so the diagonals are larger than those five rows give: 198, 13, 19). The D row, constant on X, is left out.
cy = next(c for c in P1.cols if c.name == "b:bc"); cp = next(c for c in P1.cols if c.name == "ac:ab+bc")
cq = next(c for c in P1.cols if c.name == "bc:bc")
dot = lambda u, w: sum(v * dict(w.e).get(r, 0) for r, v in dict(u.e).items())
KK = [[dot(u, w) for w in (cy, cp, cq)] for u in (cy, cp, cq)]
assert KK == [[200, -29, -43], [-29, 18, 12], [-43, 12, 19]], KK
M = [[("%g" % v).replace("-", "−") for v in row] for row in KK]
for j in range(3):
    ax.text(7.75 + 0.75 * j, 4.2, "ypq"[j], ha="center", fontsize=8.5, color=[INK, BLUE, OR][j])
    ax.text(7.25, 3.5 - 0.62 * j, "ypq"[j], ha="center", va="center", fontsize=8.5, color=[INK, BLUE, OR][j])
    for k in range(3):
        v = M[j][k]; c = (BLUE if v.startswith("−") else (OR if j != k else Q))
        ax.text(7.75 + 0.75 * k, 3.5 - 0.62 * j, v, ha="center", va="center", fontsize=9, color=c, weight=("bold" if j != k else "normal"))
ax.plot([7.45, 7.45], [2.15, 3.85], color=INK, lw=1); ax.plot([9.6, 9.6], [2.15, 3.85], color=INK, lw=1)
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig07_yard_b_v7.png")
print("checked: V = 556,000 / 646,000 / 628,000 / 599,500, Delta2 V = -118,500; loads on b->c", LOAD)
