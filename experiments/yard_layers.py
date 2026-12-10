"""Section 5: branching on the yard of interest (fix one subunit's choice, as the Gilmore-Lawler bound fixes one facility)
against branching on the most fractional column, on Examples 3, 4, 5 and 6. Best-first trees; node bound = the master LP
over the restricted pools ('lp'), or that LP plus one joint minimum by Proposition 2(c) once an incumbent exists ('al').
Counts nodes (LPs at nodes) and bound solves (all LPs and joint minima, the scoring of layers included)."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys, heapq, itertools, math
import numpy as np
from scipy.optimize import linprog
sys.path.insert(0, _ROOT)
from sop import core
from sop.apps import bjv2000, blocking4, gap, snsp_ex1

def tree_core(P, rule, nb, limit=5000):
    cnt = itertools.count(); U = math.inf; nodes = solves = 0
    root = {k: list(P.by_k[k]) for k in P.subunits}
    heap = [(-math.inf, next(cnt), root)]
    yards = [k for k in P.subunits if str(k).startswith("yard") or str(k).startswith("m")]
    while heap and nodes < limit:
        bd, _, al = heapq.heappop(heap)
        if bd >= U - 1e-9: break
        z, lam, mu = core.dw_lp(P, al); nodes += 1; solves += 1
        if z is None or z >= U - 1e-9: continue
        pos = {j: x for j, x in lam.items() if x > 1e-9}
        if all(abs(x - 1) < 1e-9 for x in pos.values()):
            sel = tuple(sorted(pos, key=lambda j: P.subunits.index(P.cols[j].k)))
            if P.feasible(sel) and P.objective(sel) < U: U = P.objective(sel)
            continue
        if nb == "al" and U < math.inf:
            rho = core.rho_c1(math.ceil(z - 1e-9), U)
            if rho is None: continue
            q, sel, _ = core.joint_min(P, mu, rho, allowed=al); solves += 1
            if q > U - 1 + 1e-9: continue
            if sel is not None and np.all(np.abs(P.residual(sel, mu, rho)) < 1e-9):
                U = P.objective(sel); continue
        if rule == "col":
            j = max((j for j in pos if pos[j] < 1 - 1e-9), key=lambda j: min(pos[j], 1 - pos[j]))
            k = P.cols[j].k
            a1 = dict(al); a1[k] = [j]; a2 = dict(al); a2[k] = [c for c in al[k] if c != j]
            kids = [a1, a2]
        else:   # the yard (or machine) of interest: one child per column it may take; pick by the Gilmore-Lawler score
            split = [k for k in yards if sum(1 for j in pos if P.cols[j].k == k) >= 2]
            if not split:
                split = [k for k in P.subunits if sum(1 for j in pos if P.cols[j].k == k) >= 2]
            best = None
            for k in split:
                kids_k, score = [], math.inf
                for j in al[k]:
                    a = dict(al); a[k] = [j]; zz = core.dw_lp(P, a)[0]; solves += 1
                    if zz is not None: score = min(score, zz); kids_k.append((zz, a))
                if best is None or score > best[0]: best = (score, kids_k)
            kids = [a for _, a in best[1]]
        for a in kids:
            if all(a[k] for k in P.subunits): heapq.heappush(heap, (z, next(cnt), a))
    return U, nodes, solves

# Example 6: the time-expanded service network design of snsp_ex1, with y continuous in the LP
Q, U20, S, TA = snsp_ex1.Q, snsp_ex1.U, snsp_ex1.S, snsp_ex1.TA
def lp6(allowed, ylb, yub):
    cols = [(k, s) for k in Q for s in allowed[k]]; nx, ny = len(cols), len(TA)
    c = np.r_[np.zeros(nx), np.ones(ny)]
    Aeq = np.zeros((len(Q), nx + ny))
    for j, (k, s) in enumerate(cols): Aeq[list(Q).index(k), j] = 1
    Aub = np.zeros((ny, nx + ny))
    for i, ta in enumerate(TA):
        for j, (k, s) in enumerate(cols):
            if ta in s: Aub[i, j] = Q[k]
        Aub[i, nx + i] = -U20
    r = linprog(c, A_ub=Aub, b_ub=np.zeros(ny), A_eq=Aeq, b_eq=np.ones(len(Q)),
                bounds=[(0, 1)] * nx + list(zip(ylb, yub)), method="highs")
    if r.status != 0: return None, None, (None, None)
    return r.fun, r.x[:nx], (cols, r.x[nx:])
def tree6(rule, limit=20000):
    cnt = itertools.count(); Ub = math.inf; nodes = solves = 0
    heap = [(-math.inf, next(cnt), {k: list(S[k]) for k in Q}, [0] * len(TA), [3] * len(TA))]
    while heap and nodes < limit:
        bd, _, al, lb, ub = heapq.heappop(heap)
        if bd >= Ub - 1e-9: break
        z, x, (cols, y) = lp6(al, lb, ub); nodes += 1; solves += 1
        if z is None or z >= Ub - 1e-9: continue
        fx = [j for j in range(len(x)) if 1e-9 < x[j] < 1 - 1e-9]
        fy = [i for i in range(len(y)) if abs(y[i] - round(y[i])) > 1e-9]
        if not fx and not fy: Ub = z; continue
        if rule == "col":   # the most fractional variable, x or y
            cand = [(min(x[j], 1 - x[j]), "x", j) for j in fx] + [(min(y[i] % 1, 1 - y[i] % 1), "y", i) for i in fy]
            _, kind, j = max(cand)
            if kind == "y":
                l2, u2 = list(lb), list(ub); u2[j] = math.floor(y[j]); l3, u3 = list(lb), list(ub); l3[j] = math.ceil(y[j])
                kids = [(al, l2, u2), (al, l3, u3)]
            else:
                k, s = cols[j]; a1 = dict(al); a1[k] = [s]; a2 = dict(al); a2[k] = [t for t in al[k] if t != s]
                kids = [(a1, lb, ub), (a2, lb, ub)]
        else:               # the shipment of interest: one child per departure schedule, picked by the Gilmore-Lawler score
            best = None
            for k in Q:
                if len(al[k]) < 2: continue
                kk, score = [], math.inf
                for s in al[k]:
                    a = dict(al); a[k] = [s]; zz = lp6(a, lb, ub)[0]; solves += 1
                    if zz is not None: score = min(score, zz); kk.append((a, lb, ub))
                if best is None or score > best[0]: best = (score, kk)
            if best is None:   # all schedules fixed: branch on y
                i = max(fy, key=lambda i: min(y[i] % 1, 1 - y[i] % 1))
                l2, u2 = list(lb), list(ub); u2[i] = math.floor(y[i]); l3, u3 = list(lb), list(ub); l3[i] = math.ceil(y[i])
                kids = [(al, l2, u2), (al, l3, u3)]
            else: kids = best[1]
        for a, l, u in kids:
            if all(a[k] for k in Q): heapq.heappush(heap, (z, next(cnt), a, l, u))
    return Ub, nodes, solves

if __name__ == "__main__":
    for name, P in [("3 GAP", gap.build()), ("4 BJV aggregated", bjv2000.build(forcing="aggregate")),
                    ("5 normal demand", blocking4.build(1.0)), ("5 double demand", blocking4.build(2.0))]:
        for rule in ("col", "layer"):
            for nb in ("lp", "al"):
                v, n, s = tree_core(P, rule, nb)
                print(f"Ex {name:18s} rule {rule:5s} bound {nb}: v = {v:,.0f}  nodes {n:4d}  bound solves {s:5d}", flush=True)
    for rule in ("col", "layer"):
        v, n, s = tree6(rule)
        print(f"Ex 6 SND             rule {rule:5s} bound lp: v = {v:g}  nodes {n:4d}  bound solves {s:5d}", flush=True)
