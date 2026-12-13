"""The example of Barnhart, Jin and Vance (2000), Appendix B (Figure 2, Tables 5-7), written in the paper's model.

Network: node O sends four commodities, to A (2 cars), B (1), C (3) and D (4).  Candidate blocks (arcs of Figure 2):
O-A, O-B, O-C, O-D, A-B, B-C, B-D.  Block-building capacity B(i): O 2, A 1, B 1, C 0, D 0.  Every arc costs 1 per
unit of flow (C_a = 1), so a path costs the commodity's volume times its number of blocks: the number of handlings.
No fixed charge per block and no car-volume limit, as in their example.

Subunits: the four commodities (column: a blocking path, O-A for 1; O-B or O-A-B for 2; O-C, O-B-C or O-A-B-C for 3;
O-D, O-B-D or O-A-B-D for 4) and the yards O, A, B (column: a set of outbound blocks within B(i)).
E rows: the disaggregate forcing constraints (2) of the paper, one per commodity and block: use - built <= 0.
Barnhart, Jin and Vance let a commodity split over paths (f continuous); with no volume limit, every optimum uses one
path per commodity, so 0-1 path columns give the same optimum and the same linear bound.
Their dual ascent reports lower bounds 13 (Theorem 1), 14, 15 and 16, or 17 with the other choice of commodities."""
import itertools
from ..core import Column, Problem

VOLUME = {1: 2, 2: 1, 3: 3, 4: 4}
DEST = {1: "A", 2: "B", 3: "C", 4: "D"}
ARCS = [("O", "A"), ("O", "B"), ("O", "C"), ("O", "D"), ("A", "B"), ("B", "C"), ("B", "D")]
CAP = {"O": 2, "A": 1, "B": 1}


def paths(dest, node="O", seen=("O",)):
    if node == dest:
        return [seen]
    out = []
    for a, b in ARCS:
        if a == node and b not in seen:
            out += paths(dest, b, seen + (b,))
    return out


def _row(forcing, k, a):
    return f"F:{a[0]}{a[1]}" if forcing == "aggregate" else f"f:{k}:{a[0]}{a[1]}"


def build(cap=None, forcing="disaggregate"):
    """forcing = "disaggregate": constraints (2), one row per commodity and block;
    forcing = "aggregate": constraints (2'), one row per block, sum of uses <= |K| * built (|K| = 4)."""
    cap = dict(CAP if cap is None else cap)
    cols, rows = [], {}
    use = {}
    for k, d in DEST.items():
        for p in paths(d):
            arcs = list(zip(p, p[1:]))
            for a in arcs:
                rows[_row(forcing, k, a)] = ("<=", 0)
                use.setdefault(a, set()).add(k)
            cols.append(Column(f"k{k}", VOLUME[k] * len(arcs), e=tuple((_row(forcing, k, a), 1) for a in arcs),
                               name=f"{k}:{''.join(p)}"))
    for y, b in cap.items():
        out = [a for a in ARCS if a[0] == y]
        for r in range(min(b, len(out)) + 1):
            for S in itertools.combinations(out, r):
                if forcing == "aggregate":
                    e = [(_row(forcing, None, a), -len(VOLUME)) for a in S if a in use]
                else:
                    e = [(_row(forcing, k, a), -1) for a in S for k in sorted(use.get(a, ()))]
                cols.append(Column(f"yard {y}", 0, e=tuple(e), name=f"{y}:" + ("+".join(a + c for a, c in S) or "none")))
    return Problem(f"Barnhart-Jin-Vance (2000) Appendix B, {forcing} forcing", cols, rows=rows, writing="path",
                   source="Barnhart, Jin and Vance (2000), Appendix B, Figure 2 and Tables 5-7")
