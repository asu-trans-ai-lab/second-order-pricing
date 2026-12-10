"""Single-source capacitated facility location (Holmberg, Ronnqvist, Yuan 1999 instances) with the augmented bound and a
merged cumulative state; the same machinery as gap_solve.py (no integer-programming solver).
Subunit = facility j.  Column = closed (cost 0) or open serving S with sum_{i in S} d_i <= s_j, cost f_j + sum_{i in S} c_ji.
D rows: one column per facility.  E rows: sum_j sum_k a_ik x_jk = 1 for each customer i.  No G/H rows.
cbar(S) = f_j + sum_{i in S} (c_ji + lam_i), lam = -(customer duals);  sigma_j = min(0, min_S cbar) (a knapsack);  z = sum sigma - sum lam.
Menu of facility j for a tracked set T: for each pattern p of T within capacity, the untracked customers are filled by a knapsack
at cbar prices in the capacity left; a pattern whose cbar - sigma_j exceeds t - z cannot occur in a minimizer of value <= t."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_os.path.dirname(_HERE))
import sys, time
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csc_matrix
sys.path.insert(0, _os.path.dirname(_HERE))
from gap_solve import solve                     # merged DP over subunits, completion-bound pruning, beam option
DATA = (_os.environ.get("SSCFL_DIR") or _os.path.join(_ROOT, "data", "sscfl", "Instances"))
def load(name):
    t = open(f"{DATA}/{name}").read().split(); J, I = int(t[0]), int(t[1])
    sf = np.array(t[2:2 + 2 * J], float).reshape(J, 2); d = np.array(t[2 + 2 * J:2 + 2 * J + I], float)
    C = np.array(t[2 + 2 * J + I:2 + 2 * J + I + J * I], float).reshape(J, I)       # per facility (Holmberg's page)
    return J, I, sf[:, 0], sf[:, 1], d, C
def knap(vals, wts, cap):
    """0-1 knapsack, minimise sum vals (only negative items), weight <= c for every c <= cap; returns best[c] and a picker."""
    items = [k for k in range(len(vals)) if vals[k] < 0]; cap = int(cap); best = np.zeros(cap + 1); keep = []
    for k in items:
        w = int(wts[k]); nb = best.copy()
        if w <= cap: nb[w:] = np.minimum(best[w:], best[:cap + 1 - w] + vals[k])
        keep.append(nb < best - 1e-12); best = nb
    def pick(c):
        c = int(c); out = []
        for idx in range(len(items) - 1, -1, -1):
            if keep[idx][c]: out.append(items[idx]); c -= int(wts[items[idx]])
        return out
    return best, pick
def root_lp(J, I, s, f, d, C):
    cols = [(j, (), 0.0) for j in range(J)] + [(-1, (i,), 1e6) for i in range(I)]   # closed columns, artificials
    while True:
        A = np.zeros((J + I, len(cols)))
        for k, (j, S, _) in enumerate(cols):
            if j >= 0: A[j, k] = 1
            for i in S: A[J + i, k] = 1
        r = linprog([c for _, _, c in cols], A_eq=csc_matrix(A), b_eq=np.ones(J + I), bounds=(0, None), method="highs")
        sig, pi = r.eqlin.marginals[:J], r.eqlin.marginals[J:]; added = 0
        for j in range(J):
            best, pick = knap(C[j] - pi, d, s[j])
            if f[j] + best[int(s[j])] - sig[j] < -1e-7:
                S = tuple(sorted(pick(s[j]))); cols.append((j, S, f[j] + C[j, list(S)].sum())); added += 1
        if not added: return r.fun, -pi, cols
def menus_for(J, I, s, f, d, C, lam, T, G):
    """per facility: list of (mask over customers, true cost), one per pattern on T whose excess over sigma_j is <= G."""
    T = sorted(T); Tset = set(T); out = []; ncol = 0
    for j in range(J):
        v = C[j] + lam; U = [i for i in range(I) if i not in Tset]
        bestU, pickU = knap(v[U], d[U], s[j]); bestA, _ = knap(v, d, s[j])
        sig = min(0.0, f[j] + bestA[int(s[j])]); cols = []
        if 0.0 - sig <= G + 1e-9: cols.append((0, 0.0))
        negsuf = np.r_[np.cumsum([min(0.0, v[i]) for i in T][::-1])[::-1], 0.0] if T else np.zeros(1)
        def dfs(k, dsum, vsum, mask):
            if f[j] + vsum + negsuf[k] + bestU[int(s[j] - dsum)] - sig > G + 1e-9: return
            if k == len(T):
                rest = [U[a] for a in pickU(s[j] - dsum)]; full = mask
                for i in rest: full |= 1 << i
                Sx = [i for i in range(I) if (full >> i) & 1]; cols.append((full, f[j] + C[j, Sx].sum())); return
            i = T[k]
            if dsum + d[i] <= s[j]: dfs(k + 1, dsum + d[i], vsum + v[i], mask | (1 << i))
            dfs(k + 1, dsum, vsum, mask)
        dfs(0, 0.0, 0.0, 0); out.append(cols); ncol += len(cols)
    return out, ncol
def heuristic(J, I, s, f, d, C):
    a = -np.ones(I, int); load = np.zeros(J)
    for i in np.argsort(-d):
        opts = [(C[j, i] + (f[j] if load[j] == 0 else 0), j) for j in range(J) if load[j] + d[i] <= s[j]]
        j = min(opts)[1]; a[i] = j; load[j] += d[i]
    cost = lambda a: C[a, np.arange(I)].sum() + f[np.unique(a)].sum()
    cur = cost(a); improved = True
    while improved:
        improved = False
        for i in range(I):                                  # shift
            for j in range(J):
                if j != a[i] and load[j] + d[i] <= s[j]:
                    b = a.copy(); b[i] = j; cb = cost(b)
                    if cb < cur - 1e-9: load[a[i]] -= d[i]; load[j] += d[i]; a, cur, improved = b, cb, True
        for i in range(I):                                  # swap
            for k in range(i + 1, I):
                p, q = a[i], a[k]
                if p != q and load[q] - d[k] + d[i] <= s[q] and load[p] - d[i] + d[k] <= s[p]:
                    b = a.copy(); b[i], b[k] = q, p; cb = cost(b)
                    if cb < cur - 1e-9: load[q] += d[i] - d[k]; load[p] += d[k] - d[i]; a, cur, improved = b, cb, True
        for j in set(a.tolist()):                           # close a facility, re-place its customers greedily
            b = a.copy(); ld = load.copy(); ld[j] = 0; ok = True
            for i in np.where(a == j)[0][np.argsort(-d[a == j])]:
                opts = [(C[jj, i] + (f[jj] if ld[jj] == 0 else 0), jj) for jj in range(J) if jj != j and ld[jj] + d[i] <= s[jj]]
                if not opts: ok = False; break
                jj = min(opts)[1]; b[i] = jj; ld[jj] += d[i]
            if ok and cost(b) < cur - 1e-9: a, cur, load, improved = b, cost(b), ld, True
    return cur, a
def run(name, beam=300):
    J, I, s, f, d, C = load(name); t0 = time.time()
    z, lam, _ = root_lp(J, I, s, f, d, C); th, _ = heuristic(J, I, s, f, d, C); t = th; lp = ceilz = np.ceil(z - 1e-6)
    out = dict(name=name, J=J, I=I, z=z, th=th)
    if th > ceilz + 1e-6:                                   # incumbent search: beam on the same DP, every customer tracked,
        for share in (0.002, 0.005, 0.01, 0.02, 0.05):     # menus limited to columns within share*z of their facility's best
            G = min(share * z, th - z); M, nb = menus_for(J, I, s, f, d, C, lam, range(I), G)
            qb, _, _ = solve(J, I, lam, M, 2 * (th - z), set(range(I)), th, beam=beam)
            if qb is not None: t = min(t, round(qb, 6)); out["beam"] = (share, nb); break
    out["t"] = t; log = []
    if t <= ceilz + 1e-6:
        out.update(q=ceilz, feas=None, log=log, sec=time.time() - t0, rho=0.0); return out
    rho = 2 * (t - z); T = set(); CAP = 2
    while True:
        M, ncol = menus_for(J, I, s, f, d, C, lam, T, t - z)
        q, kept, masks = solve(J, I, lam, M, rho, T, t, cap=CAP)
        if q is None: log.append((len(T), ncol, sum(kept), None)); break
        cnt = [sum((mk >> i) & 1 for mk in masks) for i in range(I)]; log.append((len(T), ncol, sum(kept), max(kept), q))
        new = {i for i in range(I) if cnt[i] != 1 and i not in T}
        if not new and any(cnt[i] > CAP for i in T): CAP += 1; continue
        if not new: break
        T |= new
    feas = q is not None and all(x == 1 for x in cnt)
    cost = sum(f[j] + sum(C[j, i] for i in range(I) if (mk >> i) & 1) for j, mk in enumerate(masks) if mk) if feas else None
    out.update(q=q, feas=feas, cost=cost, log=log, sec=time.time() - t0, rho=rho); return out
if __name__ == "__main__":
    for name in sys.argv[1:]:
        r = run(name)
        steps = " -> ".join(f"|T| {e[0]}: menu {e[1]:,}, cells {e[2]:,} (widest {e[3]:,}), q {e[4]:.2f}" if len(e) == 5 else f"|T| {e[0]}: all cut" for e in r["log"])
        print(f"{r['name']} J{r['J']} I{r['I']}: z {r['z']:.2f}, local search {r['th']:.0f}, incumbent t {r['t']:.0f}, rho {r['rho']:.2f}"
              f"{', beam (share %.3f, menu %d)' % r['beam'] if 'beam' in r else ''}; proven {r['q']:.2f}"
              f"{' with optimal assignment %.0f (certificate)' % r['cost'] if r.get('feas') else (' by the LP bound' if r['feas'] is None else '')}; {r['sec']:.1f} s"
              + (f"\n    {steps}" if steps else ""), flush=True)
