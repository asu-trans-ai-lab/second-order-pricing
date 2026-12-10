"""Section 4.4, Table 7c: what the size of rho does, on Example 5 (normal demand), at the LP prices.
For each rho: the joint minimum (bound q, gap closed, whether its minimizer meets every row, branch-and-bound nodes,
seconds), and one-subunit-at-a-time exchange (k = 1) from 40 random starts: the share that ends at a plan meeting every
row, the share that ends at the optimum v, and the mean value at the stop."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys, time
sys.path.insert(0, _ROOT)
import numpy as np
from sop.core import dw_lp, joint_min, k_exchange
from sop.apps import blocking4
P = blocking4.build(mult=1.0); V = 556000.0
z, lam, mu = dw_lp(P); mu = np.array(mu, float); rs = 2 * (V - z)
def usage(sel):
    n = np.zeros(len(P.R))
    for j in sel:
        for i, v in P.load[j].items(): n[i] += v
    return n
def feasible(sel): return bool(np.all(usage(sel) <= np.array(P.rhs) + 1e-9))
def cost(sel): return sum(P.cols[j].cost for j in sel)
rng = np.random.default_rng(5)
S = [tuple(int(rng.choice(P.by_k[k])) for k in P.subunits) for _ in range(40)]
print(f"z = {z:,.1f}, v = {V:,.0f}, rho* = {rs:,.1f}")
for th in (0.0, 0.1, 0.25, 0.5, 0.62, 1.0, 2.0, 10.0):
    rho = th * rs
    t0 = time.time(); q, sel, info = joint_min(P, mu, rho, time_limit=300); dt = time.time() - t0
    ok = (feasible(sel) and abs(cost(sel) - q) < 1e-6) if sel else None   # certificate: a plan whose value is its cost, r = 0
    ends = [k_exchange(P, mu, rho, s, k=1) for s in S]
    sels = [e[1] if isinstance(e, tuple) and len(e) > 1 else None for e in ends]
    vals = np.array([e[0] for e in ends])
    feas = [feasible(s) for s in sels if s is not None]
    at_v = [feasible(s) and abs(cost(s) - V) < 1e-6 for s in sels if s is not None]
    print(f"rho/rho*={th:5.2f} rho={rho:12,.1f}  q={q:12,.1f}  closed={100*(q-z)/(V-z):6.1f}%  certificate={ok}  "
          f"nodes={info.get('nodes')}  sec={dt:6.2f} | k=1: ends feasible {100*np.mean(feas):5.1f}%  at v {100*np.mean(at_v):5.1f}%  mean augmented value at stop {np.mean(vals):12,.1f}  best plan cost among feasible stops {min([cost(x) for x in sels if feasible(x)], default=float('nan')):12,.1f}", flush=True)
