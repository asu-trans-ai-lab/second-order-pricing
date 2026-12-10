"""Lesson 9. At regional scale (paper Section 6.2; Figures 12-13; Tables 16-17).

Question: what does branching on a yard cost, and where does the method stop?
Two five-yard regions of the RAS 2026 network (Li and Zhou 2026, release v2.1), solved two ways: HiGHS on the whole
0-1 program for v, and ours, one LP for the prices and our own search for the joint minimum, then branching on a yard
of interest layer by layer (experiments/ras_small.py with experiments/ras/sop_ras).
Needs the RAS data: the lab runs data/fetch_data.py first if it is missing (about 17 MB from GitHub).
Run: python teaching/labs/lesson09_regional_scale.py
"""
from _lab import check, section, done, run, ROOT  # first: puts the repository on the path
import csv, json, os, re, subprocess, sys

if subprocess.run([sys.executable, os.path.join(ROOT, "data", "fetch_data.py")]).returncode != 0:
    raise SystemExit("RAS 2026 data missing; run python data/fetch_data.py")
names = {r["node_id"]: r["name"].title().replace("Fr", "FR")
         for r in csv.DictReader(open(os.path.join(ROOT, "data", "ras2026", "repo", "datasets", "l1", "node.csv"),
                                      encoding="utf-8")) if r["node_type"] == "yard"}

T16 = {"AL6": ("Alabama and Georgia", (10, 35, 20), 4581195, 4214523, 8.00,
               [(4.05, 49.4), (3.33, 58.4), (2.13, 73.4), (0.13, 98.4)], 51.6, None),
       "GA5": ("Georgia and NE Florida", (12, 42, 19), 4245374, 4178902, 1.57,
               [(0.09, 94.5), (0.0, 100.0), (0.0, 100.0), (0.0, 100.0)], 3.8, 0.1)}
T17 = {"AL6": [("-", 1, 1, 4.05), ("Brosnan", 16, 2, 4.05), ("Boyles; Union City", 32, 1, 1.10), ("FR", 16, 0, 0.0)],
       "GA5": [("-", 1, 1, 0.09), ("Brosnan", 16, 1, 0.04), ("Auburn", 16, 1, 0.04), ("FR", 16, 0, 0.0)]}
LPS = {"AL6": 65, "GA5": 49}

most_nodes = 0
for key, (region, counts, v, z, g0, cols, rv, cert_at) in T16.items():
    section(f"Table 16, {region} ({key}): way 1 for v, way 2 at four penalties")
    out = run("ras_small.py", key)
    head = out.split("\n")[0]
    m = re.search(r"(\d+) commodities, (\d+) sequences, (\d+) blocks", head)
    check("commodities / sequences / blocks", tuple(int(x) for x in m.groups()), counts)
    d = json.load(open(os.path.join(ROOT, "experiments", f"ras_small_{key}.json")))
    check("v (way 1, HiGHS)", d["v"], v, tol=0.5)
    check("z (the master LP)", d["z"], z, tol=0.5)
    check("G0 (4.1), percent", 100 * (d["v"] - d["z"]) / d["v"], g0, tol=0.005)
    for (left, closed), r in zip(cols, d["rows"]):
        th = int(round(100 * r["theta"]))
        check(f"at {th}% of rho*: gap left, percent", r["left"], left, tol=0.005)
        check(f"at {th}% of rho*: gap closed, percent", r["closed"], closed, tol=0.05)
        most_nodes = max(most_nodes, r["nodes"])
    check("rho_v as a share of rho*, percent", 100 * d["rho_v_share"], rv, tol=0.05)
    first = next((r["theta"] for r in d["rows"] if r["cert"]), None)
    check("first of the four penalties with a certificate", first, cert_at)

    section(f"Table 17, {region}: branching on a yard of interest at 1% of rho*")
    for (layer, yard, kids, open_, q, left), (wy, wk, wo, wl) in zip(d["tree_0.01"], T17[key]):
        yname = "; ".join(names.get(y, y) for y in yard.split(",")) if yard != "-" else "-"
        check(f"layer {layer}: yard", yname, wy)
        check(f"layer {layer}: children, open", (kids, open_), (wk, wo))
        check(f"layer {layer}: gap left, percent", left, wl, tol=0.005)
    check("LPs in all", sum(t[2] for t in d["tree_0.01"]), LPS[key])

section("Section 6.2: the size of one joint minimum")
check("search nodes of the largest joint minimum, both regions, four penalties", most_nodes, 219)
print("  Where it explodes: 10 and 12 commodities here against 72 to 151 in the RAS regions and 1,519 in the nation;")
print("  a layer makes 2^n children, 16 here against 8,192 at a Southeast yard with 13 blocks.")
print("  The Southeast run without a solver is experiments/ras_free.py (about 75 s; not part of this lab).")

done("Lesson 9")
