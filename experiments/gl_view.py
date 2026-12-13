"""Section 3.10: the Gilmore-Lawler view on Example 3 (generalized assignment, E rows only, so no slack).
Half-split bound  kappa + sum_k min_p [ cbar_p + 1/2 sum_{l != k} min_q K_pq ]  against the joint minimum and z."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys
import numpy as np
sys.path.insert(0, _ROOT)
from sop.core import dw_lp, joint_min, exact
from sop.apps import gap
P = gap.build(); z, lam, mu = dw_lp(P); v = exact(P)[0]; kid = P.k_index()
ks = sorted(set(kid.values())); cols = {k: [j for j, c in enumerate(P.cols) if kid[c.k] == k] for k in ks}
b = np.array(P.rhs, float); m = len(b)
def a(j):
    x = np.zeros(m)
    for i, val in P.load[j].items(): x[i] = val
    return x
for rho in (0.0, 1.5, 3.0, 4.0, 8.0):
    kappa = -float(np.dot(mu, b)) + rho / 2 * float(b @ b)
    cbar = {j: P.cols[j].cost + float(np.dot(mu, a(j))) + rho / 2 * float(a(j) @ a(j)) - rho * float(b @ a(j)) for k in ks for j in cols[k]}
    K = lambda p, q: rho * float(a(p) @ a(q))
    gl = kappa + sum(min(cbar[p] + 0.5 * sum(min(K(p, q) for q in cols[l]) for l in ks if l != k) for p in cols[k]) for k in ks)
    # fix machine 0 at p, price machine 1 exactly (two subunits: exact)
    k0, k1 = ks
    fix = kappa + min(cbar[p] + min(cbar[q] + K(p, q) for q in cols[k1]) for p in cols[k0])
    q = joint_min(P, mu, rho)[0]
    print(f"rho {rho:4g}: half-split bound {gl:8.3f} | fix one, price the other {fix:8.3f} | joint minimum {q:8.3f} | z {z:.2f} v {v:g}")
