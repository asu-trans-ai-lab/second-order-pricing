"""A regional cut of the INFORMS RAS 2026 benchmark (Li and Zhou 2026, release v2.1, layer L1): the medium rung of the
blocking ladder (paper V2, Section 6.5).

Instance: the Merchandise demand records whose origin and destination yards both lie in one region (default: the
Southeast, x > -90 and y <= 37 in the node file's coordinates).  A commodity is served on one blocking sequence (rule C7):
direct, or through one intermediate yard of level 1 or 2 (hump complex or major flat) whose detour is within the
circuity limit 1.3 (rule C6) - the released sample plan reclassifies at most once.  Or it is left unserved at the Stress
Score price, $5 per car-mile of its shortest distance.
Costs and rules from setting.csv and node.csv: $2,500 per block; $1 per car-mile (yard-to-yard minimum distance);
the handling cost of the intermediate yard per car; $100 per car for each change of railroad along the sequence;
minimum block volume 350 / 700 / 1,050 cars by block length (C4); outbound blocks <= num_tracks (C2); cars classified
<= handling_capacity (C3).  Link capacity (C5, kept loose in the release) and train decisions are not modelled.

build_mip() returns the path-based model of Barnhart, Jin and Vance (2000) with RAS rules (disaggregate forcing rows),
ready for scipy's HiGHS; the LP relaxation of this model equals the linear bound of the paper's column form."""
import csv, os, zipfile, io, math
import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_CANDS = [os.path.join(_HERE, "..", "..", "data", "ras2026"), os.path.join(_HERE, "..", "..", "..", "data", "ras2026")]
ROOT = os.environ.get("RAS2026_DIR") or os.path.normpath(next((c for c in _CANDS if os.path.isdir(c)), _CANDS[0]))


def load(region=lambda x, y: x > -90 and y <= 37, layer="l1", btype="Merchandise"):
    base = os.path.join(ROOT, "repo", "datasets", layer)
    nodes = {r["node_id"]: r for r in csv.DictReader(open(os.path.join(base, "node.csv"))) if r["node_type"] == "yard"}
    sett = {r["parameter"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(base, "setting.csv")))}
    inreg = {y for y, r in nodes.items() if region(float(r["x_coord"]), float(r["y_coord"]))}
    dem = [r for r in csv.DictReader(open(os.path.join(base, "demand.csv")))
           if r["block_type"] == btype and r["origin_yard_id"] in inreg and r["dest_yard_id"] in inreg]
    hubs = {y for y in inreg if nodes[y]["yard_level"] in ("1.0", "2.0")}
    need = {r["origin_yard_id"] for r in dem} | {r["dest_yard_id"] for r in dem} | hubs
    dist = {}
    path = os.path.join(ROOT, "dist", "yard_to_yard_min_distance.csv")
    if os.path.exists(path):
        f = open(path)
    else:  # the package ships the zipped file; read it without unpacking
        z = zipfile.ZipFile(path + ".zip")
        f = io.TextIOWrapper(z.open([n for n in z.namelist() if n.endswith(".csv")][0]), encoding="utf-8")
    with f:
        for r in csv.DictReader(f):
            a, b = r["from_yard_id"], r["to_yard_id"]
            if a in need and b in need:
                dist[(a, b)] = float(r["min_distance_mile"])
    return nodes, sett, dem, hubs, dist


def min_vol(miles, s):
    return s["min_block_vol_short(<100mi)"] if miles < 100 else (
        s["min_block_vol_med(100-500mi)"] if miles <= 500 else s["min_block_vol_long(>500mi)"])


def build_mip(mult=1.0, **kw):
    nodes, s, dem, hubs, dist = load(**kw)
    seqs, blocks = [], {}
    for k, r in enumerate(dem):
        o, d, v = r["origin_yard_id"], r["dest_yard_id"], float(r["volume"]) * mult
        if (o, d) not in dist:
            continue
        sp = dist[(o, d)]
        opts = [(o, d)]
        for h in hubs:
            if h in (o, d) or (o, h) not in dist or (h, d) not in dist:
                continue
            if dist[(o, h)] + dist[(h, d)] <= 1.3 * sp:
                opts.append((o, h, d))
        for st in opts:
            bl = list(zip(st, st[1:]))
            miles = sum(dist[b] for b in bl)
            cost = v * miles + sum(v * float(nodes[h]["handling_cost"]) for h in st[1:-1])
            cost += 100 * v * sum(nodes[a]["railroad_id"] != nodes[b]["railroad_id"] for a, b in bl)
            seqs.append(dict(k=k, stops=st, blocks=bl, cost=cost, v=v))
            for b in bl:
                blocks.setdefault(b, dist[b])
        seqs.append(dict(k=k, stops=("unserved",), blocks=[], cost=s["stress_penalty_M"] * v * sp, v=v))
    return dict(nodes=nodes, setting=s, dem=dem, hubs=hubs, dist=dist, seqs=seqs, blocks=blocks, mult=mult)


def solve(inst, integral=True, forcing="disaggregate", time_limit=600):
    """the path-based model with RAS rules; returns value, x (sequence shares), y (blocks built)."""
    from scipy.optimize import milp, LinearConstraint, Bounds
    import scipy.sparse as sp
    S, B = inst["seqs"], list(inst["blocks"]); s = inst["setting"]; nodes = inst["nodes"]
    nS, nB = len(S), len(B); bidx = {b: i for i, b in enumerate(B)}
    c = np.r_[[q["cost"] for q in S], [s["block_fixed_cost"]] * nB]
    rows, lo, hi = [], [], []
    def add(entries, l, h):
        rows.append(entries); lo.append(l); hi.append(h)
    ks = sorted({q["k"] for q in S})
    for k in ks:                                                       # one sequence per commodity
        add([(j, 1.0) for j, q in enumerate(S) if q["k"] == k], 1, 1)
    if forcing == "disaggregate":                                     # sequence uses block <= block built
        for j, q in enumerate(S):
            for b in q["blocks"]:
                add([(j, 1.0), (nS + bidx[b], -1.0)], -np.inf, 0)
    else:
        for b in B:
            add([(j, 1.0) for j, q in enumerate(S) if b in q["blocks"]] + [(nS + bidx[b], -float(len(ks)))], -np.inf, 0)
    for b in B:                                                       # minimum block volume (C4)
        add([(j, q["v"]) for j, q in enumerate(S) if b in q["blocks"]] + [(nS + bidx[b], -min_vol(inst["blocks"][b], s))], 0, np.inf)
    yards = {b[0] for b in B}
    for y in yards:                                                   # tracks (C2)
        add([(nS + bidx[b], 1.0) for b in B if b[0] == y], -np.inf, float(nodes[y]["num_tracks"]))
    for y in {h for q in S for h in q["stops"][1:-1]}:                # handling capacity (C3)
        add([(j, q["v"]) for j, q in enumerate(S) if y in q["stops"][1:-1]], -np.inf, float(nodes[y]["handling_capacity"]))
    A = sp.lil_matrix((len(rows), nS + nB))
    for i, ent in enumerate(rows):
        for j, a in ent:
            A[i, j] += a
    res = milp(c, constraints=LinearConstraint(A.tocsr(), lo, hi), bounds=Bounds(0, 1),
               integrality=np.ones(nS + nB) if integral else np.zeros(nS + nB), options={"time_limit": time_limit})
    return dict(value=res.fun, status=res.status, x=res.x[:nS] if res.x is not None else None,
                y=res.x[nS:] if res.x is not None else None, rows=len(rows), cols=nS + nB, mip_gap=getattr(res, "mip_gap", None))
