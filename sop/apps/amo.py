"""AMO network (Ahuja, Magnanti and Orlin 1993, Fig. 16.1; Desrosiers et al. 2026, Example 3.2).
Subunit: one (OD 1 -> 6), K = 1.  Column: a path (node).  H: arc occupancy (no capacity).  E: total time <= 14.
Q0: none.  Expected: z_DW = 7, v = 13; cross terms: none between subunits (K = 1), the lift is on the diagonal."""
import csv, os, itertools
import numpy as np
from scipy.optimize import linprog
from ..core import Column, Problem
from . import BPLAB

T = 14


def arcs():
    rows = list(csv.DictReader(open(os.path.join(BPLAB, "ex1_tcspp", "link.csv"))))
    return {(int(r["from_node_id"]), int(r["to_node_id"])): (float(r["cost"]), float(r["travel_time"])) for r in rows}


def paths(A, o=1, d=6):
    out, stack = [], [(o, (o,))]
    while stack:
        u, p = stack.pop()
        if u == d: out.append(p); continue
        for (a, b) in A:
            if a == u and b not in p: stack.append((b, p + (b,)))
    return sorted(out)


def build(limit=T):
    A = arcs(); cols = []
    for p in paths(A):
        e = list(zip(p, p[1:]))
        cols.append(Column("od", sum(A[a][0] for a in e), h=tuple((a, 1) for a in e),
                           e=(("time", sum(A[a][1] for a in e)),), name="-".join(map(str, p))))
    return Problem("AMO network", cols, rows={"time": ("<=", limit)}, writing="path",
                   source="Desrosiers et al. (2026) Ex. 3.2; AMO (1993) Fig. 16.1")


def formulations(limit=T):
    """Section 2.3 on the AMO network: the arc LP on the static network equals z_DW (= 7); the arc LP on the network
    expanded by time (state s = time used so far, at most `limit`) is already the optimum (13)."""
    A = arcs(); nodes = sorted({u for a in A for u in a})
    # static arc-based LP: flow 1 -> 6, time row on the arc flows
    E = list(A); n = len(E)
    Aeq = np.zeros((len(nodes), n))
    for j, (u, w) in enumerate(E): Aeq[nodes.index(u), j] += 1; Aeq[nodes.index(w), j] -= 1
    beq = np.array([1 if v == 1 else (-1 if v == 6 else 0) for v in nodes])
    r1 = linprog([A[a][0] for a in E], A_ub=[[A[a][1] for a in E]], b_ub=[limit], A_eq=Aeq, b_eq=beq,
                 bounds=(0, None), method="highs")
    # expanded: nodes (v, t), t <= limit; arcs ((u, t), (w, t + time)); sink: any (6, t)
    X = [((u, t), (w, t + A[(u, w)][1])) for (u, w) in E for t in range(int(limit) + 1) if t + A[(u, w)][1] <= limit]
    V = sorted({x for a in X for x in a}); vid = {v: i for i, v in enumerate(V)}
    Ae = np.zeros((len(V) + 1, len(X))); be = np.zeros(len(V) + 1)
    for j, (a, b) in enumerate(X):
        Ae[vid[a], j] += 1; Ae[vid[b], j] -= 1
    # source (1, 0) sends 1; every (6, t) may absorb: replace their rows by one aggregated sink row
    keep = [i for i, v in enumerate(V) if v[0] != 6]
    sink = np.zeros(len(X))
    for j, (a, b) in enumerate(X):
        if b[0] == 6: sink[j] = 1
    rows = Ae[keep]; rhs = np.array([1.0 if V[i] == (1, 0) else 0.0 for i in keep])
    r2 = linprog([A[(a[0], b[0])][0] for a, b in X], A_eq=np.vstack([rows, sink]), b_eq=np.r_[rhs, 1.0],
                 bounds=(0, None), method="highs")
    return dict(z_lp_static_arc=float(r1.fun), z_lp_time_expanded_arc=float(r2.fun),
                arcs_static=n, arcs_expanded=len(X))
