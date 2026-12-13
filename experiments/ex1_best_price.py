"""Example 1: the least closing penalty rho_v at each price, and the best price for the square.

One command:  python3 experiments/ex1_best_price.py
Paper, Version 6.5, Section 2.5 ("The ladder, and a caution"): rho_v is 12 at the LP price mu = 2 and 8 at mu = 4.

A choice is a path with an integer slack s >= 0 on the time row, r = t + s - 14. By Proposition 2,
rho_v(mu) = max(0, max over choices with r != 0 of 2(v - c - mu r)/r^2), a maximum of lines in mu, so it is convex
and piecewise linear, and its least value over mu >= 0 lies at mu = 0 or where two lines, or a line and 0, meet.
Everything is exact (fractions).
"""
from fractions import Fraction as F
from itertools import combinations

PATHS = [("1-2-4-6", 3, 18), ("a = 1-2-5-6", 5, 15), ("c = 1-3-2-4-6", 13, 13), ("1-2-4-5-6", 14, 14),
         ("b = 1-3-2-5-6", 15, 10), ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8),
         ("1-3-4-5-6", 27, 13)]
LIMIT, V, RMAX = 14, 13, 60

# each choice with r != 0 gives the line  rho = alpha + beta * mu
LINES = sorted({(F(2 * (V - c), r * r), F(-2, r)) for _, c, t in PATHS for r in range(t - LIMIT, RMAX) if r != 0})


def rho_v(mu):
    return max([F(0)] + [a + b * mu for a, b in LINES])


cands = {F(0)}
for (a1, b1), (a2, b2) in combinations(LINES, 2):
    if b1 != b2:
        mu = (a2 - a1) / (b1 - b2)
        if mu >= 0:
            cands.add(mu)
for a, b in LINES:
    if b != 0 and -a / b >= 0:
        cands.add(-a / b)
best = min(cands, key=lambda m: (rho_v(m), m))

print("rho_v at mu = 0:", rho_v(F(0)))
print("rho_v at the LP price mu = 2:", rho_v(F(2)))
print("least rho_v over mu >= 0:", rho_v(best), "at mu =", best)
assert (rho_v(F(0)), rho_v(F(2)), rho_v(best), best) == (16, 12, 8, 4)
binding = [(nm, t - LIMIT + s) for nm, c, t in PATHS for s in range(0, RMAX)
           if t - LIMIT + s != 0 and F(2 * (V - c - best * (t - LIMIT + s)), (t - LIMIT + s) ** 2) == rho_v(best)]
print("binding choices at the best price (path, r):", binding)
