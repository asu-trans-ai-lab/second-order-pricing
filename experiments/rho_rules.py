"""Section 4.4, Algorithm 1 and Table 7b: raising rho at the LP prices on Examples 1 and 2.
Each joint minimum is exact (enumeration); ties are broken toward the smaller miss |r|^2.
Rules: incumbent rule rho = 2(t - z); doubling rho_{k+1} = 2 rho_k; Newton jump rho_{k+1} = 2(t - pc_k)/|r_k|^2.
Stop when the minimizer has r = 0 (certificate) or when q >= t."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys
sys.path.insert(0, _HERE)
import transition as TV

# Example 1 (Table 1): nine paths (cost, time), limit 14, LP price mu* = 2, z = 7, v = 13
PATHS = {"1-2-4-6": (3, 18), "a": (5, 15), "c": (13, 13), "1-2-4-5-6": (14, 14), "b": (15, 10),
         "1-3-4-6": (16, 17), "1-3-2-4-5-6": (24, 9), "1-3-5-6": (24, 8), "1-3-4-5-6": (27, 13)}
MU, T = 2.0, 14

def ex1_joint(rho):
    best = None
    for name, (c, t) in PATHS.items():
        for s in range(0, 30):                       # integer slack s >= 0, r = t + s - 14
            r = t + s - T
            val = c + MU * r + rho / 2 * r * r
            key = (round(val, 9), r * r)
            if best is None or key < best[0]:
                best = (key, name, c + MU * r, r * r, val)
    _, name, pc, rr, q = best
    return name, pc, rr, q

res, yE, yU = TV.lp(); muE = -yE[2:2 + len(TV.names)]; muG = -yU[0:2]
def value(j1, j2, rho):
    """TV.value with the slack tie broken toward the smaller miss."""
    a, b = TV.C[j1], TV.C[j2]
    tot = a["c"] + b["c"] + TV.f((TV.LINK in a["arcs"]) + (TV.LINK in b["arcs"])); rs = []
    for i, s_ in enumerate(TV.names):
        r = (s_ in a["S"]) + (s_ in b["S"]) - 1; tot += muE[i] * r + rho / 2 * r * r; rs.append(r)
    for k, col in enumerate((a, b)):
        e = col["t"] - TV.T
        best = min(((round(muG[k] * (e + s) + rho / 2 * (e + s) ** 2, 9), (e + s) ** 2, e + s) for s in range(40)))
        tot += best[0]; rs.append(best[2])
    return tot, rs
def ex2_joint(rho):
    best = None
    for j1 in range(TV.n):
        for j2 in range(TV.n):
            val, rs = value(j1, j2, rho)
            rr = sum(r * r for r in rs)
            key = (round(val, 9), rr)
            if best is None or key < best[0]:
                best = (key, j1, j2, rr, val)
    _, j1, j2, rr, q = best
    return f"V1 {TV.lab(j1)}, V2 {TV.lab(j2)}", q - rho / 2 * rr, rr, q

def run(joint, z, t, rule, rho0=1.0, cap=20):
    rows, rho = [], (2 * (t - z) if rule == "incumbent" else rho0)
    for _ in range(cap):
        name, pc, rr, q = joint(rho)
        stop = "r = 0: certificate" if rr == 0 else ("q >= t" if q >= t - 1e-9 else "")
        nxt = None if stop or rule == "incumbent" else (2 * rho if rule == "doubling" else 2 * (t - pc) / rr)
        rows.append((rho, name, pc, rr, q, stop, nxt))
        if stop or nxt is None: break
        rho = nxt
    return rows

z1 = ex1_joint(0)[3]; z2 = res.fun; v2 = TV.optimum()[0]
print(f"Example 1: z = {z1}, v = 13; Example 2: z = {z2:.4g}, v = {v2:.4g}")
cases = [("Example 1, incumbent 14, t = 13", ex1_joint, z1, 13.0), ("Example 2, t = v = 28", ex2_joint, z2, v2),
         ("Example 2, incumbent 28, t = 27", ex2_joint, z2, v2 - 1)]
for title, joint, z, t in cases:
    for rule in ("incumbent", "doubling", "newton"):
        rows = run(joint, z, t, rule)
        print(f"\n{title} | {rule}: {len(rows)} joint minima")
        for rho, name, pc, rr, q, stop, nxt in rows:
            print(f"  rho={rho:g}  min={name}  pc={pc:g}  |r|^2={rr:g}  q={q:g}  {stop}  next={'' if nxt is None else f'{nxt:g}'}")
