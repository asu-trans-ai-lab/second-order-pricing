"""Table 3 of the paper: the RAS 2026 instances, their size, and the time of the solver and of the joint minimum.

Reads results/ras_ladder_R01_R12.json (the author's run of the RAS ladder package 1.0.1; sizes from
`python3 run_ladder.py --survey`). Rows are sorted by the number of coupling rows.
Run:  python3 -m sop.apps.ras_table        prints the table and checks it against the paper
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORDER = ("R02", "R01", "R03", "R06", "R07", "R04", "R05", "R08", "R12")
NAMES = {"R01": "Southeast, 1.0×", "R02": "Southeast, 0.5×", "R03": "Southeast, 2.0×", "R04": "Northeast, 1.0×",
         "R05": "North Central, 1.0×", "R06": "South Central, 1.0×", "R07": "West, 1.0×",
         "R08": "East (Southeast and Northeast), 1.0×", "R12": "National, 1.0×"}
# what the paper prints: car flows, cars, blocks, coupling rows, solver nodes, solver seconds, joint minimum seconds
EXPECT = {"R01": (72, 68875, 126, 681, 1, 0.2, (3, 2)), "R04": (145, 175115, 764, 3292, 1, 0.3, (72, 28)),
          "R05": (151, 78031, 582, 3399, 3, 11.2, (744, 873)), "R07": (124, 72828, 565, 2423, 1, 0.2, (53, 26)),
          "R08": (332, 355159, 1646, 8229, 1, 8.6, None), "R12": (1519, 1148887, 9202, 69023, None, None, None)}


# Section 6.2, "The data": counted from node.csv and demand.csv of release v2.1, layer L1. The 106,570 directed links
# are counted from link.csv, which is not in this repository (Li and Zhou 2026 release; data talk, November 2026).
DATA_FACTS = {"nodes": 47193, "yards": 1477, "level-1 yards": 21, "level-2 yards": 111, "level-3 yards": 1345,
              "demand records": 2044, "cars": 3123123, "Merchandise records": 1519, "Merchandise cars": 1148887}


def data_facts():
    import csv
    d = os.path.join(ROOT, "data", "ras2026", "repo", "datasets", "l1")
    if not os.path.exists(os.path.join(d, "node.csv")):
        return None
    nodes = list(csv.DictReader(open(os.path.join(d, "node.csv"))))
    yards = [r for r in nodes if r["node_type"] == "yard"]
    lv = lambda k: sum(1 for r in yards if float(r["yard_level"] or 0) == k)
    dem = list(csv.DictReader(open(os.path.join(d, "demand.csv"))))
    mer = [r for r in dem if r["block_type"] == "Merchandise"]
    return {"nodes": len(nodes), "yards": len(yards), "level-1 yards": lv(1), "level-2 yards": lv(2), "level-3 yards": lv(3),
            "demand records": len(dem), "cars": int(sum(float(r["volume"]) for r in dem)),
            "Merchandise records": len(mer), "Merchandise cars": int(sum(float(r["volume"]) for r in mer))}


def rows():
    d = json.load(open(os.path.join(ROOT, "results", "ras_ladder_R01_R12.json")))
    out = []
    for k in ORDER:
        e = d[k]; s = e["size"]
        if "mip" in e:
            n, sec = e["mip"]["nodes"], e["mip"]["sec"]
            solver = f"{n} node{'s' if n > 1 else ''}, {'< 0.1' if sec < 0.05 else f'{sec:.1f}'} s"
        else:
            n = sec = None
            solver = "root node not left after 300 s"
        if e.get("jm_sec"):
            a, b = e["jm_sec"]["first"], e["jm_sec"]["certifying"]
            jm = f"{a} s" if a == b and e["ladder"].get("0.01", {}).get("certificate") else f"{a} → {b} s"
            jms = (a, b)
        else:
            jm = "[TO COMPUTE]" if k == "R12" else "not run"; jms = None
        out.append(dict(k=k, cells=[NAMES[k], f"{s['commodities']:,}", f"{s['cars']:,}", f"{s['blocks']:,}",
                                    f"{s['coupling_rows']:,}", solver, jm],
                        vals=(s["commodities"], s["cars"], s["blocks"], s["coupling_rows"], n, sec, jms)))
    return out


def main():
    rs = rows()
    lines = ["| Instance | Car flows | Cars | Candidate blocks | Coupling rows | HiGHS on the 0-1 program | Joint minimum, 1% → certifying |",
             "|---|---|---|---|---|---|---|"] + ["| " + " | ".join(r["cells"]) + " |" for r in rs]
    print("\n".join(lines))
    ok = all(r["vals"] == EXPECT[r["k"]] for r in rs if r["k"] in EXPECT)
    d = json.load(open(os.path.join(ROOT, "results", "ras_ladder_R01_R12.json")))
    e = d["R08"]; east = 100 * (e["v"] - e["z"]) / e["v"]
    n = d["R12"]; z, inc, bd = n["z"], n["mip_300s"]["incumbent"], n["mip_300s"]["bound"]
    nat = (100 * (inc - z) / inc, 100 * (bd - z) / (inc - z), 100 * (inc - bd) / inc)
    print(f"\nEast: z = {e['z']:,.0f}, v = {e['v']:,.0f}, gap {east:.2f}%")
    print(f"National after 300 s: LP bound {z:,.0f} (L(mu) = z, {n['lp_sec']} s); incumbent {inc:,.0f}, gap to the LP bound "
          f"{nat[0]:.2f}% of the incumbent; dual bound {bd:,.0f}, cuts close {nat[1]:.1f}% of that gap; MIP gap {nat[2]:.2f}%")
    ok &= f"{east:.2f}" == "1.07" and [f"{x:.2f}" for x in nat] == ["2.01", "35.87", "1.29"]
    facts = data_facts()
    if facts:
        print("Release v2.1, layer L1:", ", ".join(f"{k} {v:,}" for k, v in facts.items()))
        ok &= facts == DATA_FACTS
    else:
        print("data/ras2026 not present: the data facts of Section 6.2 were not rechecked")
    print("\nTABLE 3 AS IN THE PAPER" if ok else "\nMISMATCH WITH THE PAPER")
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
