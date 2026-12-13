"""Lesson 7. Seven ways (paper Sections 4.1-4.3 and 6.1; all six examples; Tables 14-15, Figures 10-11, (4.4)).

Question: how much of the gap does each of seven ways close?
This lab runs three experiment scripts, experiments/ablation_seven.py, root_solver_six.py and branch_gap.py
(about 15 s together), reads their lines, and computes the augmented-bound column of Table 14 itself.
Run: python teaching/labs/lesson07_seven_ways.py
"""
from _lab import check, section, done, run  # first: puts the repository on the path
import re
from sop.core import dw_lp, exact, joint_min
from sop.apps import amo, gap, bjv2000, blocking4, snsp_ex1
import transition as TV

ROWS = ["1", "2", "3", "4", "5, normal demand", "5, double demand", "6"]
T14 = {"1": (46.2, 5, 100), "2": (35.7, 27, 80), "3": (1.6, 4, 100), "4": (41.2, 19, 86),
       "5, normal demand": (7.6, 3, 62), "5, double demand": (17.3, 33, 17), "6": (35.0, 2387, 2.04)}

section("Table 14: G0, the solver's root, plain branching (experiments/ablation_seven.py, root_solver_six.py)")
out = run("ablation_seven.py")
blocks = re.split(r"\n(?=Ex )", out.strip())
abl = {}
for b in blocks:
    head = b.split("\n")[0]
    name = re.match(r"Ex (.+?)\s+n=", head).group(1).strip()
    g0 = float(re.search(r"G0=\s*([\d.]+)%", head).group(1))
    nodes = int(re.search(r"in (\d+) nodes", head).group(1))
    ways = {m.group(1): (float(m.group(2)), float(m.group(3))) for m in
            re.finditer(r"(strong|root|ld|rlt)\s+gap to v after\s+(-?[\d.]+)%\s+gap closed\s+(-?[\d.]+)%", b)}
    abl[name] = (g0, nodes, ways)
for r in ROWS:
    g0, nodes, ways = abl[r]
    check(f"Example {r}: G0 (4.1), percent", g0, T14[r][0], tol=0.05)
    check(f"Example {r}: solver's root cuts, gap to v after, percent", ways["root"][0], 0, tol=0.005)
    check(f"Example {r}: plain branch-and-bound nodes", nodes, T14[r][1])
check("Example 6: Lagrangian decomposition, gap closed, percent", abl["6"][2]["ld"][1], 32.0, tol=0.05)
check("Example 6: RLT level 1, gap closed, percent", abs(abl["6"][2]["rlt"][1]), 0, tol=0.05)
check("Example 6: three valid inequalities raise z to 6 (Hewitt and Lehuede 2026): gap closed, percent",
      100 * (6 - 4.55) / (7 - 4.55), 59.2, tol=0.05)
rs6 = run("root_solver_six.py")
for line in rs6.strip().split("\n"):
    m = re.match(r"(Example .+?)\s+root bound\s+([\d,.]+)\s+incumbent\s+([\d,.]+)", line)
    if m:
        check(f"{m.group(1)}: HiGHS root bound equals its incumbent", float(m.group(2).replace(",", "")), float(m.group(3).replace(",", "")))

section("Table 14: the augmented bound closes every gap at rho_v; the share rho_v / rho*")
def row(name, z, v, q):
    rs = 2 * (v - z)
    lo, hi = 0.0, rs
    for _ in range(32):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if q(mid) >= v - 1e-7 * max(1, abs(v)) else (mid, hi)
    return rs, hi
def core(P):
    z, lam, mu = dw_lp(P)
    return z, exact(P)[0], (lambda rho: joint_min(P, mu, rho)[0])
res, yE, yU = TV.lp()
muE, muG = -yE[2:2 + len(TV.names)], -yU[0:2]
z6, mu6 = snsp_ex1.lp()
cases = {"1": core(amo.build()), "2": (res.fun, TV.optimum()[0], lambda rho: TV.joint_min(muE, muG, rho)[0]),
         "3": core(gap.build()), "4": core(bjv2000.build(forcing="aggregate")),
         "5, normal demand": core(blocking4.build(mult=1.0)), "5, double demand": core(blocking4.build(mult=2.0)),
         "6": (z6, snsp_ex1.optimum(), lambda rho: snsp_ex1.joint_min(mu6, rho)[0])}
for r in ROWS:
    z, v, q = cases[r]
    rs, rv = row(r, z, v, q)
    check(f"Example {r}: augmented bound at 1.001 rho_v, gap to v after, percent", 100 * (v - min(q(1.001 * rv), v)) / v, 0, tol=1e-6)
    tol = 0.005 if r == "6" else 0.5
    check(f"Example {r}: rho_v / rho*, percent", 100 * rv / rs, T14[r][2], tol=tol)

section("Exercise 5 and the identity (4.4) on every example, at 10% of rho*")
for r in ROWS:
    z, v, q = cases[r]
    B = min(q(0.2 * (v - z)), v)
    G0, G, GC = (v - z) / v, (v - B) / v, (B - z) / (v - z)
    check(f"Example {r}: G0 (1 - GC) = G", G0 * (1 - GC), G, tol=1e-9)
    check(f"Example {r}: gap closed at least 10% (Lemma 2)", GC >= 0.1 - 1e-9, True)

section("Table 15: one branching step, gap left in percent of v (experiments/branch_gap.py)")
T15 = {"2": (35.7, 35.7, 28.6, 28.6, 28.6, 25.0), "3": (1.6, 0.0, 0.0, 1.5, 0.0, 0.0),
       "4": (41.2, 41.2, 0.0, 32.9, 32.9, 0.0), "5, normal demand": (7.6, 0.0, 0.0, 4.6, 0.0, 0.0),
       "5, double demand": (17.3, 16.2, 0.6, 2.6, 2.1, 0.0)}
bg = run("branch_gap.py")
got = {}
for line in bg.strip().split("\n"):
    m = re.match(r"Ex (.+?)\s+rho\s+(\d+)% of rho\*: root\s+([\d.]+)% left.*?column\s+([\d.]+)% left.*?subunit \((.+?)\)\s+([\d.]+)% left", line)
    if m:
        got.setdefault(m.group(1).strip(), {})[int(m.group(2))] = (float(m.group(3)), float(m.group(4)), float(m.group(6)), m.group(5))
for r, want in T15.items():
    lp, al = got[r][0], got[r][10]
    for lab, g, w in zip(("LP root", "LP split on the column", "LP split on the subunit",
                          "10% of rho*: root", "10% of rho*: split on the column", "10% of rho*: split on the subunit"),
                         (lp[0], lp[1], lp[2], al[0], al[1], al[2]), want):
        check(f"Example {r}: {lab}", g, w, tol=0.05)
check("Example 4: the subunit of interest is yard O", got["4"][0][3], "yard O")
check("Example 5, normal demand: the subunit of interest is yard b", got["5, normal demand"][0][3], "yard b")
check("Example 5, double demand: the subunit of interest is car flow a->d", got["5, double demand"][0][3], "kad")

done("Lesson 7")
