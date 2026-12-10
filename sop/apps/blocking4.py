"""Railroad blocking on the four-yard line of the RAS 2026 data talk (slide 27) and of a lecture on network design
models for rail (Lecture 3, slide 6): yards a, b, c, d on one line, 80, 150 and 120 miles apart.

Model of Barnhart, Jin and Vance (2000), written in the paper's terms:
  Subunits   the six commodities (origin yard, destination yard, cars per 70 days, all Merchandise) and the yards a, b, c.
  Columns    a commodity: one blocking sequence (a chain of blocks from its origin to its destination; C1, C7), or
             'unserved', priced as in the Stress Score; a yard: the set of outbound blocks it builds, at most its
             classification tracks (C2, kept inside the yard's own choice).
  E rows     forcing (k, block):  use of the block by commodity k - built(block) <= 0
             minimum volume (C4):  min_cars(block) * built(block) - cars on the block <= 0     (units of 50 cars)
             handling at b (C3):   cars classified at b <= 1,000                               (units of 50 cars)
             link b-c (C5):        cars of all blocks on link b-c <= 1,500                     (units of 50 cars)
  Q0, H      none: car-miles and handling are linear here.
Costs (the competition's terms; the handling cost is a teaching number within its $90-450 range):
  $2,500 per block built; $1 per car-mile; $200 per car classified at an intermediate yard; an unserved car costs
  $5 per car-mile of its shortest path (Stress Score).
Teaching numbers on the line: yard b has 2 classification tracks and handles 1,000 cars per cycle; link b-c carries
1,500 cars per cycle; minimum block 350 cars under 100 miles, 700 from 100 to 500 miles."""
import itertools
from ..core import Column, Problem

POS = {"a": 0, "b": 80, "c": 230, "d": 350}
DEMAND = {("a", "b"): 100, ("a", "c"): 100, ("a", "d"): 500, ("b", "c"): 150, ("b", "d"): 200, ("c", "d"): 50}
TRACKS = {"a": 3, "b": 2, "c": 1}
HANDLE_CAP_B = 1000
LINK_BC_CAP = 1500
FIXED, PER_MILE, HANDLE, STRANDED = 2500, 1, 200, 5
UNIT = 50                                            # cars per unit in the volume rows


def blocks():
    ys = "abcd"
    return [(ys[i], ys[j]) for i in range(4) for j in range(i + 1, 4)]


def miles(blk):
    return POS[blk[1]] - POS[blk[0]]


def min_cars(blk):
    m = miles(blk)
    return 350 if m < 100 else (700 if m <= 500 else 1050)


def sequences(o, d):
    """every chain of blocks along the line from o to d."""
    ys = "abcd"; i, j = ys.index(o), ys.index(d)
    mids = ys[i + 1:j]
    out = []
    for r in range(len(mids) + 1):
        for S in itertools.combinations(mids, r):
            stops = (o,) + S + (d,)
            out.append(tuple(zip(stops, stops[1:])))
    return out


def build(mult=1.0):
    cols = []; rows = {}
    B = blocks()
    dem = {k: int(round(v * mult)) for k, v in DEMAND.items()}
    users = {b: [k for k in dem if any(b in s for s in sequences(*k))] for b in B}
    for b in B:
        for k in users[b]:
            rows[f"f:{k[0]}{k[1]}:{b[0]}{b[1]}"] = ("<=", 0)          # forcing
        rows[f"min:{b[0]}{b[1]}"] = ("<=", 0)                          # minimum volume (C4)
    rows["handle:b"] = ("<=", HANDLE_CAP_B // UNIT)                   # C3
    rows["link:bc"] = ("<=", LINK_BC_CAP // UNIT)                     # C5
    for k, cars in dem.items():
        name = f"{k[0]}{k[1]}"
        for s in sequences(*k):
            cost = cars * PER_MILE * sum(miles(b) for b in s) + HANDLE * cars * (len(s) - 1)
            e = [(f"f:{name}:{b[0]}{b[1]}", 1) for b in s] + [(f"min:{b[0]}{b[1]}", -cars / UNIT) for b in s]
            if any(b[0] == "b" for b in s[1:]):
                e.append(("handle:b", cars / UNIT))
            if POS[k[0]] <= POS["b"] and POS[k[1]] >= POS["c"]:
                e.append(("link:bc", cars / UNIT))
            cols.append(Column(f"k{name}", cost, e=tuple(e), name=f"{name}:" + "+".join(x + y for x, y in s)))
        cols.append(Column(f"k{name}", STRANDED * cars * (POS[k[1]] - POS[k[0]]), e=(), name=f"{name}:unserved"))
    for y in "abc":
        out = [b for b in B if b[0] == y]
        for r in range(min(len(out), TRACKS[y]) + 1):
            for S in itertools.combinations(out, r):
                e = []
                for b in S:
                    e += [(f"f:{k[0]}{k[1]}:{b[0]}{b[1]}", -1) for k in users[b]]
                    e.append((f"min:{b[0]}{b[1]}", min_cars(b) / UNIT))
                cols.append(Column(f"yard {y}", FIXED * len(S), e=tuple(e),
                                   name=f"{y}:" + ("+".join(x + z for x, z in S) or "none")))
    return Problem(f"Blocking, four-yard line, demand x{mult:g}", cols, rows=rows, writing="path",
                   source="RAS 2026 data talk, slide 27; Barnhart, Jin and Vance (2000)")
