"""Lesson 1. One price, one path (paper Sections 2.2-2.3; Table 1, Figure 2, equations (2.3)-(2.5)).

Question: why does a price stop at z = 7 when the optimum is v = 13?
Run: python teaching/labs/lesson01_one_price.py
"""
import numpy as np
from scipy.optimize import linprog
from _lab import check, section, done, example1, NAMES, LIMIT

A, paths = example1()

section("Table 1: the nine paths of Example 1, by cost; last column c_p + 2(t_p - 14)")
TABLE1 = [("1-2-4-6", 3, 18, 11), ("1-2-5-6", 5, 15, 7), ("1-3-2-4-6", 13, 13, 11), ("1-2-4-5-6", 14, 14, 14),
          ("1-3-2-5-6", 15, 10, 7), ("1-3-4-6", 16, 17, 22), ("1-3-2-4-5-6", 24, 9, 14), ("1-3-5-6", 24, 8, 12),
          ("1-3-4-5-6", 27, 13, 25)]
check("number of paths from 1 to 6", len(paths), 9)
got = {name: (c, t) for name, _, c, t in paths}
for name, c, t, pc in TABLE1:
    label = NAMES.get(name, name)
    check(f"path {label}: cost", got[name][0], c)
    check(f"path {label}: time", got[name][1], t)
    check(f"path {label}: priced cost at mu = 2", got[name][0] + 2 * (got[name][1] - LIMIT), pc)

section("The optimum v: the cheapest path within 14 minutes")
feasible = [(c, name) for name, _, c, t in paths if t <= LIMIT]
v, vpath = min(feasible)
check("v", v, 13)
check("optimal path", NAMES.get(vpath, vpath), "c")

section("Path form (2.3), linear relaxation: column generation stops at a mixture")
c = np.array([p[2] for p in paths], float)
t = np.array([p[3] for p in paths], float)
res = linprog(c, A_ub=[t], b_ub=[LIMIT], A_eq=[np.ones(len(paths))], b_eq=[1], bounds=(0, None), method="highs")
z = res.fun
mu_star = -res.ineqlin.marginals[0]
check("z, the first-order bound", z, 7)
check("price of the time row, mu*", mu_star, 2)
share = {NAMES.get(paths[j][0], paths[j][0]): round(res.x[j], 6) for j in range(len(paths)) if res.x[j] > 1e-9}
check("LP share of path a", share.get("a", 0), 0.8)
check("LP share of path b", share.get("b", 0), 0.2)
check("average time of the mixture", float(t @ res.x), 14)
check("gap v - z", v - z, 6)
check("gap as a share of v, percent (Section 4.3)", 100 * (v - z) / v, 46.2, tol=0.05)

section("Exercise 1. The Lagrangian bound (2.4), L(mu) = min_p c_p + mu (t_p - 14)")
L = lambda mu: min(cp + mu * (tp - LIMIT) for _, _, cp, tp in paths)
for mu, want in zip((0, 1, 2, 3, 4), (3, 6, 7, 3, -1)):
    check(f"L({mu})", L(mu), want)
grid = np.linspace(0, 6, 601)
best_mu = grid[int(np.argmax([L(m) for m in grid]))]
check("best price, the maximizer of L", best_mu, 2, tol=1e-9)
tied = sorted(NAMES.get(name, name) for name, _, cp, tp in paths if abs(cp + 2 * (tp - LIMIT) - 7) < 1e-9)
check("paths tied at mu = 2", tuple(tied), ("a", "b"))
check("subgradient mixture 0.8 x (+1) + 0.2 x (-4)", 0.8 * 1 + 0.2 * (-4), 0)

section("Exercise 2. Mix 0.8 of a with 0.2 of b")
check("time of the mixture", 0.8 * 15 + 0.2 * 10, 14)
check("cost of the mixture", 0.8 * 5 + 0.2 * 15, 7)

section("Exercise 3. The gap in two parts (2.5), at mu = 2, for path c (time 13, one minute of room)")
room = 2 * 1
distance = (13 + 2 * (13 - LIMIT)) - L(2)
check("price of the room left, mu s*", room, 2)
check("distance from the cheapest path", distance, 4)
check("v - L(2)", room + distance, 6)
worst = min(mu * max(0, LIMIT - 13) + (13 + mu * (13 - LIMIT) - L(mu)) for mu in grid)
check("least of the two parts over all prices (never below 6)", worst, 6, tol=1e-9)

section("Time-space form (Section 2.2): the limit built into the network")
states, frontier = {(1, 0)}, [(1, 0)]
while frontier:
    i, tau = frontier.pop()
    for (a, b), (cc, tt) in A.items():
        if a == i and tau + tt <= LIMIT and (b, tau + tt) not in states:
            states.add((b, tau + tt))
            frontier.append((b, tau + tt))
check("pairs (i, tau) reachable within 14 minutes", len(states), 18)
dist = {(1, 0): 0}
for s in sorted(states, key=lambda x: x[1]):
    for (a, b), (cc, tt) in A.items():
        if a == s[0] and (b, s[1] + tt) in states and s in dist:
            dist[(b, s[1] + tt)] = min(dist.get((b, s[1] + tt), 1e9), dist[s] + cc)
check("shortest path in the time-space network", min(d for (i, tau), d in dist.items() if i == 6), 13)

done("Lesson 1")
