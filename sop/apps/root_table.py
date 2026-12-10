"""Table 2 of the paper, small instances: root bounds at fixed LP prices.

For each instance: price-only bound z, optimum v, gap, the share of the gap that the
augmented bound closes at 1, 10, 25 and 50% of the threshold rho* = 2(v - L(mu)), and the
smallest tried fraction at which the joint minimizer has r = 0 (a certificate).
Run:  python3 -m sop.apps.root_table      (about one minute)
"""
import numpy as np
from sop.core import dw_lp, exact, lagrangian, joint_min
from sop.apps import amo, vrptw4, amo_pdp, gap, bjv2000, blocking4, hub_h, snsp_ex1

FRACS = (0.01, 0.10, 0.25, 0.50)
TRY = (0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 1.00, 1.01)
EXPECT = {  # instance: (z, v, closed % at FRACS, certificate fraction)
    "A: constrained shortest path": (7, 13, (1, 10, 25, 50), 1.00),
    "VRPTW, four customers": (65.5, 74, (1, 10, 25, 50), 1.00),
    "Pickup and delivery on the network of A": (33, 37, (1, 10, 25, 50), 1.00),
    "Generalized assignment 2x7 (c0207)": (89.5, 91, (1, 10, 25, 50), 1.00),
    "B: BJV Appendix B, connections together": (10, 17, (2, 20, 39, 64), 1.00),
    "D: four-yard line, 1.0x": (513508.2, 556000, (5, 39, 63, 88), 0.75),
    "D: four-yard line, 2.0x": (986842.1, 1194000, (24, 85, 100, 100), 0.25),
    "Hub yard H, flow A->D doubled": (1111562.5, 1210000, (37, 100, 100, 100), 0.25),
}


def row(P):
    z, lam, mu = dw_lp(P); v, sel, _ = exact(P); L = lagrangian(P, mu)[0]; thr = 2 * (v - L)
    closed, cert = {}, None
    for f in TRY:
        q, s, _ = joint_min(P, mu, f * thr)
        closed[f] = 100 * (q - z) / (v - z)
        if cert is None and np.all(np.abs(P.residual(s, mu, f * thr)) < 1e-9):
            cert = f
    return z, v, closed, cert


def main():
    ok = True
    builds = [amo.build(), vrptw4.build(), amo_pdp.build(), gap.build(), bjv2000.build(forcing="aggregate"),
              blocking4.build(mult=1.0), blocking4.build(mult=2.0), hub_h.build(demand={**hub_h.TALK, ("A", "D"): 800})]
    print(f"{'Instance':45s} {'z':>12s} {'v':>10s} {'gap':>7s}  closed at 1/10/25/50% of rho*   certified at")
    for (name, exp), P in zip(EXPECT.items(), builds):
        z, v, closed, cert = row(P)
        shares = [round(closed[f]) for f in FRACS]
        print(f"{name:45s} {z:12,.1f} {v:10,.0f} {100 * (v - z) / v:6.2f}%  {' / '.join(map(str, shares)):22s}   {cert} rho*")
        ok &= abs(z - exp[0]) < 0.1 and abs(v - exp[1]) < 1e-6 and tuple(shares) == exp[2] and cert == exp[3]
    # Example C has its own code (one y per timed arc); see sop/apps/snsp_ex1.py
    z, mu = snsp_ex1.lp(); v = snsp_ex1.optimum(); L = snsp_ex1.joint_min(mu, 0.0)[0]; thr = 2 * (v - L)
    sh, cert = [], None
    for f in TRY:
        q, sel, r = snsp_ex1.joint_min(mu, f * thr)
        if f in FRACS: sh.append(round(100 * (q - z) / (v - z)))
        if cert is None and r == 0: cert = f
    print(f"{'C: service network design, Hewitt-Lehuede Ex. 1':45s} {z:12,.2f} {v:10,.0f} {100 * (v - z) / v:6.2f}%  {' / '.join(map(str, sh)):22s}   {cert} rho*")
    ok &= abs(z - 4.55) < 1e-6 and v == 7 and sh == [64, 100, 100, 100] and cert == 0.05
    print("\nTABLE 2 SMALL ROWS AS IN THE PAPER" if ok else "\nMISMATCH WITH THE PAPER")
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
