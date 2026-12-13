"""Generalized assignment (OR-Library file format; BPLab ex3a_gap2x7 by default).
Subunit: a machine.  Column: a set of jobs within the machine's capacity.  H: none.  E: each job exactly once.
Q0: none.  Expected on ex3a_gap2x7: z_DW = 89.5, v = 91; cross terms in E'E."""
import os
from ..core import Column, Problem
from . import BPLAB


def read(path=os.path.join(BPLAB, "ex3a_gap2x7", "c0207")):
    v = list(map(int, open(path).read().split())); m, n = v[0], v[1]; v = v[2:]
    c = [v[i * n:(i + 1) * n] for i in range(m)]; v = v[m * n:]
    a = [v[i * n:(i + 1) * n] for i in range(m)]; b = v[m * n:m * n + m]
    return m, n, c, a, b


def build(path=None):
    m, n, c, a, b = read(path) if path else read()
    cols = []
    for i in range(m):
        def rec(j, S, w, cost):
            if j == n:
                cols.append(Column(f"m{i}", cost, e=tuple((f"j{x}", 1) for x in S), name=f"m{i}:{'.'.join(map(str, S)) or '-'}"))
                return
            rec(j + 1, S, w, cost)
            if w + a[i][j] <= b[i]: rec(j + 1, S + (j,), w + a[i][j], cost + c[i][j])
        rec(0, (), 0, 0)
    return Problem(f"Generalized assignment {m}x{n}", cols, rows={f"j{x}": ("=", 1) for x in range(n)}, writing="path",
                   source="OR-Library format")
