"""Lesson 8b. Refine and certify (paper Section 5.2, Lemma M(b)-(c), Algorithm 2; Section 6.3, Table 18;
Exercises 10-11 from the external review of Version 5).

Question: where must a merge be refined, and when does a node close?
Two small cases are coded here in full, the refine rule on an inequality row (Exercise 10) and the completion bound on
a forcing row (Exercise 11); then experiments/gap_solve.py runs Algorithm 2 on two OR-Library instances.
Run: python teaching/labs/lesson08b_refine_and_certify.py
"""
from _lab import check, section, done, run, example1, row_value, NAMES, LIMIT  # first: puts the repository on the path
import re

A, paths = example1()
cost = {name: c for name, _, c, t in paths}
use = {name: t for name, _, c, t in paths}


def g(n, mu, rho, b=LIMIT):
    """the value of the time row at use n, with the best integer slack: g(n) = mu (n - b) + h(n)"""
    return row_value(n, mu, rho, b)[0]


def h(n, mu, rho, b=LIMIT):
    """(5.1): the part of g that reads the count, h(n) = g(n) - mu (n - b) >= 0"""
    return g(n, mu, rho, b) - mu * (n - b)


def merged_bound(cells, mu, rho, exact_rows=False):
    """Lemma M on one subunit and one G row. A cell is a set of paths; it keeps the least reduced cost
    cbar = c + mu t - mu b and the box [lo, hi] of the uses. Returns (q_hat, back-tracked path, U, Delta)."""
    best = None
    for cell in cells:
        cb = min(cost[p] + mu * (use[p] - LIMIT) for p in cell)
        rep = sorted((cost[p] + mu * (use[p] - LIMIT), use[p], p) for p in cell)[0][2]   # least cbar, least use first
        lo, hi = min(use[p] for p in cell), max(use[p] for p in cell)
        val = cb + min(h(n, mu, rho) for n in range(lo, hi + 1))
        if best is None or val < best[0] - 1e-12:
            best = (val, rep, lo, hi, cb)
    qh, rep, lo, hi, cb = best
    U = cost[rep] + g(use[rep], mu, rho)
    delta = h(use[rep], mu, rho) - min(h(n, mu, rho) for n in range(lo, hi + 1))
    return qh, rep, U, delta


section("Exercise 10. The nine-path tie: mu = 2, t = 15, rho = 16, the time row merged into one cell of uses 10 to 15")
mu, t, rho = 2, 15, 16
check("rho = 2(t - L)", 2 * (t - 7), 16)
check("h(n) = 2(14 - n) for n <= 14, at n = 10", h(10, mu, rho), 8)
check("h(14)", h(14, mu, rho), 0)
check("h(15) = 2 + 8 - 2", h(15, mu, rho), 8)
cell = {"1-2-5-6", "1-3-2-5-6"}                       # paths a (use 15) and b (use 10), tied at priced cost 7
qh, rep, U, delta = merged_bound([cell], mu, rho)
check("q_hat: the cell's least priced cost plus the least h over uses 10 to 15", qh, 7)
check("the back-track returns", NAMES[rep], "b")
check("old stop test: b is feasible, so it stops and reports", cost[rep], 15)
check("U, the value of the back-tracked choice", U, 15)
check("Delta = h(10) - min h over the cell", delta, 8)
check("Delta = mu x slack = 2 x 4 (complementary slackness)", mu * (LIMIT - use[rep]), 8)
print("  Delta > 0, so the time row is made exact: every path keeps its own use.")
qh2, rep2, U2, delta2 = merged_bound([{p} for p in cost], mu, rho)
check("bound with the time row exact", qh2, 13)
check("its minimizer", NAMES[rep2], "c")
check("its Delta: zero, so U = q_hat", delta2, 0)
check("its miss r: zero, a certificate (Lemma M(c))", row_value(use[rep2], mu, rho)[1], 0)
check("v", min(cost[p] for p in cost if use[p] <= LIMIT), 13)


section("Exercise 11. A forcing row missed part way: mu = 0, L = 5, t = 6, rho = 2")
# Stage 1: a car flow takes a route that uses two blocks (cost 5). Stage 2: a yard builds both blocks (cost 0) or
# neither (cost 0). Forcing rows: use_i - build_i <= 0, i = 1, 2. mu = 0, rho = 2.
mu, t, rho, L = 0, 6, 2, 5
fr = lambda n: row_value(n, mu, rho, 0)[0]            # value of one forcing row at use minus build = n
interim = 5 + fr(1) + fr(1)
check("charging both interim misses after stage 1", interim, 7)
check("so the old rule prunes (7 > t = 6)", interim > t, True)
reach = (0, 1)                                          # final use - build on each row: the yard builds it or not
completion = 5 + min(fr(n) for n in reach) + min(fr(n) for n in reach)
check("least h over the reachable final counts", completion - 5, 0)
check("so the completion bound stays 5 and the cell is kept", completion, 5)
best = min(5 + fr(1 - b) + fr(1 - b) for b in (0, 1))
check("the completion the old rule would have pruned costs", best, 5)


section("Baldacci's pool on Example 1 (Book 7.5, pp. 499-500): columns within t - L of the least priced cost")
mu = 2
for tt in (14, 13):
    pool = sorted((cost[p] + mu * (use[p] - LIMIT), NAMES.get(p, p)) for p in cost
                  if cost[p] + mu * (use[p] - LIMIT) <= 7 + (tt - 7) + 1e-9)
    print(f"  t = {tt}: {len(pool)} columns: " + ", ".join(f"{n} ({pc:g})" for pc, n in pool))
check("the optimal path c is in the pool at t = 14 (a column outside it is worth more than t)", any(
    p == "1-3-2-4-6" for p in cost if cost[p] + 2 * (use[p] - LIMIT) <= 14), True)


section("Table 18: Algorithm 2 on generalized assignment (experiments/gap_solve.py), no solver after the root LP")
T18 = {"c0515_1": ("c515-1", 260, 261, 261, 6, 12, 15, 102, 29), "c0520_2": ("c520-2", 267.75, 269, 269, 4, 18, 20, 254, 94)}
out = run("gap_solve.py", *T18)
for key, (name, L, beam, opt, rounds, tracked, rows, cells, widest) in T18.items():
    head = [l for l in out.split("\n") if l.startswith(key)][0]
    trace = out.split("\n")[out.split("\n").index(head) + 1]
    rs = [(int(a), int(b.replace(",", "")), int(c.replace(",", ""))) for a, b, c in
          re.findall(r"\|T\| (\d+): ([\d,]+) cells \(widest layer ([\d,]+)\)", trace)]
    check(f"{name}: L", float(re.search(r"z ([\d.]+)", head).group(1)), L)
    check(f"{name}: beam incumbent", int(re.search(r"beam incumbent t (\d+)", head).group(1)), beam)
    check(f"{name}: proven optimum, with a certificate", (int(float(re.search(r"proven q = ([\d.]+)", head).group(1))),
                                                         "certificate" in head), (opt, True))
    check(f"{name}: rounds", len(rs), rounds)
    check(f"{name}: rows tracked at the end", rs[-1][0], tracked)
    check(f"{name}: subunits x rows", int(re.search(r"n(\d+)", head).group(1)), rows)
    check(f"{name}: most cells in a round", max(c for _, c, _ in rs), cells)
    check(f"{name}: widest stage", max(w for _, _, w in rs), widest)

done("Lesson 8b")
