"""GAP, the joint minimization by HiGHS instead of Algorithm 1 (D5, way (b), December 10).
z_AU(rho, mu) = min sum_ij c_ij y_ij + sum_j mu_j r_j + rho sum_j r_j^2,  r_j = sum_i y_ij - 1,
y_ij in {0,1}, sum_j w_ij y_ij <= cap_i for each machine i (a column of machine i is its task set).
mu: the root LP prices (gap_solve.setup, mu = lam); rho = theta (v - z), v the optimum, z the root LP, delta = 1.
r_j^2 is written exactly at integers by the chords t_j >= (2k+1) r_j - k(k+1), k = -1 .. m-1.
Run: python3 -I gap_highs.py SECONDS NAME...   writes gap_highs/<name>_<theta>.json"""
import json
import os
import sys
import time

import numpy as np
import scipy.sparse as sp
from scipy.optimize import Bounds, LinearConstraint, milp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gap_solve   # noqa: E402

OUT = os.path.join(HERE, "gap_highs")


def joint(name, theta, tl):
    m, n, v, z, lam, c, w, cap = gap_solve.setup(name)
    rho = theta * (v - z)
    ny, nr = m * n, n
    N = ny + 2 * nr                                     # y, r, t
    Y = lambda i, j: i * n + j
    cost = np.zeros(N)
    for i in range(m):
        for j in range(n):
            cost[Y(i, j)] = c[i][j]
    cost[ny:ny + nr] = lam
    cost[ny + nr:] = rho
    rows, cols, vals, lo, hi = [], [], [], [], []
    k = 0
    for j in range(n):                                  # r_j - sum_i y_ij = -1
        for i in range(m):
            rows.append(k); cols.append(Y(i, j)); vals.append(-1.0)
        rows.append(k); cols.append(ny + j); vals.append(1.0)
        lo.append(-1.0); hi.append(-1.0); k += 1
    for i in range(m):                                  # capacity of machine i
        for j in range(n):
            rows.append(k); cols.append(Y(i, j)); vals.append(float(w[i][j]))
        lo.append(-np.inf); hi.append(float(cap[i])); k += 1
    for j in range(n):                                  # chords: t_j - (2kk+1) r_j >= -kk(kk+1)
        for kk in range(-1, m):
            rows += [k, k]; cols += [ny + nr + j, ny + j]; vals += [1.0, -(2 * kk + 1.0)]
            lo.append(-kk * (kk + 1.0)); hi.append(np.inf); k += 1
    A = sp.csr_matrix((vals, (rows, cols)), shape=(k, N))
    integ = np.r_[np.ones(ny), np.ones(nr), np.zeros(nr)]
    lb = np.r_[np.zeros(ny), -np.ones(nr), np.zeros(nr)]
    ub = np.r_[np.ones(ny), np.full(nr, m - 1.0), np.full(nr, np.inf)]
    t0 = time.time()
    res = milp(cost, constraints=LinearConstraint(A, lo, hi), integrality=integ, bounds=Bounds(lb, ub),
               options=dict(time_limit=tl, disp=False, mip_rel_gap=1e-9))
    sec = time.time() - t0
    out = dict(name=name, m=m, n=n, z=z, v=v, theta=theta, rho=rho, status=int(res.status), sec=sec)
    if res.x is not None:
        x = res.x
        r = np.round(x[ny:ny + nr])
        y = np.round(x[:ny]).reshape(m, n)
        plan = float(np.sum(np.array(c, float) * y))
        dual = float(getattr(res, "mip_dual_bound", res.fun))
        bound = dual if res.status != 0 else float(res.fun)
        out.update(value=float(res.fun), bound=bound, closed_pct=100 * (bound - z) / (v - z),
                   r_zero=bool(np.all(r == 0)), plan_cost=plan,
                   certificate=bool(res.status == 0 and np.all(r == 0) and abs(plan - v) < 1e-6))
    return out


def table():
    names = sorted({f.split("_1.01")[0] for f in os.listdir(OUT) if f.endswith("_1.01.json")})
    print("| Instance | m x n | Root LP | Optimum | LP gap (%) | Closed at 0.1 rho* (%) | at 0.5 rho* (%) | At 1.01 rho* | Seconds (three runs) |")
    print("|:--|:--|--:|--:|--:|--:|--:|:--|--:|")
    for nm in names:
        d = {th: json.load(open(os.path.join(OUT, f"{nm}_{th}.json"))) for th in (0.1, 0.5, 1.01)}
        a = d[1.01]
        cert = "certificate" if a.get("certificate") else "%.1f%%" % a["closed_pct"]
        print(f"| {nm} | {a['m']} x {a['n']} | {a['z']:.3f} | {a['v']:.0f} | {100 * (a['v'] - a['z']) / a['v']:.2f} | "
              f"{d[0.1]['closed_pct']:.1f} | {d[0.5]['closed_pct']:.1f} | {cert} | {sum(x['sec'] for x in d.values()):.1f} |")


def main():
    if sys.argv[1:] == ["--table"]:
        return table()
    tl = float(sys.argv[1])
    os.makedirs(OUT, exist_ok=True)
    for name in sys.argv[2:]:
        for theta in (1.01, 0.5, 0.1):
            d = joint(name, theta, tl)
            json.dump(d, open(os.path.join(OUT, f"{name}_{theta}.json"), "w"), indent=1, default=float)
            print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()}), flush=True)


if __name__ == "__main__":
    main()
