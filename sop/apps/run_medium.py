"""Run the medium rung: three regional cuts of RAS 2026 L1 (Merchandise) at demand 0.5x, 1.0x and 2.0x.

For each case it reports, in one JSON record:
  bounds  the linear bound z, the optimum v, the augmented bound q at 1%, 10%, 25%, 50%, 75%, 100% of the threshold
          rho* = 2(v - L(mu)), with mu the LP row prices; the share of the gap each closes; the seconds of each joint minimum
  tree    nodes and LPs with most-fractional block branching and with layers + GLB-A (both given U = v: proof mode)
  rounds  joint minima needed at the root under four ways of choosing mu and rho (see ROUND_SCHEMES)
Usage:  python3 -m sop.apps.run_medium [region ...]      (writes results/medium_<region>_<mult>.json)
"""
import json, math, os, sys, time
import numpy as np
from . import ras_region as R
from .ras_medium import Model

REGIONS = {
    "SE": ("Southeast", lambda x, y: x > -90 and y <= 37),
    "NE": ("Northeast", lambda x, y: x > -90 and y > 37),
    "CN": ("Central North", lambda x, y: -104 < x <= -90 and y > 37),
}
FRACS = (0.01, 0.1, 0.25, 0.5, 0.75, 1.0)
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "results")


def rounds(M, mu0, U, v, scheme, cap=6):
    """joint minima at the root until the node is closed (q >= U - tol, or a plan with r = 0 and value v)."""
    L0, _ = M.lagrangian(mu0); rstar = 2 * (U - L0)
    mu = mu0.copy(); trace = []
    if scheme == "c1":                      # mu = LP prices, rho = 2(U - L(mu)) at once
        plan = [(mu0, rstar)]
    elif scheme == "ladder":                # mu fixed, rho = 1%, 10%, 25%, 50%, 75%, 100% of the threshold
        plan = [(mu0, f * rstar) for f in FRACS]
    for it in range(cap):
        if scheme in ("c1", "ladder"):
            if it >= len(plan): break
            mu, rho = plan[it]
        elif scheme == "multiplier":        # rho fixed at 10%; mu <- max(0, mu + rho r)  (continuous method of multipliers)
            rho = 0.1 * rstar
        elif scheme == "joint":             # rho doubles from 1%; mu <- max(0, mu + rho r)
            rho = 0.01 * rstar * (2 ** it)
        J = M.joint_min(mu, rho, U=U, time_limit=60)
        print(f"    [{scheme}] it {it} rho {rho:,.0f} q {J['q']:,.0f} misses {J['miss']} {J['sec']:.1f}s", flush=True)
        closed = J["q"] >= U - 1e-6 * abs(U) or (J["feasible"] and abs(J["cost"] - v) < 1e-6 * abs(v) and J["miss"] == 0)
        trace.append(dict(rho=rho, q=J["q"], misses=J["miss"], feasible=J["feasible"], sec=J["sec"], closed=closed))
        if closed: break
        if scheme in ("multiplier", "joint"):
            mu = np.maximum(0.0, mu + rho * J["r"])
    return trace


def run(code, mult):
    name, reg = REGIONS[code]
    t0 = time.time()
    inst = R.build_mip(mult, region=reg); M = Model(inst)
    ks = sorted({q["k"] for q in inst["seqs"]})
    size = dict(commodities=len(ks), cars=sum(inst["seqs"][[q["k"] for q in inst["seqs"]].index(k)]["v"] for k in ks),
                hubs=len(inst["hubs"]), blocks=M.nB, sequences=M.nS, coupling_rows=M.m)
    z, x, mu = M.lp(); L, _ = M.lagrangian(mu); v, xv, tv = M.exact()
    rstar = 2 * (v - L)
    print(f"{name} {mult}x: z {z:,.0f} v {v:,.0f} L {L:,.0f}", flush=True)
    ladder = []
    for f in FRACS:
        J = M.joint_min(mu, f * rstar, U=v, time_limit=300)
        ladder.append(dict(frac=f, rho=f * rstar, q=J["q"], closed_pct=100 * (min(J["q"], v) - z) / (v - z) if v > z else 100.0,
                           misses=J["miss"], certificate=bool(J["miss"] == 0 and J["feasible"]), sec=J["sec"], cuts=J["cuts"]))
    print("  ladder", [round(d["closed_pct"]) for d in ladder], [round(d["sec"],1) for d in ladder], flush=True)
    t_mf = M.tree("mf", U=v, node_limit=20000, time_limit=150); t_gl = M.tree("glba", U=v, node_limit=2000, time_limit=150)
    plan = dict(blocks_built=int(round(xv[M.nS:].sum())),
                served=sum(1 for j in range(M.nS) if xv[j] > 0.5 and M.S[j]["stops"][0] != "unserved"),
                via_hub=sum(1 for j in range(M.nS) if xv[j] > 0.5 and len(M.S[j]["stops"]) == 3))
    rec = dict(region=name, code=code, mult=mult, size=size, z=z, L=L, v=v, gap_pct=100 * (v - z) / z, mip_sec=tv, plan=plan,
               ladder=ladder,
               tree=dict(mf=dict(nodes=t_mf["nodes"], lps=t_mf["lps"], sec=t_mf["sec"], done=t_mf["done"]),
                         glba=dict(nodes=t_gl["nodes"], lps=t_gl["lps"], sec=t_gl["sec"], done=t_gl["done"],
                                   root_layer=str(t_gl["log"][0].get("branch")), root_glba=t_gl["log"][0].get("glba")),
                         augmented=dict(nodes=1, note="root joint minimum at rho* equals v with r = 0")),
               _=print('  trees', t_mf['nodes'], t_gl['nodes'], flush=True),
               rounds={s: rounds(M, mu, v, v, s) for s in ("c1", "ladder", "multiplier", "joint")},
               rounds_U101={s: rounds(M, mu, 1.01 * v, v, s) for s in ("c1", "ladder")},
               total_sec=time.time() - t0)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f"medium_{code}_{mult}.json"), "w") as f:
        json.dump(rec, f, indent=1, default=float)
    return rec


if __name__ == "__main__":
    cases = [a.split(":") for a in sys.argv[1:]] or [("SE", "1.0"), ("SE", "2.0"), ("SE", "0.5"), ("NE", "1.0"), ("CN", "1.0")]
    for code, mult in cases:
        mult = float(mult)
        if True:
            r = run(code, mult)
            print(f"{r['region']} {mult}x: z {r['z']:,.0f} v {r['v']:,.0f} gap {r['gap_pct']:.2f}% | "
                  + " ".join(f"{d['frac']:.0%}:{d['closed_pct']:.0f}%" for d in r["ladder"])
                  + f" | nodes mf {r['tree']['mf']['nodes']} glba {r['tree']['glba']['nodes']} | {r['total_sec']:.0f}s", flush=True)
