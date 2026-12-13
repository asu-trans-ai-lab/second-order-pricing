"""Lesson 2. Square the miss (paper Sections 2.4-2.6; Table 2, Figures 3-4, equations (2.6)-(2.13); the three gap
measures (4.1)-(4.4) in a box).

Question: why does the square close the gap at rho* = 2(v - z) = 12, and only on whole numbers?
Run: python teaching/labs/lesson02_square_the_miss.py
"""
import numpy as np
from _lab import check, section, done, example1, q_example1, row_value, NAMES, LIMIT

A, paths = example1()
z, v = 7, 13
L = lambda mu: min(c + mu * (t - LIMIT) for _, _, c, t in paths)

section("The augmented bound (2.6) at the LP price mu = 2, by enumeration of paths and integer slacks")
for rho, want in ((0, 7), (4, 9), (10, 12), (12, 13)):
    check(f"q_{rho}(2)", q_example1(2, rho, paths)[0], want)
ok = all(abs(q_example1(2, r, paths)[0] - min(7 + r / 2, 13)) < 1e-9 for r in np.linspace(0, 30, 301))
check("(2.9): q_rho(2) = min{7 + rho/2, 13} for 0 <= rho <= 30", ok, True)
check("rho* = 2(v - z)", 2 * (v - z), 12)
check("minimizer just below rho* (rho = 11.9)", NAMES[q_example1(2, 11.9, paths)[1]], "a")
check("minimizer just above rho* (rho = 12.1)", NAMES[q_example1(2, 12.1, paths)[1]], "c")
check("its miss r above rho*: a certificate", q_example1(2, 12.1, paths)[2], 0)

section("(2.7): on a 0-1 variable the square needs no new variable, (x - a)^2 = (1 - 2a) x + a^2")
ok = all(abs((x - a) ** 2 - ((1 - 2 * a) * x + a * a)) < 1e-12 for x in (0, 1) for a in (-2.5, -1, 0, 0.3, 1, 4))
check("identity at x = 0 and x = 1, six values of a", ok, True)

section("Proposition 1: L(mu) <= q_rho(mu) <= v, and q does not decrease in rho")
ok_a = ok_b = ok_c = True
for mu in (0, 1, 2, 3):
    prev = -1e18
    for rho in np.linspace(0, 40, 81):
        q = q_example1(mu, rho, paths)[0]
        ok_a &= q <= v + 1e-9
        ok_b &= q >= prev - 1e-9
        ok_c &= q >= L(mu) - 1e-9
        prev = q
check("(a) q <= v at mu = 0..3, rho = 0..40", ok_a, True)
check("(b) q nondecreasing in rho", ok_b, True)
check("(c) q >= L(mu)", ok_c, True)

section("Table 2: Steps 1 to 3 at mu = 2 and rho = rho* = 12")
TABLE2 = {"1-2-4-6": (4, 16, 11, 107), "1-2-5-6": (1, 1, 7, 13), "1-3-4-6": (3, 9, 22, 76), "1-3-2-4-6": (0, 0, 13, 13),
          "1-2-4-5-6": (0, 0, 14, 14), "1-3-2-5-6": (0, 0, 15, 15), "1-3-2-4-5-6": (0, 0, 24, 24),
          "1-3-5-6": (0, 0, 24, 24), "1-3-4-5-6": (0, 0, 27, 27)}
for name, _, c, t in paths:
    _, r = row_value(t, 2, 12)
    pc = c + 2 * r
    rr, r2, pcw, worth = TABLE2[name]
    lab = NAMES.get(name, name)
    check(f"{lab}: miss r", r, rr)
    check(f"{lab}: priced cost pc", pc, pcw)
    check(f"{lab}: worth pc + 6 r^2", pc + 6 * r * r, worth)
misses = [(c + 2 * row_value(t, 2, 12)[1], row_value(t, 2, 12)[1]) for _, _, c, t in paths]
check("Step 1: every miss is a whole number of minutes", all(float(r).is_integer() for _, r in misses), True)
check("Step 2: every priced cost is at least L(2) = 7", min(pc for pc, _ in misses), 7)
check("Step 3: every path that misses is worth at least v", min(pc + 6 * r * r for pc, r in misses if r != 0), 13)

section("(2.13): integer points cannot mix. The LP mixture 0.8 a + 0.2 b, time 15 and 10")
w, times = (0.8, 0.2), (15, 10)
mean = sum(p * t for p, t in zip(w, times))
var = sum(p * (t - mean) ** 2 for p, t in zip(w, times))
check("variance of the mixture's time", var, 4)
check("read as an equality: penalize first, mix after, per unit of rho", 0.5 * sum(p * (t - LIMIT) ** 2 for p, t in zip(w, times)), 2)
check("read as the inequality it is, per unit of rho", 0.5 * sum(p * max(0, t - LIMIT) ** 2 for p, t in zip(w, times)), 0.4)
check("the mixture itself: miss 0, value 7 at every rho", mean - LIMIT, 0)

section("The ladder and a caution (end of Section 2.5)")
check("q at mu = 0, rho = 1 (below z = 7)", q_example1(0, 1, paths)[0], 5.5)
check("threshold at mu = 0, 2(v - L(0))", 2 * (v - L(0)), 20)
check("threshold at the LP price mu = 2", 2 * (v - L(2)), 12)

section("Box: the three gap measures (4.1)-(4.4), and Exercise 5 (rho = 6 on Example 1)")
B = q_example1(2, 6, paths)[0]
G0, G, GC = 100 * (v - z) / v, 100 * (v - B) / v, 100 * (B - z) / (v - z)
check("bound at rho = 6", B, 10)
check("original gap G0 (4.1), percent", G0, 46.2, tol=0.05)
check("gap left G (4.2), percent", G, 23.1, tol=0.05)
check("gap closed GC (4.3), percent", GC, 50)
check("identity (4.4): G0 (1 - GC) = G", G0 * (1 - GC / 100), G, tol=1e-9)

section("Exercise 4. The augmented bound at mu = 2 is min{7 + rho/2, 13}")
check("path a pays 5 + 2 x 1 + rho/2 at rho = 4", 5 + 2 * 1 + 4 / 2, 9)
check("path c pays 13 once rho >= 4", 13 + row_value(13, 2, 4)[0], 13)
check("below rho = 4 path c's spare minute earns 2 - rho/2 back (rho = 2)", 13 + row_value(13, 2, 2)[0], 12)

done("Lesson 2")
