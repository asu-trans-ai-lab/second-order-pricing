"""Synchronized transfers (a NET-QAP-style instance, synthetic and small).  Period T = 10; three lines choose offsets.
Subunit: a line.  Column: an offset o in 0..9 (node).  H, E: none.  Q0: passengers x waiting time at each transfer,
wait = (o_j + tau_j - o_i - tau_i) mod T, a cost of the pair of choices.  Cross terms in Q0 only."""
from ..core import Column, Problem

T = 10
TRANSFERS = [(0, 1, 2, 5, 30), (1, 2, 4, 1, 20), (0, 2, 7, 3, 10)]   # (from line, to line, tau_from, tau_to, passengers)


def build():
    cols = [Column(f"L{i}", 0.0, name=f"L{i}@{o}") for i in range(3) for o in range(T)]
    j = {(c.k, int(c.name.split("@")[1])): n for n, c in enumerate(cols)}
    Q0 = {}
    for a, b, ta, tb, pax in TRANSFERS:
        for oa in range(T):
            for ob in range(T):
                w = (ob + tb - oa - ta) % T
                if w: Q0[(j[(f"L{a}", oa)], j[(f"L{b}", ob)])] = Q0.get((j[(f"L{a}", oa)], j[(f"L{b}", ob)]), 0) + pax * w
    return Problem("Synchronized transfers (synthetic)", cols, Q0=Q0, writing="node", source="synthetic, NET-QAP style")
