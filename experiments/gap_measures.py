"""Section 4: the three gap measures (4.1)-(4.3) for every example, the augmented bound q along rho / rho*,
the smallest penalty rho_v, and a check of Lemma 2 (gap closed >= rho / rho* for 0 <= rho <= rho*).
Writes gap_measures.csv (the curves) and prints Table 7."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys, csv
import numpy as np
sys.path.insert(0, _ROOT); sys.path.insert(0, _HERE)
from sop.core import dw_lp, exact, lagrangian, joint_min
from sop.apps import amo, gap, bjv2000, blocking4, snsp_ex1
import transition as TV

GRID = sorted(set([round(0.025 * i, 4) for i in range(41)] + [0.1, 0.5]))

def core_row(name, P):
    z, lam, mu = dw_lp(P); v = exact(P)[0]; L = lagrangian(P, mu)[0]
    return name, z, L, v, (lambda rho: joint_min(P, mu, rho)[0])

def ex2_row():
    res, yE, yU = TV.lp(); z = res.fun
    muE = -yE[2:2 + len(TV.names)]; muG = -yU[0:2]
    v = TV.optimum()[0]; L = TV.joint_min(muE, muG, 0.0)[0]
    return "2", z, L, v, (lambda rho: TV.joint_min(muE, muG, rho)[0])

def ex6_row():
    z, mu = snsp_ex1.lp(); v = snsp_ex1.optimum(); L = snsp_ex1.joint_min(mu, 0.0)[0]
    return "6", z, L, v, (lambda rho: snsp_ex1.joint_min(mu, rho)[0])

def measures(z, v, B):
    return 100 * (v - z) / v, 100 * (v - B) / v, 100 * (B - z) / (v - z)   # (4.1), (4.2), (4.3)

rows = [core_row("1", amo.build()), ex2_row(), core_row("3", gap.build()),
        core_row("4", bjv2000.build(forcing="aggregate")),
        core_row("5, normal demand", blocking4.build(mult=1.0)), core_row("5, double demand", blocking4.build(mult=2.0)),
        ex6_row()]

curves, table = [], []
for name, z, L, v, q in rows:
    assert abs(L - z) <= 1e-6 * max(1, abs(z)), (name, L, z)          # Lagrangian at the LP prices = z
    thr = 2 * (v - z)
    tol = 1e-7 * max(1, abs(v))
    lo, hi = 0.0, thr
    for _ in range(60):
        mid = (lo + hi) / 2
        if q(mid) >= v - tol: hi = mid
        else: lo = mid
    rv = hi
    pts = {}
    for f in GRID:
        B = min(q(f * thr), v)
        G0, Gl, GC = measures(z, v, B)
        pts[f] = (B, Gl, GC)
        curves.append(dict(example=name, frac=f, bound=B, gap_left=Gl, gap_closed=GC))
        assert GC >= 100 * f - 1e-6 or f > 1, (name, f, GC)          # Lemma 2
    assert abs(q(thr) - v) <= tol                                      # Proposition 2(a)
    G0 = 100 * (v - z) / v
    table.append(dict(example=name, v=v, z=z, G0=G0, rho_star=thr, rho_v=rv, share=rv / thr,
                      B10=pts[0.1][0], left10=pts[0.1][1], closed10=pts[0.1][2],
                      B50=pts[0.5][0], left50=pts[0.5][1], closed50=pts[0.5][2]))

with open(_os.path.join(_HERE, "gap_measures.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(curves[0])); w.writeheader(); w.writerows(curves)

print("Lemma 2 holds on every example and every grid point (gap closed >= rho/rho*).")
print(f"{'Ex':18s} {'v':>10s} {'z':>12s} {'G0%':>6s} {'rho*':>10s} {'rho_v':>10s} {'rv/r*':>6s} | "
      f"{'B@10%':>12s} {'left':>6s} {'closed':>7s} | {'B@50%':>12s} {'left':>6s} {'closed':>7s}")
for t in table:
    print(f"{t['example']:18s} {t['v']:10.2f} {t['z']:12.4f} {t['G0']:6.1f} {t['rho_star']:10.4f} {t['rho_v']:10.4f} "
          f"{100*t['share']:5.1f}% | {t['B10']:12.4f} {t['left10']:6.1f} {t['closed10']:6.1f}% | "
          f"{t['B50']:12.4f} {t['left50']:6.1f} {t['closed50']:6.1f}%")
