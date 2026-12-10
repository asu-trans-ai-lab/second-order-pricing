"""Large-scale runs on the RAS 2026 data (Li and Zhou 2026, layer L1, Merchandise), from the regions of Section 6 up to
the national instance, with the time limits stated below. For each region:

  size     car flows, hubs, blocks, block sequences (columns), linking constraints
  root LP  z_LP and the LP prices mu (HiGHS through scipy), seconds
  optimum  HiGHS on the whole 0-1 program, with a time limit: incumbent, dual bound, status, seconds
  bound    the joint minimization at the LP prices at 0.1, 0.5 and 1.01 times rho*, rho* set from the incumbent;
           for each: the value found, HiGHS's dual bound (the valid lower bound when the run stops at its limit),
           misses (linking constraints with r > 0), whether the choice is feasible, status, seconds

The model is that of sop/apps/ras_medium.py (V3 package); FastModel only builds the same matrices sparsely, so that the
national instance fits in memory. The code writes the penalty as (rho/2) r^2, so its rho* is twice the paper's; the
fractions theta = rho / rho* are the same.
Run: python3 -I large_scale_v86.py CODE[,CODE...] MIP_SECONDS JOINT_SECONDS    (writes results/large_scale/<CODE>.json)
"""
import os, sys, json, time, math, collections
if os.environ.get("PYTHONHASHSEED") != "0":      # the model is built from sets of strings: fix the hash seed so the
    os.execve(sys.executable, [sys.executable, "-s", "-P", os.path.abspath(__file__)] + sys.argv[1:],   # column order
              {**os.environ, "PYTHONHASHSEED": "0"})                                                    # repeats
import numpy as np, scipy.sparse as sp

V3 = os.environ.get("SOP_V3", "/home/claude/sop_in/pkg/x/SOP_V3_package/code")
sys.path.insert(0, V3)
from sop.apps import ras_region as R          # noqa: E402
from sop.apps import ras_medium as RM         # noqa: E402

REG = {"SE": ("Southeast", lambda x, y: x > -90 and y <= 37),
       "NE": ("Northeast", lambda x, y: x > -90 and y > 37),
       "CN": ("Central North", lambda x, y: -104 < x <= -90 and y > 37),
       "EAST": ("East (Southeast and Northeast)", lambda x, y: x > -90),
       "EC": ("East and Central", lambda x, y: x > -104),
       "US": ("National", lambda x, y: True)}
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
os.makedirs(OUT, exist_ok=True)

LAST = {}
_milp = RM.milp


def milp_logged(*a, **k):                      # keep HiGHS's dual bound of the last run
    res = _milp(*a, **k)
    LAST["dual"] = float(getattr(res, "mip_dual_bound", np.nan)) if getattr(res, "mip_dual_bound", None) is not None else math.nan
    LAST["status"] = int(res.status)
    return res


RM.milp = milp_logged


class FastModel(RM.Model):
    """the matrices of RM.Model, built from index lists instead of scans, with the row ranges taken sparsely"""
    def __init__(self, inst):
        S, B = inst["seqs"], list(inst["blocks"]); s = inst["setting"]; nodes = inst["nodes"]
        self.inst, self.S, self.B = inst, S, B
        nS, nB = len(S), len(B); self.nS, self.nB, self.n = nS, nB, nS + nB
        bidx = {b: i for i, b in enumerate(B)}
        unit = 0.5 if any(abs(q["v"] - round(q["v"])) > 1e-9 for q in S) else 1.0
        self.unit = unit
        self.c = np.r_[[q["cost"] for q in S], [s["block_fixed_cost"]] * nB]
        self.ks = sorted({q["k"] for q in S}); kr = {k: r for r, k in enumerate(self.ks)}
        self.D = sp.csr_matrix((np.ones(nS), ([kr[q["k"]] for q in S], range(nS))), shape=(len(self.ks), self.n))
        yards = sorted({b[0] for b in B}); yr = {y: r for r, y in enumerate(yards)}
        self.T = sp.csr_matrix((np.ones(nB), ([yr[b[0]] for b in B], [nS + bidx[b] for b in B])), shape=(len(yards), self.n))
        self.tb = np.array([float(nodes[y]["num_tracks"]) for y in yards]); self.yards = yards
        by_block, by_hub = collections.defaultdict(list), collections.defaultdict(list)
        for j, q in enumerate(S):
            for b in q["blocks"]:
                by_block[b].append(j)
            for h in q["stops"][1:-1]:
                by_hub[h].append(j)
        ri, ci, va, rhs, kind = [], [], [], [], []
        m = 0
        for j, q in enumerate(S):                                     # forcing: use of block b by flow j <= built(b)
            for b in q["blocks"]:
                ri += [m, m]; ci += [j, nS + bidx[b]]; va += [1.0, -1.0]; rhs.append(0.0); kind.append(("force", j, b)); m += 1
        for b in B:                                                   # minimum volume of a built block
            for j in by_block.get(b, []):
                ri.append(m); ci.append(j); va.append(-S[j]["v"] / unit)
            ri.append(m); ci.append(nS + bidx[b]); va.append(R.min_vol(inst["blocks"][b], s) / unit)
            rhs.append(0.0); kind.append(("minvol", b)); m += 1
        for h in sorted(by_hub):                                      # cars classified at an intermediate yard
            for j in by_hub[h]:
                ri.append(m); ci.append(j); va.append(S[j]["v"] / unit)
            rhs.append(float(nodes[h]["handling_capacity"]) / unit); kind.append(("handle", h)); m += 1
        self.E = sp.csr_matrix((va, (ri, ci)), shape=(m, self.n))
        self.b, self.kind, self.m = np.array(rhs), kind, m
        self.amin = np.asarray(self.E.minimum(0).sum(1)).ravel() - self.b
        self.amax = np.asarray(self.E.maximum(0).sum(1)).ravel() - self.b


def run(code, t_mip, t_joint):
    name, reg = REG[code]
    rec = dict(code=code, region=name, limits=dict(mip_s=t_mip, joint_s=t_joint))
    t0 = time.time(); inst = R.build_mip(1.0, region=reg); M = FastModel(inst)
    rec["size"] = dict(flows=len(M.ks), hubs=len(inst["hubs"]), blocks=M.nB, sequences=M.nS, linking=M.m,
                       build_s=round(time.time() - t0, 1))
    print(code, rec["size"], flush=True)
    t = time.time(); z, x, mu = M.lp(); rec["lp"] = dict(z=z, sec=round(time.time() - t, 1))
    L, _ = M.lagrangian(mu); rec["lp"]["L"] = L
    print(code, "z_LP", round(z, 1), rec["lp"]["sec"], "s", flush=True)
    t = time.time(); v, xv, _ = M.exact(time_limit=t_mip)
    rec["mip"] = dict(incumbent=v, dual=LAST.get("dual"), status=LAST.get("status"), sec=round(time.time() - t, 1))
    print(code, "MIP", rec["mip"], flush=True)
    json.dump(rec, open(os.path.join(OUT, f"{code}.json"), "w"), indent=1, default=float)
    if not np.isfinite(v):
        return rec
    rstar = 2 * (v - L)
    rec["joint"] = []
    for th in (1.01, 0.5, 0.1):
        J = M.joint_min(mu, th * rstar, U=v, time_limit=t_joint)
        d = LAST.get("dual"); st = LAST.get("status")
        lb = J["q"] if st == 0 else d                          # status 0: solved to optimality, value = bound
        rec["joint"].append(dict(theta=th, value=J["q"], dual=d, bound=lb, status=st, sec=round(J["sec"], 1),
                                 misses=J.get("miss"), feasible=J.get("feasible"),
                                 closed_pct=100 * (min(lb, v) - z) / (v - z) if v > z + 1e-9 else 100.0,
                                 certificate=bool(st == 0 and J.get("miss") == 0 and J.get("feasible"))))
        print(code, "joint", rec["joint"][-1], flush=True)
        json.dump(rec, open(os.path.join(OUT, f"{code}.json"), "w"), indent=1, default=float)
    rec["total_s"] = round(time.time() - t0, 1)
    json.dump(rec, open(os.path.join(OUT, f"{code}.json"), "w"), indent=1, default=float)
    return rec


if __name__ == "__main__":
    codes, t_mip, t_joint = sys.argv[1].split(","), float(sys.argv[2]), float(sys.argv[3])
    for c in codes:
        run(c, t_mip, t_joint)
