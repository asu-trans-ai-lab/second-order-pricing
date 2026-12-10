"""Periodic timetable, one problem in two writings (V2 Table 5).  Three trains on one section with period T = 10,
headway 3 (cyclic), preferred departures (0, 4, 1); cost = cyclic distance from the preferred time (eight_models/zhang.py).
node-based: subunit = an event (a departure), column = a time; E rows forbid pairs of times closer than the headway.
path-based: subunit = a train, column = a periodic path; H = section-minutes mod T, capacity 1.
Expected: the same optimum 2 in both; cross terms in E'E (node) and in H'WH (path)."""
from ..core import Column, Problem

T, HW, PREF = 10, 3, (0, 4, 1)
cyc = lambda a, b: min((a - b) % T, (b - a) % T)


def node_based():
    cols = [Column(f"e{v}", float(cyc(t, p)), name=f"e{v}@{t}") for v, p in enumerate(PREF) for t in range(T)]
    idx = {(c.k, int(c.name.split("@")[1])): j for j, c in enumerate(cols)}
    rows, e = {}, {j: [] for j in range(len(cols))}
    for u in range(len(PREF)):
        for v in range(u + 1, len(PREF)):
            for t in range(T):
                for s in range(T):
                    if cyc(t, s) < HW:
                        r = f"no:{u}@{t},{v}@{s}"; rows[r] = ("<=", 1)
                        e[idx[(f"e{u}", t)]].append((r, 1)); e[idx[(f"e{v}", s)]].append((r, 1))
    cols = [Column(c.k, c.cost, e=tuple(e[j]), name=c.name) for j, c in enumerate(cols)]
    return Problem("Periodic timetable, node-based", cols, rows=rows, writing="node", source="PESP form")


def path_based():
    cols = [Column(f"tr{v}", float(cyc(t, p)), h=tuple((("sec", (t + j) % T), 1) for j in range(HW)), name=f"tr{v}@{t}")
            for v, p in enumerate(PREF) for t in range(T)]
    return Problem("Periodic timetable, path-based", cols, caps={("sec", m): 1 for m in range(T)}, writing="path",
                   source="extended time-space network (Zhang et al. 2019)")
