"""Lesson 2b. Choosing rho (paper Section 2.5 "At a node", Section 3.6 Lemma 1, Section 4.4 Lemma 2, Table 11).

Question: how is rho picked when v is unknown, and what does a better incumbent buy?
Version 6.4 states the node rule rho = 2(t - L) and Lemma 1. Doubling and the Newton step rho = 2(t - pc)/|r|^2
(Lemma 1 with the incumbent t in place of v) appear here only as Exercises 4a and 4b.
Run: python teaching/labs/lesson02b_choosing_rho.py
"""
import numpy as np
from _lab import check, section, done, example1, q_example1, row_value, NAMES, LIMIT

A, paths = example1()
z, v, mu = 7, 13, 2

section("The node rule rho = 2(t - L(mu)) with the incumbent t = 14 (path 1-2-4-5-6)")
t = min(c for name, _, c, tt in paths if name == "1-2-4-5-6")
check("incumbent t", t, 14)
rho = 2 * (t - z)
check("rho = 2(t - L)", rho, 14)
q, name, r = q_example1(mu, rho, paths)
check("joint minimum at rho = 14", q, 13)
check("its minimizer", NAMES[name], "c")
check("its miss r: zero, so it is optimal at the node (Proposition 2(c))", r, 0)
check("one node, no branching: new incumbent", q, 13)

section("Exercise 4a. The Newton step rho = 2(t - pc)/|r|^2, started at rho = 1")
q1, n1, r1 = q_example1(mu, 1, paths)
pc = [c for nm, _, c, tt in paths if nm == n1][0] + mu * r1
check("minimizer at rho = 1", NAMES[n1], "a")
check("its priced cost pc", pc, 7)
check("its |r|^2", r1 * r1, 1)
rho2 = 2 * (t - pc) / (r1 * r1)
check("Newton step", rho2, 14)
q2, n2, r2 = q_example1(mu, rho2, paths)
check("minimizer after one step", NAMES[n2], "c")
check("its miss: certificate after one step", r2, 0)
check("path a is now worth 7 + 7", pc + rho2 / 2 * r1 * r1, 14)

section("Exercise 4b. Doubling from rho = 1, no incumbent")
for rho, want in ((1, 7.5), (2, 8), (4, 9), (8, 11), (16, 13)):
    check(f"q at rho = {rho}", q_example1(mu, rho, paths)[0], want)
first = next(r for r in (1, 2, 4, 8, 16, 32) if q_example1(mu, r, paths)[0] >= v - 1e-9)
check("first doubled rho at which the bound reaches 13", first, 16)

section("Lemma 1: the smallest closing penalty rho_v = max 2(v - pc)/|r|^2 over choices that miss with pc < v")
cands = []
for nm, _, c, tt in paths:
    for s in range(0, 20):
        r = tt + s - LIMIT
        pcs = c + mu * r
        if r != 0 and pcs < v:
            cands.append((2 * (v - pcs) / (r * r), nm, r, pcs))
rho_v, nm_v, r_v, pc_v = max(cands)
check("rho_v", rho_v, 12)
check("the choice that sets it", NAMES.get(nm_v, nm_v), "a")
check("its miss", r_v, 1)
check("rho_v / rho* (Table 11, Example 1)", 100 * rho_v / (2 * (v - z)), 100)
lo, hi = 0.0, 2 * (v - z)
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (lo, mid) if q_example1(mu, mid, paths)[0] >= v - 1e-9 else (mid, hi)
check("rho_v found by bisection on the bound", hi, 12, tol=1e-6)

section("Lemma 2: the floor GC(q_rho) >= rho / rho*, at 41 penalties from 0 to rho*")
rs = 2 * (v - z)
gcs = [(f, (q_example1(mu, f * rs, paths)[0] - z) / (v - z)) for f in np.linspace(0, 1, 41)]
check("floor holds at every penalty", all(gc >= f - 1e-9 for f, gc in gcs), True)
check("Example 1 sits on the floor: largest GC - rho/rho*", max(gc - f for f, gc in gcs), 0, tol=1e-9)

section("Table 11, Example 1: gap left / gap closed at 10% and 50% of rho*")
for f, left, closed in ((0.1, 41.5, 10.0), (0.5, 23.1, 50.0)):
    B = q_example1(mu, f * rs, paths)[0]
    check(f"at {int(100*f)}% of rho*: gap left, percent", 100 * (v - B) / v, left, tol=0.05)
    check(f"at {int(100*f)}% of rho*: gap closed, percent", 100 * (B - z) / (v - z), closed, tol=0.05)

section("Why a better incumbent, not a smaller rho, shrinks the work")
for tt, want in ((14, 14), (13, 12)):
    check(f"rho = 2(t - L) with t = {tt}", 2 * (tt - z), want)
pool = lambda tt: sorted(NAMES.get(nm, nm) for nm, _, c, ti in paths if c + mu * (ti - LIMIT) - z <= tt - z + 1e-9)
print(f"  (not a paper number) columns within t - L of the least priced cost: t = 14 -> {len(pool(14))}, "
      f"t = 13 -> {len(pool(13))}; Lesson 8b lists them")

done("Lesson 2b")
