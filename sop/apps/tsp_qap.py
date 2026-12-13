"""The traveling salesman problem written as a QAP (Koopmans-Beckmann; Lawler 1963), in the model of the paper.
Subunit: a position r = 0..n-1 in the tour.  Column: (position r, city i).  D: one city per position.
E: each city once (0-1 equality rows, the column constraints of the QAP).  Q0: the distance d_ij between the cities
at consecutive positions r and r+1 (cyclic), a pair cost of two choices.  Keeping E hard gives the QAP (the TSP);
penalizing E gives the quadratic semi-assignment problem with pair costs Q0 + rho E'E (Theorem 0)."""
import itertools, math
from sop.core import Column, Problem

CITIES = [(0, 0), (4, 0), (5, 3), (2, 5), (-1, 3)]


def build(cities=CITIES):
    n = len(cities)
    d = {(i, j): round(math.dist(cities[i], cities[j])) for i in range(n) for j in range(n) if i != j}
    cols, idx = [], {}
    for r in range(n):
        for i in range(n):
            idx[(r, i)] = len(cols)
            cols.append(Column(f"pos{r}", 0, e=((f"city{i}", 1),), name=f"pos{r}:city{i}"))
    Q0 = {}
    for r in range(n):
        s = (r + 1) % n
        for i, j in itertools.permutations(range(n), 2):
            Q0[(idx[(r, i)], idx[(s, j)])] = Q0.get((idx[(r, i)], idx[(s, j)]), 0) + d[(i, j)]
    return Problem("TSP as a QAP (5 cities)", cols, rows={f"city{i}": ("=", 1) for i in range(n)}, Q0=Q0,
                   writing="node", source="Koopmans-Beckmann / Lawler (1963): the TSP is a special case of the QAP")
