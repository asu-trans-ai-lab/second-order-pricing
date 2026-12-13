"""Section 3.7: the grouped two-level dynamic program on Example 5 (four-yard line), groups by yard.
Rows touched by one group only are internal; rows touched by two or more groups are crossing.
Inner: within group g, a cumulative DP over its subunits on the use of every row it touches; at the end of the group the
internal rows' terms g_i are paid and the state is projected on the crossing rows: a menu M_g(u) = least cost.
Outer: a cumulative DP over the groups on the crossing rows only; at the end the crossing rows' terms are paid.
Checks q against the full cumulative DP (one group) at several rho."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys; sys.path.insert(0, _ROOT)
import numpy as np
from sop.core import dw_lp, row_term
from sop.apps import blocking4
P = blocking4.build(mult=1.0); R = [r[1] for r in P.R]; m = len(R); V = 556000.0
z, lam, mu = dw_lp(P); mu = np.array(mu, float); rs = 2 * (V - z)
GROUPS = [["yard a", "kab", "kac", "kad"], ["yard b", "kbc", "kbd"], ["yard c", "kcd"]]
touch = {k: {i for j in P.by_k[k] for i in P.load[j]} for k in P.subunits}
gtouch = [set().union(*[touch[k] for k in G]) for G in GROUPS]
cross = sorted(i for i in range(m) if sum(i in t for t in gtouch) >= 2)
term = lambda i, s, rho: row_term(s, P.rhs[i], P.sense[i], mu[i], rho)[0]
def menu(G, rho):
    rows = sorted(set().union(*[touch[k] for k in G])); ix = {i: a for a, i in enumerate(rows)}
    st = {tuple([0.0] * len(rows)): 0.0}; built = 0
    for k in G:
        nxt = {}
        for s, c in st.items():
            for j in P.by_k[k]:
                s2 = list(s)
                for i, v in P.load[j].items(): s2[ix[i]] += v
                s2 = tuple(s2); c2 = c + P.cols[j].cost
                if c2 < nxt.get(s2, 1e18): nxt[s2] = c2
        st = nxt; built += len(st)
    M = {}
    for s, c in st.items():
        c2 = c + sum(term(i, s[ix[i]], rho) for i in rows if i not in cross)
        u = tuple(s[ix[i]] if i in ix else 0.0 for i in cross)
        if c2 < M.get(u, 1e18): M[u] = c2
    return M, built
def grouped(rho):
    F = {tuple([0.0] * len(cross)): 0.0}; inner = 0; outer = 0; sizes = []
    for G in GROUPS:
        M, b = menu(G, rho); inner += b; sizes.append(len(M)); nxt = {}
        for s, c in F.items():
            for u, cu in M.items():
                s2 = tuple(a + b2 for a, b2 in zip(s, u))
                if c + cu < nxt.get(s2, 1e18): nxt[s2] = c + cu
        F = nxt; outer += len(F)
    q = min(c + sum(term(i, s[a], rho) for a, i in enumerate(cross)) for s, c in F.items())
    return q, inner, outer, sizes
def full(rho):
    st = {tuple([0.0] * m): 0.0}
    for k in P.subunits:
        nxt = {}
        for s, c in st.items():
            for j in P.by_k[k]:
                s2 = list(s)
                for i, v in P.load[j].items(): s2[i] += v
                s2 = tuple(s2); c2 = c + P.cols[j].cost
                if c2 < nxt.get(s2, 1e18): nxt[s2] = c2
        st = nxt
    return min(c + sum(term(i, s[i], rho) for i in range(m)) for s, c in st.items())
print(f"rows {m}: crossing {len(cross)} ({[R[i] for i in cross]}), internal {m - len(cross)}")
for th in (0.1, 0.5, 1.01):
    q, inner, outer, sizes = grouped(th * rs); qf = full(th * rs)
    print(f"rho = {th:.2f} rho*: grouped q = {q:,.1f}, full q = {qf:,.1f}; inner states {inner:,}, menus {sizes}, outer states {outer:,}, total {inner + outer:,}")
