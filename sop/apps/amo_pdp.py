"""Pickup and delivery on the AMO network (code task T2; V2 Table 5, Section 6).
Subunit: a vehicle (two, from node 1 to node 6, total time <= 14 kept in the state).  Column: a path with the requests
it serves; a request (p, d) is served when the path visits p and later d, with at most `cap` passengers on board
(the cumulative service state of Mahmoudi and Zhou 2016).  H: none.  E: each request exactly once.  Q0: none.
Each served request adds `fee` to the column's cost (a stop costs time and money); cost = arc costs + fees."""
import itertools
from ..core import Column, Problem
from . import amo

REQUESTS = ((3, 4), (3, 5), (4, 5))     # chosen by search: LP 33, optimum 37 (see sop/run_table.py)


def columns(requests=REQUESTS, vehicles=("V1", "V2"), limit=amo.T, cap=2, fee=0.0):
    """cap and limit may be one number or one per vehicle (heterogeneous fleet)."""
    caps = cap if isinstance(cap, (tuple, list)) else (cap,) * len(vehicles)
    lims = limit if isinstance(limit, (tuple, list)) else (limit,) * len(vehicles)
    cols = []
    for v, cv, lv in zip(vehicles, caps, lims):
        cols += _columns(requests, v, lv, cv, fee)
    return cols


def _columns(requests, vehicle, limit, cap, fee):
    A = amo.arcs(); out = []
    for p in amo.paths(A):
        e = list(zip(p, p[1:])); t = sum(A[a][1] for a in e); c = sum(A[a][0] for a in e)
        if t > limit: continue
        pos = {v: i for i, v in enumerate(p)}
        ok = [r for r, (a, b) in enumerate(requests) if a in pos and b in pos and pos[a] < pos[b]]
        for k in range(len(ok) + 1):
            for S in itertools.combinations(ok, k):
                load = max([sum(1 for r in S if pos[requests[r][0]] <= i < pos[requests[r][1]]) for i in range(len(p))] + [0])
                if load > cap: continue
                out.append((c + fee * len(S), p, S))
    return [Column(vehicle, c, e=tuple((f"r{r}", 1) for r in S),
                   name=f"{vehicle}:{'-'.join(map(str, p))}:{'+'.join('r%d' % r for r in S) or 'empty'}")
            for c, p, S in out]


def build(requests=REQUESTS, cap=2, fee=0.0, limit=amo.T):
    cols = columns(requests, cap=cap, fee=fee, limit=limit)
    return Problem("Pickup and delivery on the AMO network", cols, rows={f"r{r}": ("=", 1) for r in range(len(requests))},
                   writing="path", source="V2 Section 6; code task T2")
