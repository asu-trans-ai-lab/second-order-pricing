"""Turn the paper's generated LaTeX tables (paper_tables/*.tex, written by make_benchmarks.py of the paper's
experiments package) into Markdown tables for the chapters, so that the chapters quote the run files' numbers
without retyping them.  Used by build_chapter.py: a line {{T:name}} in a chapter is replaced by TABLES[name]."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MACROS = {r"\zLP": "z_{LP}", r"\zIP": "z_{IP}", r"\zAU": "z_{AU}", r"\rstar": r"\rho^*", r"\rmin": r"\rho_{\min}",
          r"\gapLP": "g_{LP}", r"\pc": r"\bar c"}


def _body_rows(name):
    """Data rows of a generated table: between \\midrule and \\bottomrule, multicolumn notes left out."""
    tex = open(os.path.join(HERE, "paper_tables", name + ".tex")).read()
    body = tex[tex.index(r"\midrule") + len(r"\midrule"):tex.index(r"\bottomrule")]
    rows = []
    for raw in body.split("\\\\"):
        line = raw.replace(r"\midrule", "").strip()
        if r"\multicolumn" in line:
            continue
        if not line or line.startswith(r"\multicolumn") or line.startswith(r"\addlinespace") or line.startswith(r"\cmidrule"):
            line = line.replace(r"\addlinespace", "").strip()
            if not line or line.startswith(r"\multicolumn"):
                continue
        rows.append([_cell(c) for c in line.split("&")])
    return rows


def _cell(c):
    c = c.strip()
    c = re.sub(r"\\makecell\[[a-z]\]\{(.*?)\}", lambda m: m.group(1).replace("\\\\", " "), c)
    c = re.sub(r"\$\^\{[a-z]\}\$", "", c)                     # footnote marks
    c = c.replace(r"$\gapLP$", "LP gap").replace(r"\{", "{").replace(r"\}", "}")
    c = "0.00" if c == "-0.00" else c
    for k, v in MACROS.items():
        c = c.replace(k, v)
    c = c.replace("~", " ").replace(r"\%", "%").replace("--", "–").replace(r"\times", "×")
    c = re.sub(r"\\textit\{(.*?)\}", r"*\1*", c)
    c = re.sub(r"\s+", " ", c).strip()
    return c


def _md(header, align, rows):
    # dash counts set relative column widths when pandoc wraps a wide table: the first column gets the most room
    align = [a.replace("--", "-" * (24 if i == 0 else 7)) for i, a in enumerate(align)]
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(align) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def tables():
    T = {}
    T["classic"] = _md(["Instance", "Subunits", "Columns", "$z_{LP}$", "$z_{IP}$", "LP gap (%)", r"$\rho^*$",
                        r"$\rho_{\min}/\rho^*$ (%)", "Closed at 10%", "Closed at 50%", r"Stall at $\rho^*$", r"Stall at $\rho=16$"],
                       [":--"] + ["--:"] * 11, _body_rows("tab_classic"))
    sol = [r for r in _body_rows("tab_solomon")]
    T["solomon"] = _md(["Instance", "$z_{LP}$", "$z_{IP}$", "LP gap (%)", "Routes", "1%", "10%", "25%", "50%",
                        "Certificate", "Nodes, most fractional", "Nodes, layers"], [":--"] + ["--:"] * 11, sol)
    T["sioux"] = _md(["Branching rule", "Nodes", "LP solves", "Proven"], [":--", "--:", "--:", "--:"], _body_rows("tab_siouxfalls"))
    T["gap"] = _md(["Rule", "Nodes", "Pricing problems", "Joint minimizations", "Seconds"], [":--"] + ["--:"] * 4,
                   _body_rows("tab_gap_rules"))
    root = _body_rows("tab_root_v82")
    T["rail_root"] = _md(["Example", "LP gap (%)", r"$\rho^*$", r"$\bar c$, one-step residual", r"$\rho_{\min}/\rho^*$ (%)",
                          "Closed at 10%", "Closed at 50%", "Nodes, LP bound", "Nodes, AU bound"], [":--"] + ["--:"] * 8,
                         [r for r in root if r[0].startswith(("4 ", "5,", "6 "))])
    T["merging"] = _md(["Rule", "Cells or states", "Bound", "Gap closed (%)", "Back-tracked choice"],
                       [":--", "--:", "--:", "--:", ":--"], _body_rows("tab_merging_v82"))
    T["groups"] = _md(["Method", "Starts reaching the joint minimum (%)", "Mean excess when stopped", "Seconds per start"],
                      [":--", "--:", "--:", "--:"], [r[1:] for r in _body_rows("tab_groups") if r[0] == "Example 5"])
    T["ras_se"] = _md(["Southeast region", "0.5× demand", "1.0× demand", "2.0× demand"], [":--", "--:", "--:", "--:"],
                      _body_rows("tab_ras_se"))
    T["rasstrat"] = _md(["Penalty", "0.5×", "1.0×", "2.0×"], [":--", "--:", "--:", "--:"], _body_rows("tab_ras_strategies"))
    T["lagrangian"] = _md(["Instance", "LP, compact form", "Lagrangian, optimal", "Lagrangian, subgradient", "HiGHS root with cuts",
                           r"$z_{AU}(\rho^*,\mu)$", "$z_{IP}$"], [":--"] + ["--:"] * 6, _body_rows("tab_lagrangian"))
    import subprocess, sys
    ls = os.path.join(HERE, "..", "..", "experiments", "large_scale", "large_scale_table.py")
    T["large"] = subprocess.run([sys.executable, "-I", ls], capture_output=True, text=True, check=True).stdout.strip()
    return T


TABLES = tables()

if __name__ == "__main__":
    for k, v in TABLES.items():
        print(k); print(v); print()
