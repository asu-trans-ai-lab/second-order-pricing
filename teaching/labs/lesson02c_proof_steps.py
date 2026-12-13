"""Lesson 2c. The proof, step by step (paper Section 2.5; Propositions 1-2, Steps 1-3, Table 2, (2.9)-(2.12)).

Each step of the proof is one inequality. This lab prints its left side and its right side on Example 1 at the LP price
mu = 2, then runs two independent checks of every step: Example 1 by enumeration, and 400 random integer programs
by brute force. Usage: python teaching/labs/lesson02c_proof_steps.py
"""
from _lab import check, section, done, example1, row_value, q_example1, NAMES
import proof_checks

MU = 2
A, paths = example1()
L = min(c + MU * (t - 14) for _, _, c, t in paths)
v = min(c for _, _, c, t in paths if t <= 14)

section("Before the proof: the bound, the optimum and the threshold at the price 2")
check("L(2), the Lagrangian bound (2.4)", L, 7)
check("v, the optimum (path c)", v, 13)
check("rho* = 2(v - L(2)), right side of Step 3", 2 * (v - L), 12)

section("Step 1, left side ||r||^2 against right side 1: every path's miss at its best whole slack (Table 2)")
want_r = {"1-2-4-6": 4, "1-2-5-6": 1, "1-3-4-6": 3, "1-3-2-4-6": 0, "1-2-4-5-6": 0, "1-3-2-5-6": 0,
          "1-3-2-4-5-6": 0, "1-3-5-6": 0, "1-3-4-5-6": 0}
for name, p, c, t in paths:
    _, r = row_value(t, MU, 12)
    check(f"Table 2, {NAMES.get(name, name)}: miss r in whole minutes", r, want_r[name])
    if r != 0:
        check(f"Step 1, {NAMES.get(name, name)}: ||r||^2 >= 1", r * r >= 1, True)

section("Step 2 at rho = 4, path a: left side c + mu r + (rho/2) r^2 against right side L + rho/2")
left = 5 + MU * 1 + 4 / 2 * 1
check("left side for path a, 5 + 2 x 1 + 2 x 1", left, 9)
check("right side L + rho/2 = 7 + 2", L + 4 / 2, 9)
check("q_4 = 9, (2.9): the bound sits on path a, where Step 2 holds with equality", q_example1(MU, 4)[0], 9)
val, r = row_value(17, MU, 4)
check("Exercise 12: left side for path 1-3-4-6, 16 + 2 x 3 + 2 x 3^2", 16 + val, 40)
check("Exercise 12: path 1-3-4-6 meets Step 2, 40 >= 9", 16 + val >= L + 4 / 2, True)

section("Exercise 13: the bowl of Figure 4, panels 5-6, at rho = 4 (x1 = share of a, x2 = share of c)")


def bowl(x1, x2, rho):
    g, d = max(x1 - x2, 0.0), x1 + x2 - 1.0
    return 5 * x1 + 13 * x2 + 7 * (1 - x1 - x2) + 2 * g + rho / 2 * g * g + rho / 2 * d * d


for name, x, want in (("none", (0, 0), 9), ("a", (1, 0), 9), ("c", (0, 1), 13), ("a and c", (1, 1), 13)):
    check(f"bowl at rho = 4, corner {name}", bowl(*x, 4), want)
check("bound read at the 0-1 points: the better of a and c", min(bowl(1, 0, 4), bowl(0, 1, 4)), 9)

section("Steps 2 and 3 at rho = 12: every path that misses is worth at least v = 13 (Table 2, last column)")
want_w = {"1-2-4-6": 107, "1-2-5-6": 13, "1-3-4-6": 76}
for name, p, c, t in paths:
    val, r = row_value(t, MU, 12)
    if r != 0:
        check(f"Table 2, {NAMES.get(name, name)}: value at rho = 12", c + val, want_w[name])
        check(f"Step 3, {NAMES.get(name, name)}: value >= v", c + val >= v - 1e-9, True)
check("Step 3 moved across: L + rho/2 >= v holds from rho = 2(v - L)", min(r for r in range(0, 40) if L + r / 2 >= v), 12)

section("Proposition 2 on Example 1: equality, the minimizer that misses nothing, the node rule")
check("q_12 = 13 = v, (2.9)", q_example1(MU, 12)[0], 13)
check("q at rho = 11.99 is 7 + 11.99/2, below 13: the threshold is tight", q_example1(MU, 11.99)[0], 7 + 11.99 / 2)
q, name, r = q_example1(MU, 2 * (14 - 7))
check("node rule t = 14 (path 1-2-4-5-6), rho = 14: the joint minimum returns path c", NAMES.get(name, name), "c")
check("node rule: value 13", q, 13)
check("node rule: the minimizer misses nothing, r = 0 (a certificate)", r, 0)

section("Two independent checks of Propositions 1-2 and Steps 1-3 (proof_checks.py)")
c1 = proof_checks.check1()
check("Check 1, Example 1 by enumeration: inequalities checked", c1["checks"], 1719554)
check("Check 1: violations", c1["violations"], 0)
c2 = proof_checks.check2()
check("Check 2, random integer programs: instances", c2["instances"], 400)
check("Check 2: inequalities checked", c2["checks"], 22431734)
check("Check 2: violations", c2["violations"], 0)

done("Lesson 2c")
