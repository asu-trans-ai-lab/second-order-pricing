"""Transition example (end of Part One): two vehicles, one passenger, one road that costs more when shared.
All four kinds of row on Example A's network (Ahuja, Magnanti and Orlin 1993, Fig. 16.1):
  D  each vehicle chooses one column: a path from 1 to 6 and the passengers it picks up on that path
  E  the passenger P at node 4 is picked up exactly once
  G  each vehicle's own time limit, total time <= 14 (kept as a row, with an integer slack)
  H  the flow on arc (2,4), h = number of vehicles using it; the second vehicle on it adds w (congestion)
Prints the columns, the LP (first-order) bound z with its prices, the optimum v, the augmented bound q_rho(mu*),
the threshold rho* = 2(v - z), the certificate, and entries of K.  Run: python3 transition.py"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import itertools, sys
import numpy as np
from scipy.optimize import linprog
sys.path.insert(0, _ROOT)
from sop.apps import amo

A = amo.arcs(); T = 14
PASS = {"P": 4}                  # one passenger, waiting at node 4
LINK = (2, 4); W = 4             # the shared road and the extra cost when both vehicles use it
VEH = ("V1", "V2")

def columns():
    out = []
    for p in amo.paths(A):
        e = list(zip(p, p[1:])); c = sum(A[a][0] for a in e); t = sum(A[a][1] for a in e)
        on = [k for k, n in PASS.items() if n in p]
        for k in range(len(on) + 1):
            for S in itertools.combinations(on, k):
                out.append(dict(path="-".join(map(str, p)), arcs=set(e), c=c, t=t, S=set(S)))
    return out

C = columns(); n = len(C); names = list(PASS)

def f(h): return W * max(0, h - 1)          # = (W/2) h^2 - (W/2) h at h in {0,1,2}

def lp():
    N = 2 * n + 1
    cost = np.array([C[j]["c"] for _ in VEH for j in range(n)] + [1.0])
    Aeq, beq, Aub, bub = [], [], [], []
    for k in range(2):
        r = np.zeros(N); r[k*n:(k+1)*n] = 1; Aeq.append(r); beq.append(1)          # D
    for s in names:
        r = np.zeros(N)
        for k in range(2):
            for j in range(n):
                if s in C[j]["S"]: r[k*n+j] = 1
        Aeq.append(r); beq.append(1)                                              # E
    for k in range(2):
        r = np.zeros(N)
        for j in range(n): r[k*n+j] = C[j]["t"]
        Aub.append(r); bub.append(T)                                              # G
    r = np.zeros(N)
    for k in range(2):
        for j in range(n):
            if LINK in C[j]["arcs"]: r[k*n+j] = W
    r[-1] = -1; Aub.append(r); bub.append(W)                                      # H: f >= W (h - 1)
    res = linprog(cost, A_ub=np.array(Aub), b_ub=bub, A_eq=np.array(Aeq), b_eq=beq, bounds=(0, None), method="highs")
    yE = res.eqlin.marginals; yU = res.ineqlin.marginals
    return res, yE, yU

def value(j1, j2, muE, muG, rho):
    """augmented value of the pair (V1 takes column j1, V2 takes j2): cost + f(h) + sum over E, G rows of mu r + rho/2 r^2"""
    a, b = C[j1], C[j2]
    tot = a["c"] + b["c"] + f((LINK in a["arcs"]) + (LINK in b["arcs"]))
    rs = []
    for i, s in enumerate(names):                     # E rows: r = coverage - 1
        r = (s in a["S"]) + (s in b["S"]) - 1
        tot += muE[i] * r + rho / 2 * r * r; rs.append(r)
    for k, col in enumerate((a, b)):                 # G rows: r = t + s - 14, best integer slack s >= 0
        e = col["t"] - T
        best = None
        for s in range(0, 40):
            r = e + s; val = muG[k] * r + rho / 2 * r * r
            if best is None or val < best[0] - 1e-12: best = (val, r)
        tot += best[0]; rs.append(best[1])
    return tot, rs

def joint_min(muE, muG, rho):
    best = None
    for j1 in range(n):
        for j2 in range(n):
            v, rs = value(j1, j2, muE, muG, rho)
            if best is None or v < best[0] - 1e-9: best = (v, j1, j2, rs)
    return best

def optimum():
    best = None
    for j1 in range(n):
        for j2 in range(n):
            a, b = C[j1], C[j2]
            if a["t"] > T or b["t"] > T or (a["S"] & b["S"]) or len(a["S"] | b["S"]) != len(names): continue
            val = a["c"] + b["c"] + f((LINK in a["arcs"]) + (LINK in b["arcs"]))
            if best is None or val < best[0]: best = (val, j1, j2)
    return best

def lab(j): return f"{C[j]['path']}" + ("[" + "".join(sorted(C[j]['S'])) + "]" if C[j]['S'] else "[]")

if __name__ == "__main__":
    print(f"columns per vehicle: {n}  (9 paths x the passengers each picks up)")
    res, yE, yU = lp()
    z = res.fun
    muE = -yE[2:4]; muG = -yU[0:2]; u = -yU[2]   # r = Ex - b with term mu r: mu = -(LP marginal)
    print(f"LP (first-order) bound z = {z:g}")
    x = res.x
    for k in range(2):
        mix = [(x[k*n+j], lab(j)) for j in range(n) if x[k*n+j] > 1e-7]
        print(f"  {VEH[k]}: " + ", ".join(f"{w:.3g} x {l}" for w, l in mix))
    print(f"  congestion f = {x[-1]:.3g}; prices: passengers {dict(zip(names, np.round(muE, 4)))}, "
          f"time rows {np.round(muG, 4)}, D rows {np.round(yE[0:2], 4)}, congestion row {u:.4g}")
    v, j1, j2 = optimum()
    print(f"optimum v = {v:g}: V1 {lab(j1)} (cost {C[j1]['c']:g}, time {C[j1]['t']:g}), "
          f"V2 {lab(j2)} (cost {C[j2]['c']:g}, time {C[j2]['t']:g})")
    W0 = W
    print(f"gap v - z = {v - z:g}, {(v - z) / v:.1%} of v; threshold rho* = 2(v - z) = {2 * (v - z):g}")
    # Lagrangian at the LP prices (check that it equals z)
    L = 0.0
    for k in range(2):
        L += min(C[j]["c"] + sum(muE[i] for i, s in enumerate(names) if s in C[j]["S"]) + muG[k] * C[j]["t"]
                 + u * W * (LINK in C[j]["arcs"]) for j in range(n))
    L += -muE.sum() - T * muG.sum() - u * W + (0 if u <= 1 else -np.inf)
    print(f"Lagrangian at the LP prices L(mu*) = {L:g}")
    rstar = 2 * (v - z)
    print("\n  rho   q_rho(mu*)   minimizer (V1 | V2)            residuals (E: P; G: V1, V2)")
    for rho in (0, 2, 4, 8, rstar / 2, rstar, rstar + 0.5):
        q, a, b, rs = joint_min(muE, muG, rho)
        print(f"  {rho:5g} {q:10.4g}   {lab(a):18s}| {lab(b):18s} {rs}")
    # K entries for a few pairs (off-diagonal between V1's column p and V2's column q):
    #   E block: rho * (passengers both pick up);  H block: W * [both use arc (2,4)] (from (W/2) h^2);  G: none
    print("\n  K entries between a V1 column and a V2 column (rho symbolic):")
    pick = lambda path, S: next(j for j in range(n) if C[j]["path"] == path and C[j]["S"] == set(S))
    pairs = [(("1-3-2-4-6", "P"), ("1-3-2-4-6", "P")), (("1-3-2-4-6", "P"), ("1-3-2-4-6", "")),
             (("1-3-2-4-6", "P"), ("1-3-4-6", "P")), (("1-3-2-4-6", "P"), ("1-3-2-5-6", ""))]
    for (p1, s1), (p2, s2) in pairs:
        a, b = pick(p1, s1), pick(p2, s2)
        shared = len(C[a]["S"] & C[b]["S"]); road = int(LINK in C[a]["arcs"] and LINK in C[b]["arcs"])
        print(f"    {lab(a):18s} x {lab(b):18s}: E part {shared} rho, H part {road * W}")
    # time-space form of Example A for Part One: number of states (i, tau), tau <= 14, reachable from (1, 0)
    reach = {(1, 0)}; frontier = [(1, 0)]
    while frontier:
        u, t = frontier.pop()
        for (a, b), (c, tt) in A.items():
            if a == u and t + tt <= T and (b, t + tt) not in reach:
                reach.add((b, int(t + tt))); frontier.append((b, int(t + tt)))
    print(f"\nExample A time-space form: {len(reach)} reachable states (i, tau) with tau <= 14, against 6 nodes")

    # without the shared-road cost
    W_save = W
    globals()["W"] = 0
    v0 = optimum()
    print(f"\nwithout the extra cost on arc (2,4): v = {v0[0]:g} with V1 {lab(v0[1])}, V2 {lab(v0[2])}")
    globals()["W"] = W_save
    # the late pair that sets q below the threshold, and the gap split for the optimum (as in Example A)
    q, a, b, rs = joint_min(muE, muG, 10)
    print(f"at rho = 10: q = {q:g}; its minimizer {lab(a)} | {lab(b)} costs {C[a]['c'] + C[b]['c']:g}, times {C[a]['t']:g}, {C[b]['t']:g}")
