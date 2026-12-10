"""Solve GAP with the augmented bound and a merged cumulative state, no integer-programming solver.
Rows: D_i (machine i picks one column = a task set within capacity), E_j: sum_i a_ij = 1 (task j taken once).
q_rho = min over one column per machine of sum_i cbar_i + sum_j rho/2 (s_j - 1)^2 - sum_j lam_j,  cbar = c + sum_{j in col} lam_j.
1. Root LP (column generation): z, lam.   2. Heuristic incumbent t (regret greedy + shift/swap).   3. rho = 2(t - z) >= rho*:
   then q = v, and if t > v the minimizer has r = 0, i.e. it is an optimal assignment (certificate).
4. q by a DP over machines on a merged state: only tasks in T keep their count (capped at 2); others pay 0 (z <= q_T <= q).
   A cell is dropped when  cost + h_T(s) + sum_{later i'} min_col [cbar + sum_{j in T} rho (s_j - 1/2) a_j] - sum lam > t
   (adding task j to a count s changes rho/2 (s-1)^2 by rho (s - 1/2) or more, so this never exceeds the best completion).
5. Refine: back-track; tasks taken != 1 times join T; stop when none: then q_T = q."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import json, os, sys, time
BPLAB = _os.path.join(_ROOT, "experiments", "bplab_lib"); sys.path.insert(0, BPLAB)
import numpy as np
from bplab import gap
folder = os.path.join(_ROOT, "data", "instances", "ex3b_gap_c0515")
def setup(name):
    I = gap.load(os.path.join(folder, name)); eng = gap.GapEngine(I); m, n = I["m"], I["n"]
    v = float(json.load(open(os.path.join(folder, "reference", "book.json")))["optimum"][name])
    r = gap.column_generation(eng, {}, []); z = float(r["z"]); lam = -np.array(r["pi"])
    c, w, cap = np.array(I["c"], float), np.array(I["w"], float), np.array(I["d"], float)
    return m, n, v, z, lam, c, w, cap
def columns(c, w, cap, i):
    m, n = c.shape; out = []
    def rec(j, load, cost, mask):
        if j == n: out.append((mask, cost)); return
        rec(j + 1, load, cost, mask)
        if load + w[i][j] <= cap[i]: rec(j + 1, load + w[i][j], cost + c[i][j], mask | (1 << j))
    rec(0, 0.0, 0.0, 0); return out
def heuristic(c, w, cap):
    m, n = c.shape; best = None
    for key in (lambda i, j: c[i][j], lambda i, j: w[i][j] / cap[i]):
        load = np.zeros(m); a = [-1] * n; left = set(range(n)); ok = True
        while left and ok:
            pick = None
            for j in left:
                f = sorted((key(i, j), i) for i in range(m) if load[i] + w[i][j] <= cap[i])
                if not f: ok = False; break
                reg = f[1][0] - f[0][0] if len(f) > 1 else 1e18
                if pick is None or reg > pick[0]: pick = (reg, j, f[0][1])
            if ok: _, j, i = pick; a[j] = i; load[i] += w[i][j]; left.discard(j)
        if not ok: continue
        improved = True
        while improved:                                   # shift and swap until no gain
            improved = False
            for j in range(n):
                for i in range(m):
                    if i != a[j] and load[i] + w[i][j] <= cap[i] and c[i][j] < c[a[j]][j] - 1e-9:
                        load[a[j]] -= w[a[j]][j]; load[i] += w[i][j]; a[j] = i; improved = True
            for j in range(n):
                for k in range(j + 1, n):
                    p, q = a[j], a[k]
                    if p == q: continue
                    d = c[q][j] + c[p][k] - c[p][j] - c[q][k]
                    if d < -1e-9 and load[q] - w[q][k] + w[q][j] <= cap[q] and load[p] - w[p][j] + w[p][k] <= cap[p]:
                        load[q] += w[q][j] - w[q][k]; load[p] += w[p][k] - w[p][j]; a[j], a[k] = q, p; improved = True
        val = sum(c[a[j]][j] for j in range(n))
        if best is None or val < best[0]: best = (val, a)
    return best
def solve(m, n, lam, ALL, rho, T, UB, beam=None, cap=2):
    """merged DP over machines; beam=B keeps only the B cells of least completion bound (an incumbent search, no bound)."""
    T = sorted(T); t_ = len(T); pw = (cap + 1) ** np.arange(t_, dtype=np.int64)
    menus = []
    for i in range(m):                                    # least cbar for each pattern on T
        M = {}
        for mask, cc in ALL[i]:
            p = tuple((mask >> j) & 1 for j in T); cb = cc + sum(lam[j] for j in range(n) if (mask >> j) & 1)
            if cb < M.get(p, (1e18,))[0]: M[p] = (cb, mask)
        keys = list(M); menus.append((np.array(keys, np.int8).reshape(len(keys), t_), np.array([M[k][0] for k in keys]), [M[k][1] for k in keys]))
    cheap = [sum((menus[ii][1] - 0.5 * rho * menus[ii][0].sum(1)).min() for ii in range(i + 1, m)) for i in range(m)]
    def tailbound(S, i):                                  # sum over machines after i of the corrected-price minimum
        out = np.zeros(len(S)); D = rho * (S.astype(float) - 0.5)
        for ii in range(i + 1, m):
            Pm, Pc, _ = menus[ii]; Pf = Pm.astype(float)
            for a0 in range(0, len(S), 2000): out[a0:a0 + 2000] += (Pc[None, :] + D[a0:a0 + 2000] @ Pf.T).min(1)
        return out
    hT = lambda S: 0.5 * rho * ((S.astype(np.int64) - 1) ** 2).sum(1)
    S = np.zeros((1, t_), np.int8); C = np.zeros(1); layers = []; kept = []
    for i in range(m):
        Pm, Pc, _ = menus[i]; ch = max(1, 1_000_000 // len(Pm))
        run = (np.zeros(0, np.int64), np.zeros((0, t_), np.int8), np.zeros(0), np.zeros(0, np.int64), np.zeros(0, np.int64))
        def dedupe(code, S_, C_, par_, pat_):
            o = np.lexsort((C_, code)); f_ = np.r_[True, code[o][1:] != code[o][:-1]] if len(o) else np.zeros(0, bool); sel_ = o[f_]
            return code[sel_], S_[sel_], C_[sel_], par_[sel_], pat_[sel_]
        for a0 in range(0, len(S), ch):                    # expand a chunk, cut by the cheap bound, merge into the running set
            Sc = S[a0:a0 + ch]; S2 = np.minimum(Sc[:, None, :] + Pm[None, :, :], cap).reshape(len(Sc) * len(Pm), t_)
            C2 = (C[a0:a0 + ch, None] + Pc[None, :]).ravel()
            par = np.repeat(np.arange(a0, a0 + len(Sc)), len(Pm)); pat = np.tile(np.arange(len(Pm)), len(Sc))
            ok = C2 + hT(S2) + cheap[i] - lam.sum() <= UB + 1e-9
            S2, C2, par, pat = S2[ok], C2[ok], par[ok], pat[ok]
            part = dedupe(S2.astype(np.int64) @ pw, S2, C2, par, pat)
            run = dedupe(*[np.concatenate([x, y]) for x, y in zip(run, part)])
            if len(run[0]) > 400_000:                      # cut the running set by the strong bound as well
                kp = run[2] + hT(run[1]) + tailbound(run[1], i) - lam.sum() <= UB + 1e-9; run = tuple(x[kp] for x in run)
        code, S, C, par, pat = run; S = S.reshape(len(code), t_)
        lb = C + hT(S) + tailbound(S, i) - lam.sum(); keep = lb <= UB + 1e-9
        if beam is not None: keep &= np.argsort(np.argsort(lb)) < beam
        S, C, par, pat = S[keep], C[keep], par[keep], pat[keep]; layers.append((par, pat)); kept.append(len(S))
        if len(S) == 0: return None, kept, None
    f = C + hT(S) - lam.sum()
    if beam is not None:                                  # incumbent search: least cost among cells with every task taken once
        if t_ < n: raise ValueError("beam needs every task tracked")
        ok = np.where((S == 1).all(1))[0]
        if len(ok) == 0: return None, kept, None
        f = np.where((S == 1).all(1), f, np.inf)
    k = int(np.argmin(f)); q = float(f[k]); masks = []
    for i in range(m - 1, -1, -1):
        par, pat = layers[i]; masks.append(menus[i][2][pat[k]]); k = par[k]
    return q, kept, masks[::-1]
def run(name):
    m, n, v, z, lam, c, w, cap = setup(name); t0 = time.time()
    ALL = [columns(c, w, cap, i) for i in range(m)]
    th, a = heuristic(c, w, cap); t = th
    qb, _, mb = solve(m, n, lam, ALL, 2 * (th - z), set(range(n)), th, beam=BEAM)   # beam on the same DP: an incumbent
    if qb is not None: t = min(t, round(qb, 6))
    rho = 2 * (t - z); T = set(); log = []; CAP = 2
    if t <= np.ceil(z - 1e-6) + 1e-6:                     # integer costs: v >= ceil(z) = t, the LP bound already proves t
        return dict(th=th, name=name, m=m, n=n, cols=sum(map(len, ALL)), z=z, v=v, t=t, rho=0.0, log=[], q=float(np.ceil(z - 1e-6)), feas=False, cost=None, sec=time.time() - t0)
    while True:
        q, kept, masks = solve(m, n, lam, ALL, rho, T, t, cap=CAP)
        if q is None: log.append((len(T), sum(kept), max(kept), None)); break   # every cell cut: no completion below t
        cnt = [sum((mk >> j) & 1 for mk in masks) for j in range(n)]
        log.append((len(T), sum(kept), max(kept), q))
        new = {j for j in range(n) if cnt[j] != 1 and j not in T}
        if not new and any(cnt[j] > CAP for j in T): CAP += 1; continue      # a tracked count hit the cap: widen it
        if not new: break
        T |= new
    feas = q is not None and all(x == 1 for x in cnt)
    cost = sum(c[i][j] for i, mk in enumerate(masks) for j in range(n) if (mk >> j) & 1) if feas else None
    return dict(th=th, name=name, m=m, n=n, cols=sum(map(len, ALL)), z=z, v=v, t=t, rho=rho, log=log, q=q, feas=feas, cost=cost, sec=time.time() - t0)
BEAM = 300
if __name__ == "__main__":
    for name in sys.argv[1:]:
        r = run(name)
        steps = " -> ".join(f"|T| {a}: {b:,} cells (widest layer {c_:,}), q {d:.3f}" if d is not None else f"|T| {a}: all cut" for a, b, c_, d in r["log"])
        print(f"{r['name']} m{r['m']} n{r['n']} cols {r['cols']:,}: z {r['z']:.3f}, greedy {r['th']:.0f}, beam incumbent t {r['t']:.0f}, rho {r['rho']:.3f}; "
              f"proven {('q = %.3f' % r['q']) if r['q'] is not None else 'none'}{', optimal assignment cost %.0f (certificate)' % r['cost'] if r['feas'] else ''}; "
              f"book v {r['v']:.0f}; {r['sec']:.1f} s\n    {steps}", flush=True)
