import itertools, numpy as np
from sop.apps import blocking4 as B
from sop.core import dw_lp, al_value, lagrangian, joint_min
P = B.build(1.0)
z, lam, mu = dw_lp(P); mu = np.array(mu, float)
v = 556000.0; rho = 2 * (v - z)
print("L", z, "rho*", rho)
L = lagrangian(P, mu)
print("lagrangian", L if not isinstance(L, tuple) else L[0])
q, sel_q, _ = joint_min(P, mu, rho)
print("joint min", q, [P.cols[j].name for j in sel_q])
start = sel_q  # placeholder
# start: Lagrangian minimizer (each subunit its own best column at prices mu)
def own(j): return P.cols[j].cost + sum(mu[i] * w for i, w in P.load[j].items())
start = [min(P.by_k[k], key=own) for k in P.subunits]
print("start", [P.cols[j].name for j in start], "value", al_value(P, start, mu, rho))
def trace(k):
    sel = list(start); cur = al_value(P, sel, mu, rho); log = []
    for _ in range(50):
        improved = False
        for group in itertools.combinations(range(len(P.subunits)), k):
            best = None
            for combo in itertools.product(*[P.by_k[P.subunits[t]] for t in group]):
                trial = sel.copy()
                for t, j in zip(group, combo): trial[t] = j
                val = al_value(P, trial, mu, rho)
                if val < cur - 1e-9 and (best is None or val < best[0]): best = (val, trial, group)
            if best:
                old = [P.cols[sel[t]].name for t in best[2]]; new = [P.cols[best[1][t]].name for t in best[2]]
                log.append((round(cur), round(best[0]), [P.subunits[t] for t in best[2]], old, new))
                sel, cur = best[1], best[0]; improved = True
        if not improved: break
    return cur, sel, log
import sys
for k in [int(a) for a in sys.argv[1:]]:
    cur, sel, log = trace(k)
    print(f"\n== k={k}: stops at {round(cur)}  (q = {round(q)})")
    for l in log: print("  ", l)
    print("   final", [P.cols[j].name for j in sel])
