"""Lagrangian decomposition against the augmented bound, on the examples already in the package.

The decomposition is the one of Tong, Zhou and Miller (2015, TR-B): dualize the rows that couple the subunits, so the
problem splits into one small problem per subunit (a shortest sequence per commodity, a set of blocks within the track
count per yard; a knapsack per machine in GAP).  With the best multipliers it equals z_DW (Guignard and Kim 1987:
the minimum over the intersection of the subproblems' convex hulls).  We report
  LP      the compact linear relaxation (GAP only: assignment + knapsack rows, 0 <= x <= 1)
  LD*     the decomposition with the best multipliers (= z_DW, from the master LP)
  LD-sg   the decomposition as it is run in practice: subgradient, Polyak steps toward v, 300 iterations
  q       the augmented bound at the LP prices, rho = 2(v - LD*) (Proposition 3), one exact joint minimum
  v       the optimum
Run:  python3 -m sop.apps.ld_compare
"""
import numpy as np
from scipy.optimize import linprog
from .. import core
from . import gap, blocking4, bjv2000, snsp_ex1


def subgradient(P, v, iters=300):
    m = len(P.R); mu = np.zeros(m); best = -np.inf; lam = 2.0; still = 0; hit = None
    zdw = core.dw_lp(P)[0]
    for t in range(iters):
        L, arg = core.lagrangian(P, mu)
        if L > best + 1e-9: best, still = L, 0
        else:
            still += 1
            if still >= 20: lam, still = lam / 2, 0
        if hit is None and best >= zdw - 1e-6 * max(1.0, abs(zdw)): hit = t + 1
        n = np.zeros(m)
        for j in arg:
            for i, a in P.load[j].items(): n[i] += a
        g = n - P.rhs
        if g @ g < 1e-12: break
        mu = core.project(P, mu + lam * (v - L) / (g @ g) * g)
    return best, hit


def gap_lp():
    m, n, c, a, b = gap.read()
    A_eq = np.zeros((n, m * n)); A_ub = np.zeros((m, m * n))
    for i in range(m):
        for j in range(n):
            A_eq[j, i * n + j] = 1; A_ub[i, i * n + j] = a[i][j]
    r = linprog(np.ravel(c), A_ub=A_ub, b_ub=b, A_eq=A_eq, b_eq=np.ones(n), bounds=(0, 1), method="highs")
    return r.fun


def row(name, P, lp=None):
    v = core.exact(P)[0]
    zdw, _, mu = core.dw_lp(P)
    sg, hit = subgradient(P, v)
    rho = 2 * (v - zdw) * (1 + 1e-9) + 1e-9
    q, sel, _ = core.joint_min(P, mu, rho)
    cert = bool(np.all(np.abs(P.residual(sel, mu, rho)) < 1e-9))
    return dict(name=name, lp=lp, ld=zdw, sg=sg, hit=hit, q=q, cert=cert, v=v)


def snsp_row():
    z, mu = snsp_ex1.lp(); v = snsp_ex1.optimum(); L = snsp_ex1.joint_min(mu, 0.0)[0]
    q, _, r = snsp_ex1.joint_min(mu, 2 * (v - L))
    return dict(name="Hewitt-Lehuede SNSP Ex.1", lp=z, ld=L, sg=None, hit=None, q=q, cert=(r == 0), v=v)


def rows():
    out = [row("GAP 2x7 (c0207)", gap.build(), lp=gap_lp()),
           row("Four-yard line, demand 1.0x", blocking4.build(1.0)),
           row("Four-yard line, demand 2.0x", blocking4.build(2.0)),
           row("BJV App. B, disaggregate (2)", bjv2000.build()),
           row("BJV App. B, aggregate (2')", bjv2000.build(forcing="aggregate")),
           snsp_row()]
    return out


if __name__ == "__main__":
    f = lambda x: "-" if x is None else (f"{x:,.2f}" if abs(x) < 1000 else f"{x:,.0f}")
    print(f"{'example':32s} {'LP':>12s} {'LD*':>12s} {'LD-sg(300)':>12s} {'iters':>6s} {'q (aug.)':>12s} cert {'v':>12s}  LD gap  closed by q")
    for d in rows():
        gap_ld = 100 * (d["v"] - d["ld"]) / d["v"]
        closed = 100 * (d["q"] - d["ld"]) / (d["v"] - d["ld"]) if d["v"] > d["ld"] + 1e-9 else 100.0
        print(f"{d['name']:32s} {f(d['lp']):>12s} {f(d['ld']):>12s} {f(d['sg']):>12s} {str(d['hit'] or '-'):>6s} "
              f"{f(d['q']):>12s} {'yes ' if d['cert'] else 'no  '} {f(d['v']):>12s}  {gap_ld:5.1f}%  {closed:5.1f}%")
