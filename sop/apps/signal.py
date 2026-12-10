"""Signal offsets on a corridor (synthetic and small).  Cycle C = 10; four intersections choose absolute offsets.
Subunit: an intersection.  Column: an offset (node).  H, E: none with absolute offsets.  Q0: platoon delay between
neighbours, w x cyclic distance between o_j - o_i and the travel time tau_ij.  Written with link offsets instead,
a loop of links would add a closure row to E."""
from ..core import Column, Problem

C = 10
LINKS = [(0, 1, 3, 5), (1, 2, 4, 3), (2, 3, 2, 4), (1, 0, 3, 2)]   # (i, j, travel time, weight)
cyc = lambda a: min(a % C, (-a) % C)


def build():
    cols = [Column(f"I{i}", 0.0, name=f"I{i}@{o}") for i in range(4) for o in range(C)]
    j = {(c.k, int(c.name.split("@")[1])): n for n, c in enumerate(cols)}
    Q0 = {}
    for a, b, tau, w in LINKS:
        for oa in range(C):
            for ob in range(C):
                d = w * cyc(ob - oa - tau)
                if d: key = (j[(f"I{a}", oa)], j[(f"I{b}", ob)]); Q0[key] = Q0.get(key, 0) + d
    return Problem("Signal offsets (synthetic)", cols, Q0=Q0, writing="node", source="synthetic corridor")
