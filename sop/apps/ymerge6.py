"""The leading example of the paper: railroad blocking on a six-yard network with a Y-shaped merge.

Yards A and B feed the merge yard H (60 and 70 miles); H-K is the trunk (200 miles); K splits to C and D (50 and 80
miles).  Four commodities, i -> j with i in {A, B} and j in {C, D}: the i, j, k, l of a quadratic assignment, with the
hubs k = H and l = K (O'Kelly 1987).  Every car runs on the same physical path whatever its blocks; the blocking plan
decides where cars are classified, which blocks exist, and so the handling, the block count and who is left unserved.

Written in the paper's terms (Barnhart, Jin and Vance 2000, constraints (1)-(7); unsplittable commodities):
  Subunits   the commodities AC, AD, BC, BD (one block sequence each, or 'unserved'), and the yards A, B, H, K (one
             set of outbound blocks each, at most its classification tracks: (4), kept inside the yard's own choice).
  E rows     forcing (k, b):   use of block b by commodity k - built(b) <= 0                       (2)
             minimum volume b: min_cars(b) * built(b) - cars on b <= 0                (units of 50 cars; RAS C4)
  H rows     handling at H:    cars classified at H <= HANDLE_CAP_H                   (units of 50 cars; (5))
Costs as in the RAS 2026 rules: $2,500 a block, $1 a car-mile, $200 a car classified at an intermediate yard, an
unserved car $5 a car-mile (Stress Score).  Minimum block 350 cars under 100 miles, 700 from 100 to 500 miles.
"""
import itertools
from ..core import Column, Problem

ARCS = {("A", "H"): 60, ("B", "H"): 70, ("H", "K"): 200, ("K", "C"): 50, ("K", "D"): 80}
DEMAND = {("A", "C"): 400, ("A", "D"): 350, ("B", "C"): 350, ("B", "D"): 400}
TRACKS = {"A": 2, "B": 2, "H": 2, "K": 2}
HANDLE_CAP = {"H": 1200, "K": 600}          # cars classified per cycle
HANDLE = {"H": 150, "K": 400}               # $ per car classified: H a hump yard, K a flat yard
FIXED, PER_MILE, STRANDED = 2500, 1, 5
UNIT = 50


DEPTH = {"A": 60, "B": 70, "H": 0, "K": 200, "C": 250, "D": 280}     # miles from the merge yard H


def dist(a, b):
    """miles along the tree; blocks only run downstream (origin side -> H -> K -> destination side)."""
    if a in "AB":
        return DEPTH[a] + DEPTH[b]
    return DEPTH[b] - DEPTH[a]


def min_cars(b):
    m = dist(*b)
    return 350 if m < 100 else (700 if m <= 500 else 1050)


def sequences(o, d):
    mids = ["H", "K"]
    out = []
    for r in range(3):
        for S in itertools.combinations(mids, r):
            stops = (o,) + S + (d,)
            out.append(tuple(zip(stops, stops[1:])))
    return out


def blocks():
    B = set()
    for k in DEMAND:
        for s in sequences(*k):
            B.update(s)
    return sorted(B)


def build(mult=1.0, tracks=None, cap=None, demand=None, handle=None):
    tracks = tracks or TRACKS; cap = cap or HANDLE_CAP; demand = demand or DEMAND; handle = handle or HANDLE
    cols = []; rows = {}
    B = blocks()
    dem = {k: int(round(v * mult)) for k, v in demand.items()}
    users = {b: [k for k in dem if any(b in s for s in sequences(*k))] for b in B}
    for b in B:
        for k in users[b]:
            rows[f"f:{k[0]}{k[1]}:{b[0]}{b[1]}"] = ("<=", 0)
        rows[f"min:{b[0]}{b[1]}"] = ("<=", 0)
    caps = {f"handle:{y}": c / UNIT for y, c in cap.items()}
    for k, cars in dem.items():
        name = f"{k[0]}{k[1]}"; miles = dist(*k)
        for s in sequences(*k):
            mids = [b[0] for b in s[1:]]
            cost = cars * PER_MILE * miles + sum(handle[m] * cars for m in mids)
            e = [(f"f:{name}:{b[0]}{b[1]}", 1) for b in s] + [(f"min:{b[0]}{b[1]}", -cars / UNIT) for b in s]
            h = tuple((f"handle:{m}", cars / UNIT) for m in mids)
            cols.append(Column(f"k{name}", cost, e=tuple(e), h=h, name=f"{name}:" + "+".join(x + y for x, y in s)))
        cols.append(Column(f"k{name}", STRANDED * cars * miles, e=(), name=f"{name}:unserved"))
    for y in "ABHK":
        out = [b for b in B if b[0] == y]
        for r in range(min(len(out), tracks[y]) + 1):
            for S in itertools.combinations(out, r):
                e = []
                for b in S:
                    e += [(f"f:{k[0]}{k[1]}:{b[0]}{b[1]}", -1) for k in users[b]]
                    e.append((f"min:{b[0]}{b[1]}", min_cars(b) / UNIT))
                cols.append(Column(f"yard {y}", FIXED * len(S), e=tuple(e),
                                   name=f"{y}:" + ("+".join(x + z for x, z in S) or "none")))
    return Problem(f"Blocking, six yards with a Y merge, demand x{mult:g}", cols, rows=rows, caps=caps, writing="path",
                   source="leading example; Barnhart, Jin and Vance (2000) constraints (1)-(7)")
