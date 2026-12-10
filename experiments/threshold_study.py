"""Part Two, the threshold: for each example, at the LP prices, the gap before and after (10% and 50% of rho*),
and the exact smallest penalty rho_v at which q = v, found by bisection; then the violating choice that binds at
rho_v (its priced cost pc and its squared residual), which gives rho_v = 2 (v - pc) / ||r||^2."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys
import numpy as np
sys.path.insert(0, _ROOT)
from sop.core import dw_lp, exact, lagrangian, joint_min, al_value
from sop.apps import amo, gap, bjv2000, blocking4, snsp_ex1

def study(name, P):
    z, lam, mu = dw_lp(P); v, vsel, _ = exact(P); L = lagrangian(P, mu)[0]; thr = 2 * (v - L)
    q = lambda rho: joint_min(P, mu, rho)[0]
    lo, hi = 0.0, thr
    for _ in range(60):
        mid = (lo + hi) / 2
        if q(mid) >= v - 1e-7 * max(1, abs(v)): hi = mid
        else: lo = mid
    rv = hi
    qb, sel, _ = joint_min(P, mu, rv * (1 - 1e-6))       # just below: a violating minimizer
    r = P.residual(sel, mu, rv * (1 - 1e-6)); r2 = float(np.dot(r, r))
    pc = al_value(P, sel, mu, rv * (1 - 1e-6)) - rv * (1 - 1e-6) / 2 * r2
    rows = dict(name=name, z=z, L=L, v=v, gap=v - z, gap_pct=100 * (v - z) / v, thr=thr, rho_v=rv, frac=rv / thr,
                pc=pc, r2=r2, check=2 * (v - pc) / r2 if r2 > 0 else None)
    for f in (0.10, 0.50):
        qq = q(f * thr); rows[f"q{int(f*100)}"] = qq; rows[f"left{int(f*100)}"] = v - qq
        rows[f"left_pct{int(f*100)}"] = 100 * (v - qq) / v; rows[f"closed{int(f*100)}"] = 100 * (qq - z) / (v - z)
    return rows

def study_c():
    z, mu = snsp_ex1.lp(); v = snsp_ex1.optimum(); L = snsp_ex1.joint_min(mu, 0.0)[0]; thr = 2 * (v - L)
    q = lambda rho: snsp_ex1.joint_min(mu, rho)[0]
    lo, hi = 0.0, thr
    for _ in range(60):
        mid = (lo + hi) / 2
        if q(mid) >= v - 1e-9: hi = mid
        else: lo = mid
    rows = dict(name="C: service network design", z=z, L=L, v=v, gap=v - z, gap_pct=100 * (v - z) / v, thr=thr, rho_v=hi, frac=hi / thr)
    for f in (0.10, 0.50):
        qq = q(f * thr); rows[f"q{int(f*100)}"] = qq; rows[f"left{int(f*100)}"] = v - qq
        rows[f"left_pct{int(f*100)}"] = 100 * (v - qq) / v; rows[f"closed{int(f*100)}"] = 100 * (qq - z) / (v - z)
    return rows

if __name__ == "__main__":
    out = [study("A: time-constrained shortest path", amo.build()), study("GAP c0207", gap.build()),
           study("B: BJV App. B, aggregated", bjv2000.build(forcing="aggregate")),
           study("D: four-yard line 1.0x", blocking4.build(mult=1.0)), study("D: four-yard line 2.0x", blocking4.build(mult=2.0)),
           study_c()]
    for r in out:
        print({k: (round(x, 4) if isinstance(x, float) else x) for k, x in r.items()})
