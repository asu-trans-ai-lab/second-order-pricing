"""State-space relaxation (state merging) of the cumulative DP on Example 5, with several merging rules.
g_i(x) = mu_i (x - b_i) + h_i(x), h_i >= 0 convex. Reduced cost cbar_j = c_j + mu.a_j carries the linear part.
Exact: F_k(s) = min_j [F_{k-1}(s - a_j) + cbar_j];  q = min_s F_K(s) + sum_i h_i(s_i) - mu.b.
Merged: a key kappa; each cell keeps its least cost and the box [lo, hi] of the states merged into it;
cell + a_j goes to cell kappa(lo + a_j); merging keeps the least cost and the union of the boxes.
q_hat = min over cells of F_K + sum_i min_{x in [lo_i, hi_i]} h_i(x) - mu.b.  Then z <= q_hat <= q.
Back-track the least cell's path, recompute its true residual: r = 0 and cost = q_hat gives a certificate."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys, math, time; sys.path.insert(0, _ROOT)
import numpy as np
from sop.core import dw_lp, row_term
from sop.apps import blocking4
P = blocking4.build(mult=1.0); R = [r[1] for r in P.R]; m = len(R); V = 556000.0
z, lam, mu = dw_lp(P); mu = np.array(mu, float); rs = 2 * (V - z); b = np.array(P.rhs, float)
A = {j: np.array([P.load[j].get(i, 0.0) for i in range(m)]) for j in range(len(P.cols))}
cbar = {j: P.cols[j].cost + mu @ A[j] for j in A}
def h(i, x, rho): return row_term(x, b[i], P.sense[i], mu[i], rho)[0] - mu[i] * (x - b[i])
def hbox(i, lo, hi, rho): return min(h(i, x, rho) for x in range(int(lo), int(hi) + 1))
def g_true(s, rho): return sum(row_term(s[i], b[i], P.sense[i], mu[i], rho)[0] for i in range(m))
def resid(s, rho): return np.array([row_term(s[i], b[i], P.sense[i], mu[i], rho)[1] for i in range(m)])
F = [i for i in range(m) if R[i].startswith("f:")]; VOL = [i for i in range(m) if i not in F]
def bucket(w): return lambda s: tuple(np.floor(s / w).astype(int)) if w else ()
def keep(rows): return lambda s: tuple(s[rows])
def sums(groups): return lambda s: tuple(s[g].sum() for g in groups)
RULES = [("exact (every state)", bucket(1)), ("width 2", bucket(2)), ("width 4", bucket(4)), ("width 8", bucket(8)),
         ("keep volume rows, merge flow rows", keep(VOL)), ("keep flow rows, merge volume rows", keep(F)),
         ("sum by row kind (flow, min, handle, link)", sums([F, [i for i in VOL if R[i].startswith("min")], [21], [22]])),
         ("merge all (one cell per stage)", bucket(0))]
def run(key, rho):
    cells = {key(np.zeros(m)): (0.0, np.zeros(m), np.zeros(m), ())}; built = 0
    for k in P.subunits:
        nxt = {}
        for c, lo, hi, path in cells.values():
            for j in P.by_k[k]:
                lo2, hi2, c2 = lo + A[j], hi + A[j], c + cbar[j]; kk = key(lo2)
                if kk in nxt:
                    c0, l0, h0, p0 = nxt[kk]
                    nxt[kk] = (c2, np.minimum(l0, lo2), np.maximum(h0, hi2), path + (j,)) if c2 < c0 else (c0, np.minimum(l0, lo2), np.maximum(h0, hi2), p0)
                else: nxt[kk] = (c2, lo2, hi2, path + (j,))
        cells = nxt; built += len(cells)
    best = min(((c + sum(hbox(i, lo[i], hi[i], rho) for i in range(m)) - mu @ b, path) for c, lo, hi, path in cells.values()), key=lambda t: t[0])
    qh, path = best; s = sum(A[j] for j in path); cost = sum(P.cols[j].cost for j in path)
    r = resid(s, rho); feas = np.all(np.abs(r) < 1e-9)
    cert = feas and abs(cost - qh) < 1e-6
    return qh, built, feas, cost, cert
print(f"z = {z:,.1f}, v = {V:,.0f}, rho* = {rs:,.1f}; rows: flow {len(F)}, volume {len(VOL)}")
for name, key in RULES:
    out = []
    for th in (0.1, 0.5, 1.01, 2.0):
        t = time.time(); qh, built, feas, cost, cert = run(key, th * rs)
        out.append(f"{th}: q {qh:,.1f} ({100*(qh-z)/(V-z):.1f}%){' cert' if cert else (' feas '+format(cost,',.0f') if feas else '')}")
    print(f"{name}: states {built:,} | " + " | ".join(out))
