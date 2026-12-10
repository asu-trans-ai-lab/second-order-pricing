"""Value-guided state merging on Example 5: cells cut where the cost-to-go is steep, wide where it is flat.
J_k(s) = min_D [C_k(D) + sum_i h_i(s_i + D_i)]: s enters only through h(s + D), D = use still to come, D_i in [Dlo_ki, Dhi_ki].
Row i, stage k: cut the reachable values of s_i into intervals I with
    var_ki(I) = max_{D_i in [Dlo, Dhi]} ( max_{x in I} h_i(x + D_i) - min_{x in I} h_i(x + D_i) ) <= eps,
i.e. within one interval the row's share of the cost-to-go moves by at most eps for every possible future.
Key of a cell = the interval of each row. Merging keeps the least cost and the box of the merged states (z <= q_eps <= q).
Back-track the least cell's path and price it at its true use: U = its true value, q_eps <= q <= U."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys; sys.path.insert(0, _ROOT)
import numpy as np
from sop.core import dw_lp, row_term
from sop.apps import blocking4
P = blocking4.build(mult=1.0); R = [r[1] for r in P.R]; m = len(R); V = 556000.0
z, lam, mu = dw_lp(P); mu = np.array(mu, float); rs = 2 * (V - z); b = np.array(P.rhs, float)
A = {j: np.array([P.load[j].get(i, 0.0) for i in range(m)]) for j in range(len(P.cols))}
cbar = {j: P.cols[j].cost + mu @ A[j] for j in A}
K = list(P.subunits)
lo_k = [np.array([min(A[j][i] for j in P.by_k[k]) for i in range(m)]) for k in K]
hi_k = [np.array([max(A[j][i] for j in P.by_k[k]) for i in range(m)]) for k in K]
reach = [(sum(lo_k[:t + 1]), sum(hi_k[:t + 1])) for t in range(len(K))]
fut = [(sum(lo_k[t + 1:], np.zeros(m)), sum(hi_k[t + 1:], np.zeros(m))) for t in range(len(K))]
def h(i, x, rho): return row_term(x, b[i], P.sense[i], mu[i], rho)[0] - mu[i] * (x - b[i])
def cuts(rho, eps):
    """for each stage t and row i: a dict value -> interval index"""
    out = []
    for t in range(len(K)):
        rows = []
        for i in range(m):
            a, c = int(reach[t][0][i]), int(reach[t][1][i]); d0, d1 = int(fut[t][0][i]), int(fut[t][1][i])
            Ds = range(d0, d1 + 1); idx = {}; k = 0; mx = {D: -1e18 for D in Ds}; mn = {D: 1e18 for D in Ds}
            for x in range(a, c + 1):
                vals = {D: h(i, x + D, rho) for D in Ds}
                nmx = {D: max(mx[D], vals[D]) for D in Ds}; nmn = {D: min(mn[D], vals[D]) for D in Ds}
                if max(nmx[D] - nmn[D] for D in Ds) > eps + 1e-9:        # start a new interval at x
                    k += 1; nmx = dict(vals); nmn = dict(vals)
                mx, mn = nmx, nmn; idx[x] = k
            rows.append(idx)
        out.append(rows)
    return out
def run(rho, eps):
    C = cuts(rho, eps)
    cells = {(): (0.0, np.zeros(m), np.zeros(m), ())}; built = 0
    for t, k in enumerate(K):
        nxt = {}
        for c, lo, hi, path in cells.values():
            for j in P.by_k[k]:
                lo2, hi2, c2 = lo + A[j], hi + A[j], c + cbar[j]; kk = tuple(C[t][i][int(lo2[i])] for i in range(m))
                if kk in nxt:
                    c0, l0, h0, p0 = nxt[kk]
                    nxt[kk] = (min(c0, c2), np.minimum(l0, lo2), np.maximum(h0, hi2), path + (j,) if c2 < c0 else p0)
                else: nxt[kk] = (c2, lo2, hi2, path + (j,))
        cells = nxt; built += len(cells)
    best = min(((c + sum(min(h(i, x, rho) for x in range(int(lo[i]), int(hi[i]) + 1)) for i in range(m)) - mu @ b, path)
                for c, lo, hi, path in cells.values()), key=lambda t: t[0])
    qe, path = best; s = sum(A[j] for j in path)
    U = sum(P.cols[j].cost for j in path) + sum(row_term(s[i], b[i], P.sense[i], mu[i], rho)[0] for i in range(m))
    feas = all(abs(row_term(s[i], b[i], P.sense[i], mu[i], rho)[1]) < 1e-9 for i in range(m))
    return qe, built, U, feas
if __name__ == "__main__":
    print(f"z = {z:,.1f}, v = {V:,.0f}, gap = {V - z:,.1f}; mu > 0 on rows {[R[i] for i in range(m) if mu[i] > 1e-9]}")
    for th in (1.01, 0.5):
        print(f"rho = {th} rho*")
        for f in (0, 0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0):
            qe, built, U, feas = run(th * rs, f * (V - z))
            print(f"  eps = {f:>4} gap: states {built:>6,} | bound {qe:,.1f} ({100*(qe-z)/(V-z):5.1f}%) | U {U:,.1f}{' (feasible)' if feas else ''}")
