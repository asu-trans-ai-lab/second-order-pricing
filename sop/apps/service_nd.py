"""Service network design (synthetic and small).  Three services choose to run or not, and if they run, one of two
space-time paths.  Subunit: a service.  Column: off, or a path (time-space arcs).  H: track-time capacity 1 on the
shared arcs.  E: each of three demands needs at least one service on its arc (rows -sum <= -1).  Q0: none.
Cross terms in H'WH (two services on one track-time) and E'E (two services covering one demand)."""
from ..core import Column, Problem

PATHS = {"s1": [(("AB", 0), ("BC", 2)), (("AB", 1), ("BC", 3))],
         "s2": [(("AB", 0), ("BD", 2)), (("AB", 2), ("BD", 4))],
         "s3": [(("BC", 2),), (("BC", 3), ("CD", 5))]}
DEMAND = {"dAB": ("AB",), "dBC": ("BC",), "dBD": ("BD", "CD")}
FIXED = {"s1": 7.0, "s2": 6.0, "s3": 4.0}


def build():
    cols = []
    for s, plist in PATHS.items():
        cols.append(Column(s, 0.0, name=f"{s}:off"))
        for i, p in enumerate(plist):
            e = tuple((d, -1) for d, links in DEMAND.items() if any(a[0] in links for a in p))
            cols.append(Column(s, FIXED[s] + len(p), h=tuple((a, 1) for a in p), e=e, name=f"{s}:path{i}"))
    caps = {a: 1 for p in PATHS.values() for q in p for a in q}
    return Problem("Service network design (synthetic)", cols, rows={d: ("<=", -1) for d in DEMAND}, caps=caps,
                   writing="path", source="synthetic")
