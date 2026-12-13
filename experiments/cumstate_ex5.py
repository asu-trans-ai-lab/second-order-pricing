"""Section 3.7: the cumulative service state on Example 5 (four-yard line, normal demand), step by step.
Subunits in a fixed order; the state is the use of the 23 linking rows so far; each step adds the chosen column's use and
keeps the least cost per state. Prints, per step, the subunit, its columns, the rows it touches and the states after it."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys; sys.path.insert(0, _ROOT)
from sop.apps import blocking4
P = blocking4.build(mult=1.0); R = [r[1] for r in P.R]; m = len(R)
states, total = {tuple([0.0] * m): 0.0}, 0
for k in P.subunits:
    nxt = {}
    for s, c in states.items():
        for j in P.by_k[k]:
            s2 = list(s)
            for i, v in P.load[j].items(): s2[i] += v
            s2 = tuple(s2); c2 = c + P.cols[j].cost
            if s2 not in nxt or c2 < nxt[s2]: nxt[s2] = c2
    states = nxt; total += len(states)
    rows = sorted({R[i] for j in P.by_k[k] for i in P.load[j]})
    print(f"{k}\t{len(P.by_k[k])} columns\t{len(rows)} rows\t{len(states)} states")
print("total", total + 1, "(with the empty start)")
