"""Section 4.6: repairing a joint minimizer that misses, by moving the subunits on the missed rows (Example 2).
At rho = 1 the joint minimum misses vehicle 1's time row. Fix vehicle 2, re-choose vehicle 1 with every row hard."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys
sys.path.insert(0, _HERE)
import transition as TV

def feasible_cost(j1, j2):
    a, b = TV.C[j1], TV.C[j2]
    if a["t"] > TV.T or b["t"] > TV.T or (a["S"] & b["S"]) or len(a["S"] | b["S"]) != len(TV.names): return None
    return a["c"] + b["c"] + TV.f((TV.LINK in a["arcs"]) + (TV.LINK in b["arcs"]))

res, yE, yU = TV.lp(); muE = -yE[2:2 + len(TV.names)]; muG = -yU[0:2]
for rho in (1.0, 9.0):
    q, j1, j2, rs = TV.joint_min(muE, muG, rho)
    miss = [r for r in rs if r != 0]
    print(f"rho={rho:g}: minimizer V1 {TV.lab(j1)} (t={TV.C[j1]['t']}), V2 {TV.lab(j2)} (t={TV.C[j2]['t']}), q={q:g}, residuals {rs}")
    for fixed, name in ((2, "V2 fixed, V1 moves"), (1, "V1 fixed, V2 moves")):
        best = None
        for j in range(TV.n):
            c = feasible_cost(j, j2) if fixed == 2 else feasible_cost(j1, j)
            if c is not None and (best is None or c < best[0]): best = (c, j)
        print(f"   {name}: best feasible plan {best[0] if best else None}" + (f" with {TV.lab(best[1])}" if best else ""))
print("optimum v =", TV.optimum()[0])
