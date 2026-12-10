"""Lesson 6. Whole vehicles (paper Section 3.9; Example 6; Figure 6(d)).

Question: why does a gap remain when the LP already fixes every schedule?
Example 6 is Example 1 of Hewitt and Lehuede (2026): the line a-b-c-d, a vehicle costs 1 per segment and carries 1
unit; shipments a->c, b->d and a->d of 0.75, 0.55 and 0.65 with windows of departure times (sop/apps/snsp_ex1.py).
Loads are counted in twentieths of a vehicle, so that every residual is an integer.
Run: python teaching/labs/lesson06_whole_vehicles.py
"""
from _lab import check, section, done  # first: puts the repository on the path
import math
from sop.apps import snsp_ex1 as S6

section("The time-expanded form")
check("departure-time choices of a->c", len(S6.S[1]), 3)
check("departure-time choices of b->d", len(S6.S[2]), 3)
check("departure-time choices of a->d", len(S6.S[3]), 20)
check("joint choices 3 x 3 x 20", math.prod(len(S6.S[k]) for k in S6.Q), 180)
check("timed arcs that carry a G row", len(S6.TA), 12)
v = S6.optimum()
z, mu = S6.lp()
check("v, vehicle-segments", v, 7)
check("relaxation 0.75 x 2 + 0.55 x 2 + 0.65 x 3", 0.75 * 2 + 0.55 * 2 + 0.65 * 3, 4.55)
check("first-order bound z (LP of the time-expanded form)", z, 4.55)
check("gap", v - z, 2.45)
check("gap, percent of v", 100 * (v - z) / v, 35.0, tol=0.05)

section("The square, in twentieths of a vehicle")
rs = 2 * (v - z)
check("rho* = 2(7 - 4.55)", rs, 4.9)
check("q at rho = 0.049, 1% of rho*", S6.joint_min(mu, 0.049)[0], 6.1075)
lo, hi = 0.0, rs
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (lo, mid) if S6.joint_min(mu, mid)[0] >= v - 1e-9 else (mid, hi)
check("rho_v, by bisection", hi, 0.100, tol=1e-6)
check("rho_v / rho* = 1/49, percent", 100 * hi / rs, 2.04, tol=0.005)
qv = S6.joint_min(mu, 0.101)
check("q just above rho_v", qv[0], 7)
check("its minimizer misses nothing (r = 0): a certificate", qv[2], 0)

section("Exercise 9")
check("threshold", 2 * (7 - 4.55), 4.9)
check("share rho_v / rho*, percent", 100 * 0.100 / 4.9, 2.04, tol=0.005)

section("Mike Hewitt's question: what if the loads are counted in a finer unit? (not a paper number)")
print("  Tenths cannot be used: 0.75 and 0.55 are not whole tenths. The common unit of 0.75, 0.55, 0.65 and 1 is 0.05.")
Q0, U0 = dict(S6.Q), S6.U
S6.Q, S6.U = {k: 2 * q for k, q in Q0.items()}, 2 * U0          # fortieths of a vehicle
z40, mu40 = S6.lp()
lo, hi = 0.0, 2 * (v - z40)
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (lo, mid) if S6.joint_min(mu40, mid)[0] >= v - 1e-9 else (mid, hi)
S6.Q, S6.U = Q0, U0
print(f"  in fortieths: z = {z40:.4f} and rho* = {2 * (v - z40):.4f}, both unchanged; rho_v = {hi:.4f} against 0.1000 in "
      f"twentieths. The threshold is the same in every unit; the smallest closing penalty is not, because every miss "
      f"is counted again in the new unit (Lemma 1 divides by |r|^2).")

done("Lesson 6")
