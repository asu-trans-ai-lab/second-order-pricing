"""Write the data block of dashboard/index.html from the files the package's experiments write.

    python dashboard/build_dashboard.py

Examples 1 and 2 and the bowl of Figure 4 are computed inside the page; they need no data. The other three panels read:
  Gap measures   experiments/gap_measures.csv, written by experiments/gap_measures.py (Table 11, Figure 11)
  Merged states  Table 12, recomputed here with the dynamic program of experiments/agg_ex5.py (about 5 s), and
                 the value cells of experiments/agg_ex5_value.py, read from its saved output
  Rail regions   experiments/ras_small_AL6.json and ras_small_GA5.json, written by experiments/ras_small.py
                 (Tables 16-17); yard names from the RAS 2026 node file when data/fetch_data.py has run
A file missing under experiments/ is read from experiments/reference/, the copy shipped with the package.
Then run: node dashboard/check_dashboard.js
"""
import csv, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXP = os.path.join(ROOT, "experiments")
REF = os.path.join(EXP, "reference")
sys.path[:0] = [EXP, ROOT]
BEGIN, END = "/*DATA-BEGIN*/", "/*DATA-END*/"
used = []


def source(name):
    for folder in (EXP, REF):
        path = os.path.join(folder, name)
        if os.path.exists(path):
            used.append(os.path.relpath(path, ROOT))
            return path
    raise SystemExit(f"missing {name}: run python experiments/run_all.py")


def gap_measures():
    out = {}
    for r in csv.DictReader(open(source("gap_measures.csv"))):
        out.setdefault(r["example"], []).append([round(float(r["frac"]), 4), round(float(r["bound"]), 4),
                                                 round(float(r["gap_left"]), 4), round(float(r["gap_closed"]), 4)])
    return out


def table12():
    """The five merging rules of Table 12 at rho = 1.01 rho*, by the dynamic program of agg_ex5.py."""
    import numpy as np
    path = os.path.join(EXP, "agg_ex5.py")
    ns = {"__file__": path, "__name__": "dashboard"}
    exec(compile(open(path).read().split('print(f"z =')[0], path, "exec"), ns)
    z, V, rs, run, F, VOL = ns["z"], ns["V"], ns["rs"], ns["run"], ns["F"], ns["VOL"]
    rules = [("No merging", ns["bucket"](1)),
             ("Flow rows exact, volume rows in bands of 32",
              lambda s: tuple(s[F]) + tuple(np.floor(s[VOL] / 32).astype(int))),
             ("All rows in bands of 4", ns["bucket"](4)),
             ("All rows in bands of 8", ns["bucket"](8)),
             ("Flow rows merged whole", ns["keep"](VOL))]
    rows = []
    for name, key in rules:
        qh, built, feas, cost, cert = run(key, 1.01 * rs)
        choice = "certificate" if cert else (f"feasible {cost:,.0f}" if feas else "infeasible")
        rows.append([name, int(built), round(float(qh), 1), round(100 * (qh - z) / (V - z), 1), choice])
    used.append("experiments/agg_ex5.py (run)")
    return {"z": round(float(z), 1), "v": float(V), "rho_star": round(float(rs), 1), "rows": rows}


def value_cells():
    """eps, cells, bound, gap closed at rho = 1.01 rho* and 0.5 rho*, from the saved output of agg_ex5_value.py."""
    out, cur = {}, None
    for line in open(source("agg_ex5_value.txt")):
        m = re.match(r"rho = ([\d.]+) rho\*", line.strip())
        if m:
            cur = m.group(1)
            out[cur] = []
            continue
        m = re.match(r"\s*eps =\s*([\d.]+) gap: states\s*([\d,]+) \| bound ([\d,.]+) \(\s*([\d.]+)%\)", line)
        if m and cur:
            out[cur].append([float(m.group(1)), int(m.group(2).replace(",", "")),
                             float(m.group(3).replace(",", "")), float(m.group(4))])
    return out


def rail():
    names = {}
    node = os.path.join(ROOT, "data", "ras2026", "repo", "datasets", "l1", "node.csv")
    if os.path.exists(node):
        names = {r["node_id"]: r["name"].title().replace("Fr", "FR")
                 for r in csv.DictReader(open(node, encoding="utf-8")) if r["node_type"] == "yard"}
    label = {"AL6": "Alabama and Georgia", "GA5": "Georgia and NE Florida"}
    out = {}
    for key in ("AL6", "GA5"):
        d = json.load(open(source(f"ras_small_{key}.json")))
        tree = [[layer, "; ".join(names.get(y, y) for y in yard.split(",")) if yard != "-" else "-", kids, open_,
                 round(left, 4)] for layer, yard, kids, open_, q, left in d["tree_0.01"]]
        out[key] = {"label": label[key], "v": round(d["v"], 4), "z": round(d["z"], 4),
                    "rho_v_share": round(100 * d["rho_v_share"], 2),
                    "rows": [[r["theta"], round(r["left"], 4), round(r["closed"], 4), r["cert"]] for r in d["rows"]],
                    "tree": tree}
    return out


data = {"gap": gap_measures(), "table12": table12(), "value_cells": value_cells(), "rail": rail()}
data["sources"] = sorted(set(used))
page = os.path.join(HERE, "index.html")
html = open(page, encoding="utf-8").read()
i, j = html.index(BEGIN) + len(BEGIN), html.index(END)
block = "\nconst DATA = " + json.dumps(data, separators=(",", ":")) + ";\n"
open(page, "w", encoding="utf-8").write(html[:i] + block + html[j:])
print(f"dashboard/index.html: data block written, {len(block):,} characters, from {', '.join(data['sources'])}")
