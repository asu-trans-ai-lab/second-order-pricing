"""Lesson 8a. Merged states give a bound (paper Sections 5.1-5.3; Example 5; Figure 9, Table 12, (5.1)-(5.2),
Proposition 4, Lemma M(a)).

Question: which rows can be merged without losing the bound?
The merged dynamic program is the one of experiments/agg_ex5.py; this lab runs it at rho = 1.01 rho* for the rules of
Table 12, the value cells of agg_ex5_value.py, and the grouping by yard of grouped_dp_ex5.py.
Run: python teaching/labs/lesson08a_merged_states.py
"""
from _lab import check, section, done, EXP  # first: puts the repository on the path
import os
import numpy as np


def load(script, stop):
    """Execute the set-up part of an experiment script (everything before `stop`) in its own namespace."""
    path = os.path.join(EXP, script)
    ns = {"__file__": path, "__name__": "lab"}
    exec(compile(open(path).read().split(stop)[0], path, "exec"), ns)
    return ns


A = load("agg_ex5.py", "print(f\"z =")       # P, z, mu, rs, V, F, VOL, bucket, keep, run
z, V, rs, run, F, VOL = A["z"], A["V"], A["rs"], A["run"], A["F"], A["VOL"]
rho = 1.01 * rs

section("Example 5 in sequence: nine subunits, 23 rows")
check("flow rows (uses -1, 0, 1)", len(F), 15)
check("volume rows (six minimum volumes, yard b, line b-c)", len(VOL), 8)
check("L, the Lagrangian bound at the LP prices", z, 513508.2, tol=0.05)
check("v", V, 556000)

section("Table 12: merging rules at rho = 1.01 rho*  (cells, bound, gap closed, back-tracked choice)")
rules = [("No merging (Section 5.1)", A["bucket"](1), 38078, 556000, 100.0, "certificate"),
         ("Flow rows exact, volume rows in bands of 32", lambda s: tuple(s[F]) + tuple(np.floor(s[VOL] / 32).astype(int)),
          34334, 556000, 100.0, "certificate"),
         ("All rows in bands of 4", A["bucket"](4), 18761, 554346.2, 96.1, "feasible 556,000"),
         ("All rows in bands of 8", A["bucket"](8), 9456, 513508.2, 0.0, "feasible 556,000"),
         ("Flow rows merged whole", A["keep"](VOL), 37886, 529843.4, 38.4, "infeasible")]
for name, key, cells, bound, closed, choice in rules:
    qh, built, feas, cost, cert = run(key, rho)
    check(f"{name}: cells", built, cells)
    check(f"{name}: bound", qh, bound, tol=0.05)
    check(f"{name}: gap closed, percent", 100 * (qh - z) / (V - z), closed, tol=0.05)
    got = "certificate" if cert else (f"feasible {cost:,.0f}" if feas else "infeasible")
    check(f"{name}: back-tracked choice", got, choice)
    check(f"{name}: Lemma M(a), L <= bound <= q", z - 1e-6 <= qh <= V + 1e-6, True)

section("Table 12: value cells, eps up to half the gap (experiments/agg_ex5_value.py)")
Vm = load("agg_ex5_value.py", 'if __name__ == "__main__":')
qe, built, U, feas = Vm["run"](rho, 0.5 * (V - z))
check("value cells: cells", built, 37886)
check("value cells: bound", qe, 556000, tol=0.05)
check("value cells: back-tracked choice feasible at 556,000", (feas, round(U)), (True, 556000))
check("cells saved against no merging (Section 6.3)", 38078 - built, 192)

section("Proposition 4(c): the same q, grouped by yard (experiments/grouped_dp_ex5.py)")
G = load("grouped_dp_ex5.py", "print(f\"rows")
q, inner, outer, sizes = G["grouped"](G["rs"] * 1.01)
check("grouped q", q, 556000, tol=0.05)
check("full q", G["full"](G["rs"] * 1.01), 556000, tol=0.05)
check("states inside the yards", inner, 354)
check("states over the shared rows", outer, 1815)

done("Lesson 8a")
