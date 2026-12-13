"""Railroad blocking through one classification yard H: the running example of the RAS 2026 data talk
(slides 6-8, 20-21). Two origins A and B each send cars to D and to E, all Merchandise.

The geography is a teaching choice consistent with the talk: H lies on the main line between the origins and the
destinations, so a direct block A-D runs past H without being handled there ("bypass", slide 8) and has the same length
as the chain A-H, H-D.  Every block is 100 to 500 miles long, so the minimum block (C4) is 700 cars.

Model (the same as sop/apps/blocking4.py, Barnhart, Jin and Vance 2000, in the paper's terms):
  Subunits   the four commodities (one block sequence each, or 'unserved'; C1, C7) and the yards A, B, H (the set of
             outbound blocks each builds, at most its classification tracks; C2).
  E rows     forcing (k, block); minimum volume (C4); cars classified at H <= 2,400 (C3, slide 20).  Units of 50 cars.
Costs (the competition's terms, slide 22): $2,500 per block; $1 per car-mile; $200 per car classified at H (a teaching
number in the $90-450 range); an unserved car costs $5 per car-mile of its shortest path (the Stress Score).
"""
import itertools
from ..core import Column, Problem

MILES = {("A", "H"): 150, ("B", "H"): 150, ("H", "D"): 250, ("H", "E"): 250}
TALK = {("A", "D"): 400, ("A", "E"): 400, ("B", "D"): 400, ("B", "E"): 400}       # slide 7
TRACKS = {"A": 3, "B": 3, "H": 3}                                                  # slide 20: H has 3 tracks
HANDLE_CAP_H = 2400                                                                # slide 20
FIXED, PER_MILE, HANDLE, STRANDED = 2500, 1, 200, 5
UNIT = 50


def miles(blk):
    o, d = blk
    if blk in MILES:
        return MILES[blk]
    return MILES[(o, "H")] + MILES[("H", d)]          # a direct block runs past H on the main line


def min_cars(blk):
    m = miles(blk)
    return 350 if m < 100 else (700 if m <= 500 else 1050)


def sequences(o, d):
    return [((o, d),), ((o, "H"), ("H", d))]


def build(demand=None, mult=1.0):
    dem = {k: int(round(v * mult)) for k, v in (demand or TALK).items()}
    seqs = {k: sequences(*k) for k in dem}
    B = sorted({b for k in dem for s in seqs[k] for b in s})
    users = {b: [k for k in dem if any(b in s for s in seqs[k])] for b in B}
    rows = {}
    for b in B:
        for k in users[b]:
            rows[f"f:{k[0]}{k[1]}:{b[0]}{b[1]}"] = ("<=", 0)
        rows[f"min:{b[0]}{b[1]}"] = ("<=", 0)
    rows["handle:H"] = ("<=", HANDLE_CAP_H // UNIT)
    cols = []
    for k, cars in dem.items():
        name = f"{k[0]}{k[1]}"
        for s in seqs[k]:
            cost = cars * PER_MILE * sum(miles(b) for b in s) + HANDLE * cars * (len(s) - 1)
            e = [(f"f:{name}:{b[0]}{b[1]}", 1) for b in s] + [(f"min:{b[0]}{b[1]}", -cars / UNIT) for b in s]
            if len(s) == 2:
                e.append(("handle:H", cars / UNIT))
            cols.append(Column(f"k{name}", cost, e=tuple(e), name=f"{name}:" + "+".join(x + y for x, y in s)))
        cols.append(Column(f"k{name}", STRANDED * cars * miles(k), e=(), name=f"{name}:unserved"))
    for y in "ABH":
        out = [b for b in B if b[0] == y]
        for r in range(min(len(out), TRACKS[y]) + 1):
            for S in itertools.combinations(out, r):
                e = []
                for b in S:
                    e += [(f"f:{k[0]}{k[1]}:{b[0]}{b[1]}", -1) for k in users[b]]
                    e.append((f"min:{b[0]}{b[1]}", min_cars(b) / UNIT))
                cols.append(Column(f"yard {y}", FIXED * len(S), e=tuple(e),
                                   name=f"{y}:" + ("+".join(x + z for x, z in S) or "none")))
    return Problem(f"Blocking through H, demand {dem}", cols, rows=rows, writing="path",
                   source="RAS 2026 data talk, slides 7, 8, 20, 21")
