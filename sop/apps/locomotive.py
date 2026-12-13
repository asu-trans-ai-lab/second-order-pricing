"""Locomotive assignment (synthetic and small).  Three locomotives cover five trains; train t3 needs two locomotives.
Subunit: a locomotive.  Column: a chain of trains it can pull in time order (a space-time path).  H: none.
E: train t needs b_t locomotives (equality).  Q0: none.  Cross terms in E'E."""
import itertools
from ..core import Column, Problem

TRAINS = {"t1": ("A", 0, "B", 3), "t2": ("B", 4, "A", 7), "t3": ("A", 2, "B", 6), "t4": ("B", 8, "A", 11), "t5": ("A", 8, "B", 12)}
NEED = {"t1": 1, "t2": 1, "t3": 2, "t4": 1, "t5": 1}
DEADHEAD = 3


def chains():
    names = sorted(TRAINS, key=lambda t: TRAINS[t][1]); out = [()]
    def ok(a, b):
        _, _, ea, ta = TRAINS[a]; sb, tb, _, _ = TRAINS[b]
        return tb >= ta + (0 if ea == sb else DEADHEAD)
    for k in range(1, len(names) + 1):
        for S in itertools.combinations(names, k):
            if all(ok(a, b) for a, b in zip(S, S[1:])): out.append(S)
    return out


def build(locos=3, fixed=10.0):
    cols = [Column(f"loco{l}", (fixed if S else 0.0) + sum(TRAINS[t][3] - TRAINS[t][1] for t in S), e=tuple((t, 1) for t in S),
                   name=f"loco{l}:{'-'.join(S) or 'idle'}") for l in range(locos) for S in chains()]
    return Problem("Locomotive assignment (synthetic)", cols, rows={t: ("=", n) for t, n in NEED.items()}, writing="path",
                   source="synthetic")
