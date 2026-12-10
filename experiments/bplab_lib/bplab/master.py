"""Restricted master problem and column generation (Kelley's cutting planes in the dual), as in the book's Table 3.1.

RMP:  min M y0 + sum_p c_p lam_p
      s.t. sum_p t_p lam_p <= T            [pi7 <= 0, mu = -pi7]
           y0 + sum_p lam_p = 1            [pi0]
           sum_p a_k(p) lam_p + r_k y0 >= r_k   for each row k added to A by branching   [nu_k >= 0]
      optional box on mu (book Table 6.5): a surplus and a slack on the time row, priced lo and hi.
The artificial y0 keeps every RMP feasible; a node whose final RMP still uses y0 is infeasible."""
import math

from scipy.optimize import linprog


def rmp(cols, T, M, rows=(), box=None):
    n = len(cols)
    c = [M] + [p["c"] for p in cols]
    Aub = [[0.0] + [p["t"] for p in cols]]; bub = [T]
    for S, r in rows:
        Aub.append([-float(r)] + [-float(len(p["set"] & S)) for p in cols]); bub.append(-float(r))
    Aeq = [[1.0] * (n + 1)]; beq = [1.0]
    if box is not None:                       # mu kept in [lo, hi] (book (6.67)): y1 on the time row (-1, cost hi),
        lo, hi = box                          # y2 (+1, cost -lo); their reduced costs are hi - mu >= 0 and mu - lo >= 0
        c += [hi, -lo]; Aub[0] += [-1.0, 1.0]
        for k in range(1, len(Aub)):
            Aub[k] += [0.0, 0.0]
        Aeq[0] += [0.0, 0.0]
    res = linprog(c, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=[(0, None)] * len(c), method="highs")
    mu = -res.ineqlin.marginals[0]
    nus = [-m for m in res.ineqlin.marginals[1:]]
    return res.fun, list(res.x), mu, res.eqlin.marginals[0], nus


def column_generation(eng, dom, T, M, cols, rows=(), box=None, maxit=100):
    """Returns dict(z, lam {name: value}, mu, nus, history, infeasible, cols). One pricing call per iteration."""
    cols = [p for p in cols if eng.allowed(p, dom)]
    hist = []
    for it in range(1, maxit + 1):
        z, x, mu, pi0, nus = rmp(cols, T, M, rows, box)
        rc, p = eng.price(dom, mu, pi0, rows, nus)
        lb = z + rc if (p is not None and rc < 0) else z
        lam = {cols[k - 1]["name"]: v for k, v in enumerate(x[:len(cols) + 1]) if k > 0 and v > 1e-9}
        hist.append(dict(it=it, z=round(z, 4), mu=round(mu, 4), pi0=round(pi0, 4), rc=round(rc, 4) if p else None,
                         col=p["name"] if (p is not None and rc < -1e-9) else None, lower=round(lb, 4),
                         artificial=round(x[0], 4), lam={k: round(v, 4) for k, v in lam.items()}))
        if p is None or rc >= -1e-9:
            break
        cols.append(p)
    infeasible = x[0] > 1e-7
    return dict(z=math.inf if infeasible else z, lam=lam, mu=mu, nus=nus, history=hist, infeasible=infeasible, cols=cols)


def arc_flows(eng, lam):
    by = {p["name"]: p for p in eng.paths}
    x = {}
    for n, v in lam.items():
        for a in by[n]["arcs"]:
            x[a] = x.get(a, 0.0) + v
    return x
