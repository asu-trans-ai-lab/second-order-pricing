"""Four-customer VRPTW (Desrosiers et al. 2026, the book's VRPTW example; BPLab ex2_vrptw4).
Subunit: a vehicle (4, identical; each may take the empty route o -> d).  Column: an elementary route that meets the
time windows and the capacity (network nodes: customer, time, load).  H: none.  E: each customer exactly once.
Q0: none.  Expected: z_DW = 65.5, v = 74; cross terms in E.E."""
import csv, os
from ..core import Column, Problem
from . import BPLAB


def load():
    base = os.path.join(BPLAB, "ex2_vrptw4")
    L = {(r["from_node_id"], r["to_node_id"]): (float(r["cost"]), float(r["travel_time"]))
         for r in csv.DictReader(open(os.path.join(base, "link.csv")))}
    N = {r["node_id"]: (float(r["demand"]), float(r["tw_start"]), float(r["tw_end"]))
         for r in csv.DictReader(open(os.path.join(base, "node.csv")))}
    return L, N, 5.0, 4


def routes():
    L, N, cap, K = load(); out = []
    stack = [("o", 0.0, 0.0, 0.0, ("o",))]
    while stack:
        u, t, q, c, p = stack.pop()
        for (a, b), (cost, tt) in L.items():
            if a != u or b in p: continue
            dem, lo, hi = N[b]; t2 = max(t + tt, lo); q2 = q + dem
            if t2 > hi or q2 > cap: continue
            if b == "d": out.append((c + cost, p + ("d",)))
            else: stack.append((b, t2, q2, c + cost, p + (b,)))
    return sorted(out), K


def build():
    R, K = routes(); cols = []
    for k in range(K):
        for c, p in R:
            cust = [v for v in p if v not in ("o", "d")]
            cols.append(Column(f"v{k + 1}", c, e=tuple((f"c{v}", 1) for v in cust), name="-".join(p)))
    custs = sorted({r for c in cols for r, _ in c.e})
    return Problem("VRPTW, four customers", cols, rows={r: ("=", 1) for r in custs}, writing="path",
                   source="Desrosiers et al. (2026), BPLab ex2_vrptw4")
