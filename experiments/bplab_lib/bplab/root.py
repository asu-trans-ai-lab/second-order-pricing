"""Ways to reach the root bound. Each returns one row per pricing call: (call, mu, Lagrangian value, best lower bound).
  kelley   column generation from an empty pool (the book's Table 3.1)
  box      column generation with mu kept in [1.9, 2.1] (the book's Table 6.5)
  prox     proximal steps on mu from mu = 0 (one pricing call per step)
  report   one labeling pass keeping every non-dominated (time, cost) label: the envelope gives the bound and mu"""
import itertools
import math

from .master import column_generation


def kelley(eng, M=100.0, box=None):
    T = eng.T; c0 = eng.calls
    r = column_generation(eng, [], T, M, [], box=box)
    rows, best = [], -math.inf
    for h in r["history"]:
        best = max(best, h["lower"])
        rows.append(dict(call=h["it"], mu=h["mu"], z=h["z"], lagrangian=h["lower"], lower=round(best, 4), column=h["col"], lam=h["lam"]))
    return dict(method="kelley" if box is None else "box", calls=eng.calls - c0, bound=r["z"], mu=r["mu"], rows=rows, lam=r["lam"])


def prox(eng, center=0.0, t0=1.0, kappa=0.1, tol=1e-9, maxit=60):
    """Proximal bundle on mu >= 0; the step maximizes the cutting-plane model minus (mu - center)^2 / (2t)."""
    T = eng.T; c0 = eng.calls; cuts = []
    def oracle(mu):
        v, p = eng.lagrangian([], mu)
        if p["name"] not in [q["name"] for q in cuts]:
            cuts.append(p)
        return v
    c = max(0.0, center); Lc = oracle(c); best = Lc; t = t0
    rows = [dict(call=1, mu=c, lagrangian=round(Lc, 4), lower=round(best, 4))]
    for _ in range(maxit):
        model = lambda mu: min(p["c"] + mu * (p["t"] - T) for p in cuts)
        cand = {c} | {max(0.0, c + t * (p["t"] - T)) for p in cuts}
        for a, b in itertools.combinations(cuts, 2):
            if a["t"] != b["t"]:
                m = (b["c"] - a["c"]) / (a["t"] - b["t"])
                if m >= 0:
                    cand.add(m)
        mu_new = max(cand, key=lambda mu: model(mu) - (mu - c) ** 2 / (2 * t))
        pred = model(mu_new) - Lc
        if pred <= tol:
            break
        Lnew = oracle(mu_new); best = max(best, Lnew)
        rows.append(dict(call=len(rows) + 1, mu=round(mu_new, 4), lagrangian=round(Lnew, 4), lower=round(best, 4)))
        if Lnew >= Lc + kappa * pred:
            c, Lc, t = mu_new, Lnew, t * 2
        else:
            t = max(t / 2, 1e-3)
    return dict(method="prox", calls=eng.calls - c0, bound=best, mu=c, rows=rows)


def report(eng):
    c0 = eng.calls
    r = eng.sink_report([])
    return dict(method="report", calls=eng.calls - c0, bound=r["bound"], mu=r["mu"], front=r["front"], hull=r["hull"],
                rows=[dict(call=1, mu=r["mu"], lagrangian=r["bound"], lower=r["bound"])])
