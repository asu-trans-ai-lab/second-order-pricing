"""Single-track line, small cluster (the joint minimum of code task T5; Meng and Zhou).
Stations A - X - B; sections A-X and X-B, run time `run` each; X has a siding.  Trains run A->B ('u') or B->A ('d').
Subunit: a train.  Column: a space-time path = (departure delay, dwell at X).  H: section-minutes (capacity 1;
a train holds a section for its run plus a headway) and siding-minutes at X (capacity `siding`).  E: none.
Q0: none.  Cost: delay at arrival.  Cross terms in H'WH: two trains in one section in the same minute."""
from ..core import Column, Problem


def build(ready=None, run=5, headway=1, delays=(0, 2, 4, 6, 8, 10, 12), dwells=(0, 2, 4, 6, 8), siding=2):
    ready = ready or {"u1": 0, "u2": 3, "d1": 1, "d2": 6}
    cols = []
    for tr, t0 in ready.items():
        first, second = (("AX", "XB") if tr[0] == "u" else ("XB", "AX"))
        for dl in delays:
            for dw in dwells:
                t = t0 + dl; h = []
                h += [((first, m), 1) for m in range(t, t + run + headway)]
                t2 = t + run
                h += [(("X", m), 1) for m in range(t2, t2 + dw)]
                t3 = t2 + dw
                h += [((second, m), 1) for m in range(t3, t3 + run + headway)]
                cols.append(Column(tr, float(dl + dw), h=tuple(h), name=f"{tr}:delay{dl}:dwell{dw}"))
    res = {w for c in cols for w, _ in c.h}
    caps = {w: (siding if w[0] == "X" else 1) for w in res}
    return Problem("Single-track line (3 stations, 4 trains)", cols, caps=caps, writing="path", source="code task T5")
