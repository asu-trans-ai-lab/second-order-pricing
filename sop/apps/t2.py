"""Two vehicles, two passengers (V2, Section 3.3).
Subunit: a vehicle (2).  Column: stay, P1, P2, P1 then P2, P2 then P1.  H: none.  E: each passenger once.  Q0: none.
Arcs O->P1, O->P2, P1->T, P2->T cost 6; P1->P2 costs 8, P2->P1 costs 10.  Expected: v = 20, Delta^2 Q = -4,
one-at-a-time from (P1, P2) at prices worth 12 stops at 24 when rho >= 8; the joint minimum finds 20."""
from ..core import Column, Problem

PLANS = {"stay": (0, ()), "P1": (12, ("P1",)), "P2": (12, ("P2",)), "P1-P2": (20, ("P1", "P2")), "P2-P1": (22, ("P1", "P2"))}


def build():
    cols = [Column(v, c, e=tuple((r, 1) for r in S), name=f"{v}:{p}") for v in ("V1", "V2") for p, (c, S) in PLANS.items()]
    return Problem("Two vehicles, two passengers", cols, rows={"P1": ("=", 1), "P2": ("=", 1)}, writing="path",
                   source="V2 Section 3.3")


def value_of_requests():
    """Q(z) for z in {0,1}^2: the fleet's least cost to serve exactly the requests in z."""
    best = {}
    for a, (ca, Sa) in PLANS.items():
        for b, (cb, Sb) in PLANS.items():
            if set(Sa) & set(Sb): continue
            z = (int("P1" in Sa + Sb), int("P2" in Sa + Sb))
            best[z] = min(best.get(z, 1e9), ca + cb)
    return best
