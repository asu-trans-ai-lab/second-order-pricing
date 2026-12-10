"""Lesson 3. Two subunits meet (paper Section 2.7; Example 2; Tables 3-4, Figure 5).

Question: what does a pair cost say that two prices cannot?
Two vehicles go from node 1 to node 6 on the network of Example 1, each within 14 minutes; a passenger waits at node 4;
when both vehicles use arc (2, 4) the second adds 4 to the cost. The code of the example is experiments/transition.py.
Run: python teaching/labs/lesson03_two_subunits.py
"""
from _lab import check, section, done  # first: puts the repository on the path
import transition as TV

section("The columns: a path, with the passenger on board or not when the path passes node 4")
check("columns per vehicle", TV.n, 15)
check("of which with the passenger", sum(1 for c in TV.C if c["S"]), 6)

section("Prices: column generation stops at z = 18")
res, yE, yU = TV.lp()
z = res.fun
muE = -yE[2:2 + len(TV.names)]
muG = -yU[0:2]
check("z", z, 18)
check("price of each time row, vehicle 1", muG[0], 2)
check("price of each time row, vehicle 2", muG[1], 2)
check("price for picking up the passenger (absolute value)", abs(muE[0]), 4)
L0 = TV.joint_min(muE, muG, 0.0)[0]
check("Lagrangian bound at these prices = z (the bound splits by vehicle)", L0, 18)

section("The optimum")
v, j1, j2 = TV.optimum()
check("v", v, 28)
plan = sorted([TV.lab(j1), TV.lab(j2)])
check("the optimal plan", tuple(plan), ("1-3-2-4-6[P]", "1-3-2-5-6[]"))
both_c = TV.C[[j for j in range(TV.n) if TV.lab(j) == "1-3-2-4-6[P]"][0]]["c"] + \
    TV.C[[j for j in range(TV.n) if TV.lab(j) == "1-3-2-4-6[]"][0]]["c"] + TV.f(2)
check("both vehicles on c: 26 + 4", both_c, 30)
check("gap v - z", v - z, 10)
check("gap as a share of v, percent", 100 * (v - z) / v, 35.7, tol=0.05)
rs = 2 * (v - z)
check("rho* = 2(v - z)", rs, 20)

section("The square: the augmented bound at the same prices")
for rho, want in ((0, 18), (4, 22), (8, 24), (10, 25), (16, 28)):
    check(f"q at rho = {rho}", TV.joint_min(muE, muG, rho)[0], want)
q10 = TV.joint_min(muE, muG, 10)
check("minimizer for 0 < rho < 16 (rho = 10)", tuple(sorted([TV.lab(q10[1]), TV.lab(q10[2])])), ("1-2-5-6[]", "1-3-2-4-6[P]"))
check("its column costs 5 + 13", TV.C[q10[1]]["c"] + TV.C[q10[2]]["c"], 18)
check("gap closed at rho = 10, percent", 100 * (q10[0] - z) / (v - z), 70)
q17 = TV.joint_min(muE, muG, 17)
check("above 16 the minimizer misses nothing (rho = 17): a certificate", all(abs(r) < 1e-9 for r in q17[3]), True)
check("and it is worth v", q17[0], 28)
lo, hi = 0.0, rs
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (lo, mid) if TV.joint_min(muE, muG, mid)[0] >= v - 1e-9 else (mid, hi)
check("rho_v, by bisection", hi, 16, tol=1e-6)
check("rho_v / rho*, percent (Table 11)", 100 * hi / rs, 80, tol=1e-4)

section("Table 4: entries of K between a column p of V1 and a column p' of V2, K = rho e_p e_p' + h_p W h_p'")
col = {TV.lab(j): TV.C[j] for j in range(TV.n)}
pick = lambda c: 1 if "P" in c["S"] else 0
road = lambda c: 1 if TV.LINK in c["arcs"] else 0
W = 4   # f(h) = 4 max(0, h - 1) = 2h^2 - 2h on h in {0, 1, 2}: (1/2) h W h with W = 4
rho = 7.0
for p, pp, want in (("1-3-2-4-6[P]", "1-3-2-4-6[P]", rho + 4), ("1-3-2-4-6[P]", "1-3-2-4-6[]", 4),
                    ("1-3-2-4-6[P]", "1-3-4-6[P]", rho), ("1-3-2-4-6[P]", "1-3-2-5-6[]", 0)):
    K = rho * pick(col[p]) * pick(col[pp]) + road(col[p]) * W * road(col[pp])
    check(f"K({p}, {pp}) at rho = 7", K, want)
ok = all(abs(TV.f(h1 + h2) - (2 * h1 * h1 - 2 * h1 + 2 * h2 * h2 - 2 * h2 + 4 * h1 * h2)) < 1e-12
         for h1 in (0, 1) for h2 in (0, 1))
check("the road: f(h1 + h2) = own terms + 4 h1 h2 on 0-1 uses", ok, True)

section("Exercise 6. Threshold, gap closed and the floor of Lemma 2")
for rho, closed, floor in ((4, 40, 20), (8, 60, 40), (10, 70, 50)):
    q = TV.joint_min(muE, muG, rho)[0]
    check(f"gap closed at rho = {rho}, percent", 100 * (q - z) / (v - z), closed)
    check(f"floor rho/rho* at rho = {rho}, percent", 100 * rho / rs, floor)

section("Table 11, Example 2: the cheapest one-unit miss, and the curve at 10% and 50% of rho*")
check("priced cost pc of the cheapest one-unit miss (a late by one minute, c with P)", 5 + 13 + 2 * 1, 20)
for f, left, closed in ((0.1, 28.6, 20.0), (0.5, 10.7, 70.0)):
    B = TV.joint_min(muE, muG, f * rs)[0]
    check(f"at {int(100*f)}% of rho*: gap left, percent", 100 * (v - B) / v, left, tol=0.05)
    check(f"at {int(100*f)}% of rho*: gap closed, percent", 100 * (B - z) / (v - z), closed, tol=0.05)

done("Lesson 3")
