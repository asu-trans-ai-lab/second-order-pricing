"""Table 2 and Figure 6 of the paper: how much of the price-only gap the augmented bound closes.

Rows: the small instances (computed here), the 15 Solomon instances with a root gap
(results/solomon_instances.csv), and the RAS regions (results/ras_ladder_R01_R12.json, the author's run of
the RAS ladder package 1.0.1). For each: price-only bound, optimum, the gap in absolute and relative terms,
the share of the gap closed with the penalty at 1%, 10% and 50% of the threshold 2(v - L), and the
smallest tried share of the threshold at which the joint minimizer has zero residual (certificate).
Run:  python3 -m sop.apps.gap_chart        writes sop/figures/out_gap_chart/{gap_closed.pdf,png,table.md}
"""
import csv, json, os
import numpy as np
from sop.apps.root_table import row as small_row
from sop.apps import amo, vrptw4, amo_pdp, gap, bjv2000, blocking4, hub_h, snsp_ex1

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "sop", "figures", "out_gap_chart")
FR = (0.01, 0.10, 0.50)


def small_rows():
    cases = [("Routing and assignment", "A: constrained shortest path", amo.build()),
             ("Routing and assignment", "VRPTW, four customers", vrptw4.build()),
             ("Routing and assignment", "Pickup and delivery on A's network", amo_pdp.build()),
             ("Routing and assignment", "Generalized assignment, 2 × 7", gap.build()),
             ("Blocking and service design", "B: BJV Appendix B", bjv2000.build(forcing="aggregate")),
             ("Blocking and service design", "D: four-yard line, 1.0×", blocking4.build(mult=1.0)),
             ("Blocking and service design", "D: four-yard line, 2.0×", blocking4.build(mult=2.0)),
             ("Blocking and service design", "Hub yard H (RAS data)", hub_h.build(demand={**hub_h.TALK, ("A", "D"): 800}))]
    out = []
    for grp, name, P in cases:
        z, v, closed, cert = small_row(P)
        out.append(dict(group=grp, name=name, z=z, v=v, closed=[closed[f] for f in FR], cert=cert))
    z, mu = snsp_ex1.lp(); v = snsp_ex1.optimum(); L = snsp_ex1.joint_min(mu, 0.0)[0]; thr = 2 * (v - L)
    closed, cert = [], None
    for f in (0.01, 0.05, 0.10, 0.25, 0.50, 1.0):
        q, sel, r = snsp_ex1.joint_min(mu, f * thr)
        if f in FR: closed.append(100 * (q - z) / (v - z))
        if cert is None and r == 0: cert = f
    out.append(dict(group="Blocking and service design", name="C: service network design", z=z, v=v, closed=closed, cert=cert))
    return out


def solomon_row():
    rows = [r for r in csv.DictReader(open(os.path.join(ROOT, "results", "solomon_instances.csv")))
            if r["N"] == "25" and float(r["gap_pct"]) > 0]
    gaps = [float(r["gap_pct"]) for r in rows]
    vals = {f: [float(r[k]) for r in rows if r[k] not in ("-", "", "None")]
            for f, k in zip(FR, ("q01_closed", "q10_closed", "q50_closed"))}
    certs = sum(1 for r in rows if r["cert"] in ("True", "1", "yes", "Yes"))
    return dict(group="Routing and assignment", name=f"Solomon VRPTW, {len(rows)} instances with a gap",
                gap_range=(min(gaps), max(gaps)), gap_mean=float(np.mean(gaps)), n=len(rows),
                closed=[float(np.mean(vals[f])) for f in FR], closed_range=[(min(vals[f]), max(vals[f])) for f in FR],
                n_eval=len(vals[0.10]), certs=certs)


def ras_rows():
    d = json.load(open(os.path.join(ROOT, "results", "ras_ladder_R01_R12.json")))
    out = []
    for r in ("R02", "R01", "R03", "R04", "R05", "R06", "R07"):
        e = d[r]; lad = e["ladder"]
        closed, exact = [], []
        for f in FR:
            k = str(f) if str(f) in lad else None
            if k is None:  # skipped: a smaller share already closed the gap
                closed.append(100.0); exact.append(True)
            else:
                closed.append(lad[k]["closed_pct"]); exact.append(lad[k]["exact"])
        cert = min((float(k) for k, x in lad.items() if x["certificate"]), default=None)
        out.append(dict(group="Blocking and service design", name=e["name"], z=e["z"], v=e["v"], closed=closed,
                        exact=exact, cert=cert))
    return out


def fmt(x):
    if abs(x) >= 1000: return f"{x:,.0f}"
    return f"{round(x, 2):.2f}".rstrip("0").rstrip(".")


def main():
    rows = small_rows() + [solomon_row()] + ras_rows()
    order = {"Routing and assignment": 0, "Blocking and service design": 1}
    def gapv(r): return r["gap_mean"] if "gap_mean" in r else 100 * (r["v"] - r["z"]) / r["v"]
    rows.sort(key=lambda r: (order[r["group"]], -gapv(r)))
    os.makedirs(OUT, exist_ok=True)
    lines = ["| Instance | Prices only → optimum | Gap | 1% | 10% | 50% | Certified from |", "|---|---|---|---|---|---|---|"]
    grp = None; ok = True
    for r in rows:
        if r["group"] != grp:
            grp = r["group"]; lines.append(f"| *{grp}* | | | | | | |")
        if "gap_mean" in r:
            lo, hi = r["gap_range"]
            cells = [r["name"], "published optima", f"{lo:.2f}–{hi:.2f}%"] + \
                    [f"{a:.0f}–{b:.0f}" for a, b in r["closed_range"]] + [f"threshold ({r['certs']} of {r['n']})"]
        else:
            g = r["v"] - r["z"]
            c = [f"{x:.0f}" for x in r["closed"]]
            if not all(r.get("exact", [True] * 3)):
                c = [("≥ " + s) if not e else s for s, e in zip(c, r["exact"])]
            cert = "threshold" if r["cert"] and r["cert"] >= 0.99 else f"{100 * r['cert']:.0f}%"
            cells = [r["name"], f"{fmt(r['z'])} → {fmt(r['v'])}", f"{fmt(g)} ({100 * g / r['v']:.1f}%)"] + c + [cert]
        lines.append("| " + " | ".join(cells) + " |")
    means = {}
    for gname in order:
        sel = [r for r in rows if r["group"] == gname]
        means[gname] = [float(np.mean([r["closed"][i] for r in sel])) for i in range(3)]
    txt = "\n".join(lines) + "\n\nGroup means of the share closed at 1% / 10% / 50% of the threshold:\n" + \
          "\n".join(f"  {g}: " + " / ".join(f"{x:.0f}%" for x in m) for g, m in means.items())
    open(os.path.join(OUT, "table.md"), "w").write(txt + "\n")
    print(txt)
    draw(rows)
    paper = {"Routing and assignment": (1, 11, 52), "Blocking and service design": (42, 75, 96)}  # as printed in Section 6.1
    ok &= all(round(m) == p for g in paper for m, p in zip(means[g], paper[g]))
    ok &= len([r for r in rows if r["name"].startswith("RAS ")]) == 7
    print("\nTABLE 2 AND FIGURE 6 AS IN THE PAPER" if ok else "\nMISMATCH WITH THE PAPER")
    return ok


def draw(rows):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    TEXT, TEXT2, LIGHT, DARK, GRID = "#191919", "#666666", "#84b9f3", "#1b64be", "#e6e6e6"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})
    labels, a10, a50, gaps = [], [], [], []
    for r in rows:
        g = r["gap_mean"] if "gap_mean" in r else 100 * (r["v"] - r["z"]) / r["v"]
        name = r["name"].replace(" with a gap", "")
        labels.append(f"{name}   gap {g:.1f}%" + (" (mean)" if "gap_mean" in r else ""))
        a10.append(r["closed"][1]); a50.append(r["closed"][2]); gaps.append(g)
    n = len(rows); y = np.arange(n)[::-1].astype(float)
    split = sum(1 for r in rows if r["group"] == "Routing and assignment")
    y[split:] -= 0.8
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    h = 0.36
    ax.barh(y + h / 2, a10, height=h - 0.04, color=LIGHT, label="penalty at 10% of the threshold")
    ax.barh(y - h / 2, a50, height=h - 0.04, color=DARK, label="penalty at 50% of the threshold")
    for yy, v in zip(y, a10):
        ax.text(v + 1, yy + h / 2, f"{v:.0f}", va="center", fontsize=7, color=TEXT2)
    for yy, v in zip(y, a50):
        ax.text(v + 1, yy - h / 2, f"{v:.0f}", va="center", fontsize=7, color=TEXT2)
    ax.set_yticks(y); ax.set_yticklabels(labels, color=TEXT)
    ax.set_xlim(0, 110); ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("share of the price-only gap closed (%)", color=TEXT)
    ax.xaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#999999"); ax.tick_params(axis="y", length=0)
    ax.text(-0.02, y[0] + 0.75, "Routing and assignment", transform=ax.get_yaxis_transform(), ha="right",
            fontweight="bold", color=TEXT, fontsize=8.5)
    ax.text(-0.02, y[split] + 0.75, "Blocking and service design", transform=ax.get_yaxis_transform(), ha="right",
            fontweight="bold", color=TEXT, fontsize=8.5)
    fig.legend(loc="upper right", ncol=2, frameon=False, fontsize=7.5)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, f"gap_closed.{ext}"), dpi=200)


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
