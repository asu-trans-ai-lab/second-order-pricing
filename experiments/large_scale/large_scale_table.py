"""The table of the large-scale runs for the live doc (one command): python3 -I large_scale_table.py
Reads results/large_scale/<CODE>.json written by large_scale_v86.py."""
import glob, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
rows = []
ENDED = os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "run_ended.txt"))
WAIT = "not run (the run ended)" if ENDED else "running"
for f in sorted(glob.glob(os.path.join(HERE, "results", "*.json")), key=lambda f: json.load(open(f))["size"]["flows"]):
    d = json.load(open(f)); s = d["size"]
    if "mip" not in d:
        rows.append(f"| {d['region']} | {s['flows']:,} | {s['sequences']:,} | {s['linking']:,} | " + " | ".join([WAIT] * 5) + " |")
        continue
    m = d["mip"]
    gap = 100 * (m["incumbent"] - d["lp"]["z"]) / m["incumbent"]
    j = {x["theta"]: x for x in d.get("joint", [])}
    if m["status"] != 0:      # z_IP unknown: the gap is against the incumbent, and HiGHS's own gap is shown
        mg = 100 * (m["incumbent"] - m["dual"]) / m["incumbent"]
        cellm = lambda th: ("%.1f%% of the gap to the incumbent%s, %.0f s%s" % (j[th]["closed_pct"], ", certificate" if j[th]["certificate"] else "",
                            j[th]["sec"], "" if j[th]["status"] == 0 else ", stopped at the time limit (dual bound)")) if th in j else WAIT
        rows.append(f"| {d['region']} | {s['flows']:,} | {s['sequences']:,} | {s['linking']:,} | {gap:.2f}% (to the incumbent) | "
                    f"stopped at {m['sec']:.0f} s, its gap {mg:.2f}% | {cellm(1.01)} | {cellm(0.5)} | {cellm(0.1)} |")
        continue
    cell = lambda th: ("%.1f%%%s, %.0f s%s" % (j[th]["closed_pct"], ", certificate" if j[th]["certificate"] else "", j[th]["sec"],
                                               "" if j[th]["status"] == 0 else ", stopped at the time limit (dual bound)")) if th in j else "not run yet"
    rows.append(f"| {d['region']} | {s['flows']:,} | {s['sequences']:,} | {s['linking']:,} | {gap:.2f}% | "
                f"{'optimal' if m['status'] == 0 else 'stopped'}, {m['sec']:.1f} s | {cell(1.01)} | {cell(0.5)} | {cell(0.1)} |")
print("| Region | Car flows | Sequences | Linking rows | LP gap (% of z_IP) | HiGHS whole 0-1 | Joint min. at 1.01ρ* | at 0.5ρ* | at 0.1ρ* |")
print("|:--|--:|--:|--:|--:|:--|:--|:--|:--|")
print("\n".join(rows))
