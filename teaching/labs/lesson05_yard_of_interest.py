"""Lesson 5. A yard of interest (paper Sections 3.5, 3.6 and 3.8; Examples 4 and 5; Figure 8, Tables 8 and 10, (3.3)).

Questions: when do two car flows complement, and when do they compete? What is a track or a unit of line capacity
worth? Example 4 is Appendix B of Barnhart, Jin and Vance (2000); Example 5 is the four-yard line a-b-c-d of the
RAS 2026 data (sop/apps/bjv2000.py and sop/apps/blocking4.py).
Run: python teaching/labs/lesson05_yard_of_interest.py
"""
from _lab import check, section, done  # first: puts the repository on the path
import math
import numpy as np
from sop.core import dw_lp, exact, joint_min
from sop.apps import bjv2000, blocking4

INF = float("inf")

section("Example 4: BJV Appendix B; a forcing row per car flow against the aggregated row (2')")
P4 = bjv2000.build()
P4w = bjv2000.build(forcing="aggregate")
check("columns", len(P4.cols), 25)
z4, _, _ = dw_lp(P4)
z4w, _, mu4 = dw_lp(P4w)
v4 = exact(P4)[0]
check("first-order bound, one forcing row per car flow", z4, 17)
check("optimum v", v4, 17)
check("first-order bound, aggregated row (2')", z4w, 10)
check("gap on the weak form, percent of v", 100 * (v4 - z4w) / v4, 41.2, tol=0.05)
rs4 = 2 * (v4 - z4w)
check("rho* on the weak form", rs4, 14)
q12, sel12, _ = joint_min(P4w, mu4, 12.0001)
check("q just above rho = 12", q12, 17, tol=1e-6)
check("its minimizer misses nothing: a certificate from rho = 12", bool(np.all(np.abs(P4w.residual(sel12, mu4, 12.0001)) < 1e-9)), True)
check("q just below rho = 12 is below v", joint_min(P4w, mu4, 11.99)[0] < v4 - 1e-6, True)
check("rho_v / rho*, percent", 100 * 12 / rs4, 86, tol=0.5)

section("Example 5 at normal demand: rows, choices, z, v and the threshold")
P5 = blocking4.build(mult=1.0)
R = [r[1] for r in P5.R]
check("D rows: six car flows and three yards", len(P5.subunits), 9)
check("linking rows", len(R), 23)
check("joint choices", math.prod(len(P5.by_k[k]) for k in P5.subunits), 23040)
z5, _, mu5 = dw_lp(P5)
v5 = exact(P5)[0]
check("z", z5, 513508.2, tol=0.05)
check("v", v5, 556000)
check("gap", v5 - z5, 42492, tol=0.5)
check("gap, percent of v", 100 * (v5 - z5) / v5, 7.6, tol=0.05)
rs5 = 2 * (v5 - z5)
check("rho*", rs5, 84984, tol=1)
pc = 529843.4
check("Lemma 1 with the cheapest one-unit miss (pc = 529,843.4, |r|^2 = 1): rho_v = 2(v - pc)", 2 * (v5 - pc), 52313, tol=1)
check("q at 0.999 rho_v is below v", joint_min(P5, mu5, 0.999 * 52313.2)[0] < v5 - 1, True)
check("q at 1.001 rho_v reaches v", joint_min(P5, mu5, 1.001 * 52313.2)[0], v5, tol=1e-6, rel=True)
check("rho_v / rho*, percent", 100 * 52313.2 / rs5, 62, tol=0.5)

section("Figure 8: yard b, entries of K with the columns fixed (units of rho, 50 cars)")
idx = {P5.cols[j].name: j for j in range(len(P5.cols))}
a = lambda n: np.array([P5.load[idx[n]].get(i, 0.0) for i in range(len(R))])
y, p, pp = a("b:bc"), a("ac:ab+bc"), a("bc:bc")
check("K(yard b builds b->c, car flow a->c via b->c)", y @ p, -29)
check("K(yard b builds b->c, car flow b->c)", y @ pp, -43)
check("K(car flow a->c, car flow b->c)", p @ pp, 12)

section("Exercise 8 and Table 8: second differences of the plan value at yard b")
def V(P, served):
    allowed = {k: list(P.by_k[k]) for k in P.subunits}
    for k, s in served.items():
        allowed[k] = [c for c in P.by_k[k] if ("unserved" in P.cols[c].name) != bool(s)]
    val, sel, _ = exact(P, allowed=allowed)
    return (INF if val is None or val != val else val), sel
plans = {}
for sa in (0, 1):
    for sb in (0, 1):
        plans[(sa, sb)] = V(P5, {"kac": sa, "kbc": sb})
for key, want in (((0, 0), 599500), ((1, 0), 646000), ((0, 1), 628000), ((1, 1), 556000)):
    check(f"plan cost, a->c served {key[0]}, b->c served {key[1]}", plans[key][0], want)
row = R.index("min:bc")
for key, want in (((1, 0), 800), ((0, 1), 850), ((1, 1), 950)):
    sel = plans[key][1]
    built = any(P5.cols[j].name in ("b:bc", "b:bc+bd") for j in sel)
    vol = 50 * (14 * built - P5.usage(sel)[row])
    check(f"cars on b->c, plan {key} (minimum 700)", vol, want)
d2 = plans[(1, 1)][0] - plans[(1, 0)][0] - plans[(0, 1)][0] + plans[(0, 0)][0]
check("Delta2 V(a->c, b->c) at normal demand", d2, -118500)
def D2(mult, i, j):
    P = blocking4.build(mult)
    a_, b_, c_, d_ = (V(P, {i: si, j: sj})[0] for si, sj in ((1, 1), (1, 0), (0, 1), (0, 0)))
    if a_ == INF:
        return INF
    val = a_ - b_ - c_ + d_
    return val if math.isinf(val) else round(val)
for (i, j), (w1, w2) in ((("kac", "kbc"), (-118500, INF)), (("kbd", "kcd"), (-INF, 264000)),
                         (("kab", "kcd"), (0, 34500))):
    check(f"Table 8, {i[1]}->{i[2]} and {j[1]}->{j[2]}, normal demand", D2(1.0, i, j), w1)
    check(f"Table 8, {i[1]}->{i[2]} and {j[1]}->{j[2]}, double demand", D2(2.0, i, j), w2)

section("Section 3.6 and Table 11: the certificate in blocking comes far below rho*")
P5d = blocking4.build(mult=2.0)
z5d, _, mu5d = dw_lp(P5d)
v5d = exact(P5d)[0]
check("double demand: v", v5d, 1194000)
check("double demand: z", z5d, 986842, tol=0.5)
rs5d = 2 * (v5d - z5d)
check("double demand: rho*", rs5d, 414316, tol=1)
rv5d = 2 * (v5d - 1159546)
check("double demand: rho_v / rho*, percent (pc = 1,159,546)", 100 * rv5d / rs5d, 17, tol=0.5)
check("double demand: q at 1.001 rho_v reaches v", joint_min(P5d, mu5d, 1.001 * rv5d)[0], v5d, tol=1e-6, rel=True)
for name, P, mu, z, v, rs, rows in (
        ("4", P4w, mu4, z4w, v4, rs4, ((0.1, 32.9, 20.0), (0.5, 14.7, 64.3))),
        ("5, normal", P5, mu5, z5, v5, rs5, ((0.1, 4.6, 39.2), (0.5, 0.9, 88.4))),
        ("5, double", P5d, mu5d, z5d, v5d, rs5d, ((0.1, 2.6, 84.8), (0.5, 0.0, 100.0)))):
    for f, left, closed in rows:
        B = min(joint_min(P, mu, f * rs)[0], v)
        check(f"Example {name} at {int(100*f)}% of rho*: gap left, percent", 100 * (v - B) / v, left, tol=0.05)
        check(f"Example {name} at {int(100*f)}% of rho*: gap closed, percent", 100 * (B - z) / (v - z), closed, tol=0.05)

done("Lesson 5")
