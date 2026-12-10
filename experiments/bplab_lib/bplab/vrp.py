"""Example 2 and after: set-partitioning branch-and-price on routes (VRPTW). Reference engine: every elementary feasible route
is listed once (time windows, capacity); a pricing call scans the routes the node allows.

Master:  min sum_r c_r lam_r   s.t.  sum_r a_ir lam_r = 1 for every customer i [pi_i],  artificial per customer (cost M).
Lagrangian bound at any pi:  L(pi) = sum_i pi_i + K min(0, min_r (c_r - sum_i a_ir pi_i)),  K = max_vehicles
(the empty route o-d is kept in pricing, so the inner minimum is never positive). Valid for every pi.

A node restricts the pricing domain D by arc sets, as in example 1: ("must", S) the route uses an arc of S,
("never", S) it uses none. With identical vehicles, an arc branch "x_a = 1" means: every route that visits the tail
(or the head) of a must use a."""
import csv
import math
import os

import numpy as np
from scipy.optimize import linprog, minimize

from .instance import _yml

EPS = 1e-6


class VRPInstance:
    def __init__(self, folder):
        self.folder = folder; self.name = os.path.basename(folder.rstrip("/"))
        self.settings = _yml(os.path.join(folder, "settings.yml"))
        self.node = {r["node_id"]: dict(q=float(r["demand"]), a=float(r["tw_start"]), b=float(r["tw_end"]))
                     for r in csv.DictReader(open(os.path.join(folder, "node.csv")))}
        self.arcs = {(r["from_node_id"], r["to_node_id"]): (float(r["cost"]), float(r["travel_time"]))
                     for r in csv.DictReader(open(os.path.join(folder, "link.csv")))}
        self.o, self.d = self.settings["depot"], self.settings["sink"]
        self.Q, self.K = self.settings["capacity"], self.settings["max_vehicles"]
        self.cust = [n for n in self.node if n not in (self.o, self.d)]


class RouteEngine:
    def __init__(self, inst):
        self.inst = inst; out = {}
        for (i, j) in inst.arcs:
            out.setdefault(i, []).append(j)
        self.routes = []
        def dfs(u, time, load, cost, seq):
            for h in out.get(u, []):
                if h in seq:
                    continue
                c, t = inst.arcs[(u, h)]; nd = inst.node[h]
                tt = max(nd["a"], time + t); ll = load + nd["q"]
                if tt > nd["b"] or ll > inst.Q:
                    continue
                if h == inst.d:
                    s = seq + [h]
                    self.routes.append(dict(name="-".join(s), cust=frozenset(s[1:-1]), set=frozenset(zip(s, s[1:])), c=cost + c))
                else:
                    dfs(h, tt, ll, cost + c, seq + [h])
        dfs(inst.o, 0.0, 0.0, 0.0, [inst.o])
        self.calls = 0

    def allowed(self, r, dom):
        for kind, S in dom:
            hit = len(r["set"] & S) > 0
            if kind == "never" and hit:
                return False
            if kind == "must":       # every route that visits a customer at either end of the arc must use the arc
                ends = {n for arc in S for n in arc} - {self.inst.o, self.inst.d}
                if (r["cust"] & ends) and not hit:
                    return False
        return True

    def domain(self, dom):
        return [r for r in self.routes if self.allowed(r, dom)]

    def price(self, dom, pi):
        self.calls += 1
        best, arg = math.inf, None
        for r in self.domain(dom):
            v = r["c"] - sum(pi[i] for i in r["cust"])
            if v < best - 1e-12:
                best, arg = v, r
        return best, arg

    def lagrangian(self, dom, pi):
        v, r = self.price(dom, pi)
        return sum(pi.values()) + self.inst.K * min(0.0, v), r


def rmp(inst, cols, M=1000.0):
    C = inst.cust; n = len(cols)
    c = [r["c"] for r in cols] + [M] * len(C)
    A = np.zeros((len(C), n + len(C)))
    for j, r in enumerate(cols):
        for i, cu in enumerate(C):
            A[i, j] = 1.0 if cu in r["cust"] else 0.0
    A[:, n:] = np.eye(len(C))
    res = linprog(c, A_eq=A, b_eq=np.ones(len(C)), bounds=[(0, None)] * (n + len(C)), method="highs")
    return res.fun, res.x, dict(zip(C, res.eqlin.marginals))


def column_generation(eng, dom, cols, M=1000.0, maxit=200):
    inst = eng.inst
    cols = [r for r in cols if eng.allowed(r, dom) and r["cust"]]
    for it in range(maxit):
        z, x, pi = rmp(inst, cols, M)
        v, r = eng.price(dom, pi)
        if r is None or v >= -1e-9 or not r["cust"]:
            break
        cols.append(r)
    lam = {cols[j]["name"]: x[j] for j in range(len(cols)) if x[j] > 1e-9}
    infeasible = x[len(cols):].sum() > 1e-7
    return dict(z=math.inf if infeasible else z, lam=lam, pi=pi, cols=cols, infeasible=infeasible)


def arc_flows(eng, lam):
    by = {r["name"]: r for r in eng.routes}; x = {}
    for n, v in lam.items():
        for a in by[n]["set"]:
            x[a] = x.get(a, 0.0) + v
    return x


def st_r(eng, dom, pi0, r=3, t0=4.0, kappa=0.1):
    """r pricing calls of proximal steps on pi (free sign), centred at the parent's pi. Returns the best Lagrangian value."""
    C = eng.inst.cust; K = eng.inst.K
    def oracle(u):
        pi = dict(zip(C, u)); v, rr = eng.price(dom, pi)
        if rr is None:
            return math.inf, None
        a = np.array([1.0 if i in rr["cust"] else 0.0 for i in C])
        if v < 0:   # L(u) = sum u + K (c_r - a.u)  ->  const K c_r, slope 1 - K a
            return sum(u) + K * v, (K * rr["c"], 1.0 - K * a)
        return sum(u), (0.0, np.ones(len(C)))
    u = np.array([pi0[i] for i in C], float)
    Lc, cut = oracle(u)
    if cut is None:
        return math.inf
    cuts = [cut]; best = Lc; t = t0; k = len(C)
    for _ in range(r - 1):
        negf = lambda z: -(z[k] - np.sum((z[:k] - u) ** 2) / (2 * t))
        cons = [{"type": "ineq", "fun": (lambda z, c=c, g=g: c + np.dot(g, z[:k]) - z[k])} for c, g in cuts]
        sol = minimize(negf, np.concatenate([u, [Lc]]), constraints=cons, bounds=[(None, None)] * (k + 1), method="SLSQP",
                       options=dict(ftol=1e-12, maxiter=500))
        un = sol.x[:k]; pred = sol.x[k] - Lc
        if pred <= 1e-9:
            break
        Ln, cut = oracle(un); cuts.append(cut); best = max(best, Ln)
        if Ln >= Lc + kappa * pred:
            u, Lc, t = un, Ln, t * 2
        else:
            t = max(t / 2, 1e-4)
    return best


def layers(eng, dom, x):
    """Successor and predecessor of every customer: each customer is visited once, so exactly one of its out-arcs
    (and one of its in-arcs) is used. A layer is kept when the parent's flow on it is fractional."""
    allowed = eng.domain(dom); res = []
    for kind in ("after", "before"):
        for i in eng.inst.cust:
            S = sorted(a for a in eng.inst.arcs if (a[0] == i if kind == "after" else a[1] == i) and any(a in r["set"] for r in allowed))
            if len(S) < 2 or not any(EPS < x.get(a, 0) < 1 - EPS for a in S):
                continue
            res.append((f"{kind} {i}", [(f"{a[0]}{a[1]}", dom + [("must", frozenset([a]))]) for a in S]))
    return res


def estimate(eng, dom, how, pi, pool):
    if how == "first":
        return eng.lagrangian(dom, pi)[0]
    if how == "st3":
        return st_r(eng, dom, pi, 3)
    if how == "exact":
        r = column_generation(eng, dom, pool); pool.extend(c for c in r["cols"] if c not in pool)
        return r["z"]
    raise ValueError(how)


def solve(eng, rule, M=1000.0):
    c0 = eng.calls; pool, UB, best = [], math.inf, None
    heap = [(-math.inf, 0, dict(dom=[], tag="root"))]; cnt = 1
    nodes, dropped, log, root_floor = 0, 0, [], None
    while heap:
        heap.sort(key=lambda h: (h[0], h[1])); key, _, nd = heap.pop(0)
        if key == math.inf or (key > -math.inf and math.ceil(key - 1e-9) >= UB):
            dropped += 1; log.append((nd["tag"], "dropped before solving", round(key, 3))); continue
        nodes += 1
        r = column_generation(eng, nd["dom"], pool, M); pool.extend(c for c in r["cols"] if c not in pool)
        if r["infeasible"]:
            log.append((nd["tag"], "infeasible")); continue
        z = max(r["z"], key)
        if math.ceil(z - 1e-9) >= UB:
            log.append((nd["tag"], "pruned by bound", round(z, 3))); continue
        x = arc_flows(eng, r["lam"]); frac = sorted(a for a, v in x.items() if EPS < v < 1 - EPS)
        if not frac:
            if z < UB:
                UB, best = z, sorted(r["lam"])
            log.append((nd["tag"], "integer", round(z, 3), best)); continue
        pi = r["pi"]; floor = -math.inf
        if rule == "first_arc":
            a = frac[0]; what = f"x{a[0]}{a[1]}"
            kids = [(f"{what}=0", nd["dom"] + [("never", frozenset([a]))], z), (f"{what}=1", nd["dom"] + [("must", frozenset([a]))], z)]
        elif rule in ("first", "st3", "strong"):
            how = {"first": "first", "st3": "st3", "strong": "exact"}[rule]; best_s, choice = -1.0, None
            for a in frac:
                d0 = nd["dom"] + [("never", frozenset([a]))]; d1 = nd["dom"] + [("must", frozenset([a]))]
                e0, e1 = estimate(eng, d0, how, pi, pool), estimate(eng, d1, how, pi, pool)
                g = lambda e: 1e6 if e == math.inf else max(e - z, EPS)
                s = g(e0) * g(e1)
                if s > best_s + 1e-9:
                    best_s, choice = s, (a, d0, d1, e0, e1)
            a, d0, d1, e0, e1 = choice; what = f"x{a[0]}{a[1]}"
            kids = [(f"{what}=0", d0, max(z, e0)), (f"{what}=1", d1, max(z, e1))]
        elif rule in ("layer_st3", "layer_exact"):
            how = rule.split("_")[1]; best_w, choice = -math.inf, None
            for name, ch in layers(eng, nd["dom"], x):
                est = [(cn, cd, estimate(eng, cd, how, pi, pool)) for cn, cd in ch]
                w = min(e for _, _, e in est)
                if w > best_w + 1e-9:
                    best_w, choice = w, (name, est)
            name, est = choice; what = name; floor = best_w
            kids = [(f"{name}: {cn}", cd, max(z, e, floor)) for cn, cd, e in est]
        else:
            raise ValueError(rule)
        if nd["tag"] == "root":
            root_floor = max(z, floor)
        log.append((nd["tag"], "branch on " + what, round(z, 3), round(floor, 3) if floor > -math.inf else None))
        for tag, dom, k in kids:
            heap.append((k, cnt, dict(dom=dom, tag=tag))); cnt += 1
    return dict(rule=rule, nodes=nodes, dropped=dropped, UB=UB, best=best, pricing_calls=eng.calls - c0,
                root_bound_before_children=root_floor, log=log)
