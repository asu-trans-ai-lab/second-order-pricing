"""Lesson 4. Many subunits (paper Sections 3.1-3.4 and 3.7; Example 3; Tables 5-7, Figures 7 and 9, (3.1)-(3.2)).

Question: why is the joint minimum a quadratic assignment, and when is it easy?
Example 3 is the generalized assignment instance c0207: two machines, seven tasks (data/instances/ex3a_gap2x7).
Run: python teaching/labs/lesson04_many_subunits.py
"""
from _lab import check, section, done  # first: puts the repository on the path
import itertools
import numpy as np
from scipy.optimize import linprog
from sop.core import dw_lp, exact, joint_min, al_value
from sop.apps import gap

P = gap.build()
m, n, c, w, cap = gap.read()
z, lam, mu = dw_lp(P)
v = exact(P)[0]

section("Section 3.2: the bound splits, the gap stays")
check("columns of machine 0", len(P.by_k["m0"]), 70)
check("columns of machine 1", len(P.by_k["m1"]), 73)
A_eq = np.zeros((n, m * n)); A_ub = np.zeros((m, m * n))
for i in range(m):
    for j in range(n):
        A_eq[j, i * n + j] = 1
        A_ub[i, i * n + j] = w[i][j]
ap = linprog(np.array(c, float).ravel(), A_ub=A_ub, b_ub=cap, A_eq=A_eq, b_eq=np.ones(n), bounds=(0, 1), method="highs")
check("assignment LP", ap.fun, 87.9, tol=0.05)
check("column bound z", z, 89.5)
check("optimum v", v, 91)
check("gap as a share of v, percent", 100 * (v - z) / v, 1.6, tol=0.05)

section("Exercise 7. The pair identity (3.1) on the four corners")
rho = 4.0
for xp, xq, want in ((0, 0, rho / 2), (1, 0, 0), (0, 1, 0), (1, 1, rho / 2)):
    lhs = rho / 2 * (xp + xq - 1) ** 2
    rhs = rho * xp * xq - rho / 2 * (xp + xq) + rho / 2
    check(f"(x_p, x_p') = ({xp}, {xq}): left side", lhs, want)
    check(f"(x_p, x_p') = ({xp}, {xq}): right side", rhs, want)

section("Proposition 3 on Example 3: K_pp' = rho |p and p'|, the tasks the two columns share")
tasks = lambda j: {int(r[0][1:]) for r in P.cols[j].e}
ok = True
for j0 in P.by_k["m0"][:20]:
    for j1 in P.by_k["m1"][:20]:
        both = al_value(P, (j0, j1), mu, rho)
        apart = al_value(P, (j0,), mu, rho) + al_value(P, (j1,), mu, rho) - al_value(P, (), mu, rho)
        ok &= abs((both - apart) - rho * len(tasks(j0) & tasks(j1))) < 1e-9
check("pair term = rho x shared tasks on 400 pairs", ok, True)

section("Section 3.7: the augmented bound at the LP prices")
rs = 2 * (v - z)
check("rho* = 2(91 - 89.5)", rs, 3)
for r in (0.5, 1, 2, 3):
    check(f"q at rho = {r}: 89.5 + rho/2 up to rho*", joint_min(P, mu, r)[0], min(89.5 + r / 2, 91))
q4, sel4, _ = joint_min(P, mu, 4.0)
check("q at rho = 4", q4, 91)
check("its minimizer misses nothing: a certificate at the root", bool(np.all(np.abs(P.residual(sel4, mu, 4.0)) < 1e-9)), True)
check("Figure 9: the least path takes {1, 2, 6} and {0, 3, 4, 5}",
      tuple(sorted(tuple(sorted(tasks(j))) for j in sel4)), ((0, 3, 4, 5), (1, 2, 6)))

section("Section 3.4 and Figure 7: fix one machine, price the other; and where one machine alone stops")
best = 1e18
for j0 in P.by_k["m0"]:
    m_t = np.array([1 if t in tasks(j0) else 0 for t in range(n)])
    corrected = mu + rho * (m_t - 0.5)        # mu_t + rho (m_t - 1/2): one knapsack for machine 1
    best = min(best, min(al_value(P, (j0, j1), mu, rho) for j1 in P.by_k["m1"]))
check("enumerate machine 0, one knapsack each for machine 1", best, 91)
idx = {P.cols[j].name: j for j in range(len(P.cols))}
pair = (idx.get("m0:1.2.5"), idx.get("m1:0.3.6"))
check("the orange pair: machine 0 on {1, 2, 5}, machine 1 on {0, 3, 6}, both within capacity", None not in pair, True)
val = al_value(P, pair, mu, rho)
check("its value at the LP prices, rho = 4 (task 4 left empty)", val, 91.5)
check("Figure 7: machine 0 alone moves to its optimal column {1, 2, 6}", al_value(P, (idx["m0:1.2.6"], pair[1]), mu, rho), 97)
check("Figure 7: machine 1 alone moves to its optimal column {0, 3, 4, 5}", al_value(P, (pair[0], idx["m1:0.3.4.5"]), mu, rho), 93.5)
best_alone = min(min(al_value(P, (j, pair[1]), mu, rho) for j in P.by_k["m0"]),
                 min(al_value(P, (pair[0], j), mu, rho) for j in P.by_k["m1"]))
check("no move by one machine alone goes below the pair's 91.5", best_alone, 91.5)
ties = sum(1 for j in P.by_k["m0"] + P.by_k["m1"] if j not in pair and abs(
    al_value(P, (j, pair[1]) if P.cols[j].k == "m0" else (pair[0], j), mu, rho) - val) < 1e-9)
print(f"  (not a paper number) single moves that tie at 91.5: {ties}; none is lower, so one machine alone stops here")
check("only the two moving together reach the optimum", al_value(P, (idx["m0:1.2.6"], idx["m1:0.3.4.5"]), mu, rho), 91)

section("Table 11, Example 3: the floor holds with equality")
for f, left, closed in ((0.1, 1.5, 10.0), (0.5, 0.8, 50.0)):
    B = joint_min(P, mu, f * rs)[0]
    check(f"at {int(100*f)}% of rho*: gap left, percent", 100 * (v - B) / v, left, tol=0.05)
    check(f"at {int(100*f)}% of rho*: gap closed, percent", 100 * (B - z) / (v - z), closed, tol=0.05)

done("Lesson 4")
