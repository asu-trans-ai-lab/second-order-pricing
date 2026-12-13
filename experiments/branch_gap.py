"""Section 5, Table 9: how much of the gap one branching step closes, measured as in Section 4 (gap to v after, gap
closed). Each child re-solves the master LP over its restricted pools (classical branch-and-price), and its bound is
max{z_child, q_child} with q_child the augmented bound at the child's own LP prices and a fixed penalty rho
(rho = 0: the LP bound alone). The bound after the step is the least child bound. Two splits of the root:
  column   the most fractional column j: one child with j chosen, one with j forbidden
  subunit  the subunit of interest: one child per column it may take; among the subunits that the root LP splits,
           the one whose least child bound is largest.
Kept for the record: with the parent's prices and an exact joint minimum, no split can raise the bound, because the
children divide the same choices (the least child minimum is the root minimum)."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys, math
import numpy as np
from scipy.optimize import linprog
sys.path.insert(0, _ROOT); sys.path.insert(0, _HERE)
from sop import core
from sop.apps import gap, bjv2000, blocking4
import transition as TV

def fix(pools, k, cols):
    d = dict(pools); d[k] = cols; return d

def core_case(P):
    z, lam, mu = core.dw_lp(P); v = core.exact(P)[0]; pools = {k: list(P.by_k[k]) for k in P.subunits}
    pos = {j: x for j, x in lam.items() if x > 1e-9}
    def cb(al, rho):
        if any(not al[k] for k in P.subunits): return math.inf
        zc, _, muc = core.dw_lp(P, al)
        if zc is None: return math.inf
        return zc if (rho == 0 or muc is None) else max(zc, core.joint_min(P, muc, rho, allowed=al)[0])
    j = max((j for j in pos if pos[j] < 1 - 1e-9), key=lambda j: min(pos[j], 1 - pos[j])); k = P.cols[j].k
    col = [fix(pools, k, [j]), fix(pools, k, [c for c in pools[k] if c != j])]
    split = [kk for kk in P.subunits if sum(1 for jj in pos if P.cols[jj].k == kk) >= 2]
    sub = {kk: [fix(pools, kk, [jj]) for jj in pools[kk]] for kk in split}
    return v, z, cb, col, sub, pools

def lp2(al):
    n = TV.n; N = 2 * n + 1
    cost = np.array([TV.C[j]["c"] for _ in range(2) for j in range(n)] + [1.0])
    Aeq, beq, Aub, bub = [], [], [], []
    for k in range(2):
        r = np.zeros(N); r[k*n:(k+1)*n] = 1; Aeq.append(r); beq.append(1)
    r = np.zeros(N)
    for k in range(2):
        for j in range(n):
            if "P" in TV.C[j]["S"]: r[k*n+j] = 1
    Aeq.append(r); beq.append(1)
    for k in range(2):
        r = np.zeros(N); r[k*n:(k+1)*n] = [TV.C[j]["t"] for j in range(n)]; Aub.append(r); bub.append(TV.T)
    r = np.zeros(N)
    for k in range(2):
        for j in range(n):
            if TV.LINK in TV.C[j]["arcs"]: r[k*n+j] = TV.W
    r[-1] = -1; Aub.append(r); bub.append(TV.W)
    bounds = [(0, 1 if j in al[k] else 0) for k in range(2) for j in range(n)] + [(0, None)]
    res = linprog(cost, A_ub=np.array(Aub), b_ub=bub, A_eq=np.array(Aeq), b_eq=beq, bounds=bounds, method="highs")
    if res.status != 0: return None, None, None, None
    return res.fun, -res.eqlin.marginals[2:3], -res.ineqlin.marginals[0:2], res.x

def ex2_case():
    n = TV.n; pools = {0: list(range(n)), 1: list(range(n))}
    z, muE, muG, x = lp2(pools); v = TV.optimum()[0]
    def cb(al, rho):
        if not al[0] or not al[1]: return math.inf
        zc, mE, mG, _ = lp2(al)
        if zc is None: return math.inf
        return zc if rho == 0 else max(zc, min(TV.value(a, b, mE, mG, rho)[0] for a in al[0] for b in al[1]))
    pos = {(k, j): x[k * n + j] for k in range(2) for j in range(n) if x[k * n + j] > 1e-9}
    k, j = max((kj for kj in pos if pos[kj] < 1 - 1e-9), key=lambda kj: min(pos[kj], 1 - pos[kj]))
    col = [fix(pools, k, [j]), fix(pools, k, [c for c in pools[k] if c != j])]
    split = [kk for kk in range(2) if sum(1 for (a, _) in pos if a == kk) >= 2]
    sub = {kk: [fix(pools, kk, [jj]) for jj in pools[kk]] for kk in split}
    return v, z, cb, col, sub, pools

if __name__ == "__main__":
    cases = [("2", ex2_case), ("3", lambda: core_case(gap.build())), ("4", lambda: core_case(bjv2000.build(forcing="aggregate"))),
             ("5, normal demand", lambda: core_case(blocking4.build(1.0))), ("5, double demand", lambda: core_case(blocking4.build(2.0)))]
    for name, f in cases:
        v, z, cb, col, sub, pools = f(); rstar = 2 * (v - z)
        for share in (0.0, 0.10):
            rho = share * rstar
            root = cb(pools, rho); bcol = min(cb(a, rho) for a in col)
            bsub, who = max((min(cb(a, rho) for a in kids), kk) for kk, kids in sub.items())
            r = lambda B: "%5.1f%% left, %5.1f%% closed" % (100 * (v - B) / v, 100 * (B - z) / (v - z))
            print(f"Ex {name:17s} rho {int(share*100):2d}% of rho*: root {r(root)} | column {r(bcol)} | subunit ({who}) {r(bsub)}", flush=True)
