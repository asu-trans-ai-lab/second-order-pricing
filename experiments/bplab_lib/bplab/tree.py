"""Branch-and-price on the reference engine. Best-first; a child waits in the queue with its key (its estimate when the
rule gives one, else the parent's bound) and is solved by column generation when it comes out.

Rules (what to branch on, and what the children are worth before they are solved):
  book          the book's Example 7.1: x13 + x32 at the root (down in D, up as a row of A), then the first fractional arc
  first         binary on a fractional arc; children estimated by the Lagrangian at the parent's mu (first order); ties go to
                the first arc in order
  st3           binary on a fractional arc; children estimated by 3 proximal steps from the parent's mu (second-order
                price, a valid bound); the product of the two gains picks the arc
  layer_st3     multi-way on a layer (all out-arcs of a node, or all in-arcs, plus "does not pass" when a path can skip
                the node); child estimates as in st3; the layer whose worst child is highest is chosen, and that worst
                child is a valid bound of the node itself (GLB-A)
  layer_report  as layer_st3, but each child is estimated by one labeling pass that keeps every non-dominated label:
                with one resource this is the child's exact LP bound
Costs are integers, so a bound z prunes when ceil(z) >= best solution."""
import math

import numpy as np
from scipy.optimize import minimize

from .master import arc_flows, column_generation

EPS = 1e-6


def st_r(eng, dom, center, r=3, t0=1.0, kappa=0.1):
    """r pricing calls of proximal steps on mu >= 0, centred at the parent's mu. Returns the best Lagrangian value."""
    T = eng.T; cuts = []
    def oracle(mu):
        v, p = eng.lagrangian(dom, mu)
        return v, p
    Lc, p = oracle(center)
    if p is None:
        return math.inf
    cuts.append((p["c"], p["t"] - T)); best = Lc; u = center; t = t0
    for _ in range(r - 1):
        negf = lambda z: -(z[1] - (z[0] - u) ** 2 / (2 * t))
        cons = [{"type": "ineq", "fun": (lambda z, c=c, g=g: c + g * z[0] - z[1])} for c, g in cuts]
        sol = minimize(negf, np.array([u, Lc]), constraints=cons, bounds=[(0, None), (None, None)], method="SLSQP")
        un = max(sol.x[0], 0.0)
        Ln, p = oracle(un); cuts.append((p["c"], p["t"] - T)); best = max(best, Ln)
        if Ln >= Lc + kappa * (sol.x[1] - Lc):
            u, Lc, t = un, Ln, t * 2
        else:
            t = max(t / 2, 1e-3)
    return best


def layers(eng, dom, x):
    """Every layer that splits the parent's fractional solution: (name, [(child name, child domain), ...])."""
    out, inn = {}, {}
    for (i, j) in eng.inst.arcs:
        out.setdefault(i, []).append((i, j)); inn.setdefault(j, []).append((i, j))
    allowed = eng.domain(dom); res = []
    for kind, table in (("out of", out), ("into", inn)):
        for u in sorted(table):
            S = sorted(a for a in table[u] if any(a in p["set"] for p in allowed))
            if len(S) < 2 and not any(not (p["set"] & set(S)) for p in allowed):
                continue
            if not any(EPS < x.get(a, 0) < 1 - EPS for a in S):
                continue
            kids = [(f"{a[0]}{a[1]}", dom + [("must", frozenset([a]))]) for a in S]
            if any(not (p["set"] & set(S)) for p in allowed):
                kids.append((f"not {u}", dom + [("never", frozenset(S))]))
            res.append((f"{kind} {u}", kids))
    return res


def estimate(eng, dom, how, mu):
    if how == "first":
        return eng.lagrangian(dom, mu)[0]
    if how == "st3":
        return st_r(eng, dom, mu, 3)
    if how == "report":
        return eng.sink_report(dom)["bound"]
    raise ValueError(how)


def solve(eng, rule, M=1000.0):
    T = eng.T; c0 = eng.calls
    pool, UB, best = [], math.inf, None
    heap = [(-math.inf, 0, dict(dom=[], rows=[], tag="root", mu=0.0))]; cnt = 1
    nodes, dropped, log, root_floor = 0, 0, [], None
    while heap:
        heap.sort(key=lambda h: (h[0], h[1])); key, _, nd = heap.pop(0)
        if key == math.inf or (key > -math.inf and math.ceil(key - 1e-9) >= UB):
            dropped += 1; log.append((nd["tag"], "dropped before solving", round(key, 3))); continue
        nodes += 1
        r = column_generation(eng, nd["dom"], T, M, pool, nd["rows"])
        for p in r["cols"]:
            if p not in pool:
                pool.append(p)
        if r["infeasible"]:
            log.append((nd["tag"], "infeasible", None)); continue
        z = max(r["z"], key)
        if math.ceil(z - 1e-9) >= UB:
            log.append((nd["tag"], "pruned by bound", round(z, 3))); continue
        x = arc_flows(eng, r["lam"]); frac = sorted(a for a, v in x.items() if EPS < v < 1 - EPS)
        if not frac:
            if z < UB:
                UB, best = z, max(r["lam"], key=r["lam"].get)
            log.append((nd["tag"], "integer", round(z, 3), best)); continue
        mu = r["mu"]; kids, floor, what = [], -math.inf, None
        if rule == "book":
            if not nd["rows"] and nd["tag"] == "root":
                S = frozenset([(1, 3), (3, 2)]); what = "x13+x32"
                kids = [("x13+x32<=0", nd["dom"] + [("never", S)], nd["rows"], z),
                        ("x13+x32>=1 (A)", nd["dom"], nd["rows"] + [(S, 1)], z)]
            else:
                a = frac[0]; what = f"x{a[0]}{a[1]}"
                kids = [(f"{what}=0", nd["dom"] + [("never", frozenset([a]))], nd["rows"], z),
                        (f"{what}=1", nd["dom"] + [("must", frozenset([a]))], nd["rows"], z)]
        elif rule in ("first", "st3"):
            how = rule; best_s, choice = -1.0, None
            for a in frac:
                d0 = nd["dom"] + [("never", frozenset([a]))]; d1 = nd["dom"] + [("must", frozenset([a]))]
                e0, e1 = estimate(eng, d0, how, mu), estimate(eng, d1, how, mu)
                g = lambda e: 1e6 if e == math.inf else max(e - z, EPS)
                s = g(e0) * g(e1)
                if s > best_s + 1e-9:
                    best_s, choice = s, (a, d0, d1, e0, e1)
            a, d0, d1, e0, e1 = choice; what = f"x{a[0]}{a[1]}"
            kids = [(f"{what}=0", d0, nd["rows"], max(z, e0)), (f"{what}=1", d1, nd["rows"], max(z, e1))]
        elif rule in ("layer_st3", "layer_report"):
            how = rule.split("_")[1]; best_w, choice = -math.inf, None
            for name, ch in layers(eng, nd["dom"], x):
                est = [(cn, cd, estimate(eng, cd, how, mu)) for cn, cd in ch]
                w = min(e for _, _, e in est)
                if w > best_w + 1e-9:
                    best_w, choice = w, (name, est)
            name, est = choice; what = name; floor = best_w
            kids = [(f"{name}: {cn}", cd, nd["rows"], max(z, e, floor)) for cn, cd, e in est]
        else:
            raise ValueError(rule)
        if nd["tag"] == "root":
            root_floor = max(z, floor)
        log.append((nd["tag"], "branch on " + what, round(z, 3), round(floor, 3) if floor > -math.inf else None))
        for tag, dom, rows, k in kids:
            heap.append((k, cnt, dict(dom=dom, rows=rows, tag=tag, mu=mu))); cnt += 1
    return dict(rule=rule, nodes=nodes, dropped=dropped, UB=UB, best=best, pricing_calls=eng.calls - c0,
                root_bound_after_floor=root_floor, log=log)
