"""Loading the RAS 2026 release (Li and Zhou 2026, INFORMS RAS Problem Solving Competition) for the ladder.

Everything is read from DATA_DIR (default: ../data/ras2026 next to this package; override with the RAS2026_DIR
environment variable).  Layout expected (as in the release):
    DATA_DIR/repo/datasets/<layer>/node.csv, demand.csv, setting.csv
    DATA_DIR/dist/yard_to_yard_min_distance.csv            (or the same file zipped: .csv.zip)
The yard-to-yard distance table is read once and cached as a NumPy matrix in DATA_DIR/cache/ (about 9 MB).
"""
import csv, io, os, zipfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("RAS2026_DIR") or os.path.normpath(os.path.join(HERE, "..", "..", "..", "data", "ras2026"))

# Regions: longitude x, latitude y of the yard (node.csv).  The first three are the paper's regional cuts.
REGIONS = {
    "SE": ("Southeast", lambda x, y: x > -90 and y <= 37),
    "NE": ("Northeast", lambda x, y: x > -90 and y > 37),
    "CN": ("Central North", lambda x, y: -104 < x <= -90 and y > 37),
    "CS": ("Central South", lambda x, y: -104 < x <= -90 and y <= 37),
    "W": ("West", lambda x, y: x <= -104),
    "EAST": ("East (Southeast + Northeast)", lambda x, y: x > -90),
    "CENTRAL": ("Central (Central North + Central South)", lambda x, y: -104 < x <= -90),
    "EC": ("East and Central", lambda x, y: x > -104),
    "US": ("National", lambda x, y: True),
}
CLASSIFIED = ("Merchandise", "Coal", "Grain")        # may be reclassified at a hub; count against tracks (C2)
DIRECT_ONLY = ("Intermodal", "Automobile")          # one direct block, never humped (problem statement 1.1)


def _num(r, k, default=0.0):
    try:
        return float(r[k])
    except (ValueError, TypeError, KeyError):
        return default


def load_layer(layer="l1"):
    base = os.path.join(DATA_DIR, "repo", "datasets", layer)
    yards = {}
    for r in csv.DictReader(open(os.path.join(base, "node.csv"), encoding="utf-8")):
        if r["node_type"] != "yard":
            continue
        yards[int(r["node_id"])] = dict(
            x=_num(r, "x_coord"), y=_num(r, "y_coord"), name=r.get("name", ""), level=int(_num(r, "yard_level")),
            railroad=r.get("railroad_id", ""), tracks=_num(r, "num_tracks"), cap=_num(r, "handling_capacity"),
            hcost=_num(r, "handling_cost"),
            allowed={s.strip().lower() for s in (r.get("allowed_commodities") or "").split(",") if s.strip()})
    setting = {r["parameter"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(base, "setting.csv"), encoding="utf-8"))}
    demand = [dict(id=int(r["demand_id"]), o=int(r["origin_yard_id"]), d=int(r["dest_yard_id"]),
                   v=float(r["volume"]), t=r["block_type"]) for r in csv.DictReader(open(os.path.join(base, "demand.csv"), encoding="utf-8"))]
    return yards, setting, demand


def distances(yard_ids):
    """dense matrix D[i, j] (miles, inf where the table has no entry) over sorted yard ids; cached."""
    ids = np.array(sorted(yard_ids), dtype=np.int64)
    cache_dir = os.path.join(DATA_DIR, "cache")
    cache = os.path.join(cache_dir, "yard_distance_matrix.npz")
    if os.path.exists(cache):
        z = np.load(cache)
        if np.array_equal(z["ids"], ids):
            return ids, z["D"]
    pos = {int(y): i for i, y in enumerate(ids)}
    D = np.full((len(ids), len(ids)), np.inf, dtype=np.float64)
    np.fill_diagonal(D, 0.0)
    path = os.path.join(DATA_DIR, "dist", "yard_to_yard_min_distance.csv")
    if os.path.exists(path):
        f = open(path, encoding="utf-8")
    else:
        zf = zipfile.ZipFile(path + ".zip")
        f = io.TextIOWrapper(zf.open([n for n in zf.namelist() if n.endswith(".csv")][0]), encoding="utf-8")
    with f:
        rd = csv.reader(f); head = next(rd)
        ia, ib, im = head.index("from_yard_id"), head.index("to_yard_id"), head.index("min_distance_mile")
        for row in rd:
            a, b = pos.get(int(row[ia])), pos.get(int(row[ib]))
            if a is not None and b is not None:
                D[a, b] = float(row[im])
    try:
        os.makedirs(cache_dir, exist_ok=True)
        np.savez_compressed(cache, ids=ids, D=D)
    except OSError:
        pass
    return ids, D


def min_vol(miles, s):
    return s["min_block_vol_short(<100mi)"] if miles < 100 else (
        s["min_block_vol_med(100-500mi)"] if miles <= 500 else s["min_block_vol_long(>500mi)"])
