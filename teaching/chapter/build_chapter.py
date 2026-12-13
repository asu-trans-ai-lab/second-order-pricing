"""Build the teaching chapter and the explainer page from one source, chapter.md.

  1. tcspp.py prints every number of the chapter (tcspp_output.txt) and writes tcspp_numbers.json
  2. fig_chapter.py draws the chapter's three figures; the paper's figures of Example 1 are copied from docs/figs
  3. pandoc + XeLaTeX: chapter.md -> SOP_Chapter_TCSPP_v1.pdf
  4. pandoc: chapter.md -> HTML, placed in docs/explainer_template.html -> docs/index.html

Run from the repository root:  python3 -I teaching/chapter/build_chapter.py      (needs pandoc 3 and XeLaTeX)
"""
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DOCS = os.path.join(ROOT, "docs")
PDF = "SOP_Chapter1_TCSPP_v2.pdf"
# (source, PDF, page in docs/, page template in docs/)
MORE = [("chapter2.md", "SOP_Chapter2_Transportation_v1.pdf", "chapter2.html", "chapter_template.html"),
        ("chapter3.md", "SOP_Chapter3_Rail_v3.pdf", "chapter3.html", "ras_template.html")]
PAPER_FIGS = ["fig01_two_panels", "fig02_price", "fig03_penalty", "fig04_bowl_landscape", "fig05_state_network",
              "fig06_two_travelers", "fig12_single_and_groups", "fig15_envelope", "fig16_takeaway", "fig14_nodes",
              "fig07_example2", "fig10_gap_measures", "figEC3_pair_costs", "fig08_examples", "fig09_yard_b", "fig11_ras_regions"]
CH_FIGS = ["ch_limits", "ch_lines", "ch_threshold", "ch_tree"]


def run(cmd, cwd=HERE, out=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"failed: {' '.join(cmd)}\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    if out:
        open(os.path.join(HERE, out), "w").write(r.stdout)
    return r.stdout


def check_numbers():
    """The numbers the chapter quotes, against the script."""
    D = json.load(open(os.path.join(HERE, "tcspp_numbers.json")))
    assert D["lp"]["z"] == 7 and D["lp"]["mu"] == 2
    assert [r["z"] for r in D["zau_mu2"] if r["rho"] in (2, 4, 6)] == [9, 11, 13]
    assert D["ub_rule"]["rho"] == 8.08 and D["ub_rule"]["z"] == 13 and D["ub_rule"]["argmin"] == [["13246", 0]]
    assert D["ub_rule_14"]["rho"] == 7.07 and D["ub_rule_24"]["rho"] == 17.17
    assert D["ub_rule_10"]["rho"] == 3.03 and D["ub_rule_10"]["z"] == 10.03 and D["ub_rule_10"]["argmin"] == [["1256", 1]]
    assert D["labels"]["count"] == 21 and len(D["labels_pareto6"]) == 5
    th = {x["mu"]: (x["rho_star"], x["rho_exact"]) for x in D["threshold"]}
    assert th[2] == (6, 6) and th[0] == (10, 8) and th[4] == (14, 4)
    assert [round(x["z"], 2) for x in D["continuous_slack"]] == [12.83, 12.92, 12.96, 12.99]
    assert D["zau_mu1"] == {"0": 6, "2": 8, "4": 10, "7": 13}
    L = D["limit10"]
    assert L["z_ip"] == 15 and L["opt"] == "13256" and L["z_lp"] == 15 and L["mu_range"] == [2, 4.5] and L["minimizer_mid"] == ["13256"]
    print("numbers: the chapter's values match tcspp.py")


def ras_data():
    """The rail explainer's data, from the run records: Figure 2's merging rules (data/envelope_ex5.json), the paper's
    region curves (data/fig_data_v82.json) and the larger-region runs (experiments/large_scale/results/*.json)."""
    E = json.load(open(os.path.join(HERE, "data", "envelope_ex5.json")))
    F = json.load(open(os.path.join(HERE, "data", "fig_data_v82.json")))["closed"]
    env = {"theta": E["theta"], "rules": {k: {"closed": v["closed"], **({"theta": v["theta"]} if "theta" in v else {})}
                                          for k, v in E["rules"].items()}}
    regions = []
    # the five-yard regions: points at or past rho_min are implied (the bound equals z_IP from rho_min on)
    for k, name in (("RAS Alabama and Georgia", "Alabama and Georgia"), ("RAS Georgia and NE Florida", "Georgia and NE Florida")):
        v = sorted(F[k]); rv = min(x for x, c in v if c >= 100.0)
        regions.append({"name": name, "style": "blue", "points": [[0, 0, False]] + [[x, c, x >= rv] for x, c in v]})
    regions.append({"name": "Southeast", "style": "rust", "points": [[0, 0, False]] + [[x, c, False] for x, c in sorted(F["RAS Southeast 1.0x"])]})
    regions.append({"name": "Northeast", "style": "ink", "points": [[0, 0, False]] + [[x, c, False] for x, c in sorted(F["RAS Northeast"])]})
    big = os.path.join(ROOT, "experiments", "large_scale", "results")
    for code, name, sty in (("CN", "Central North", "teal"), ("EAST", "East", "purple"), ("EC", "East and Central", "ink2")):
        f = os.path.join(big, code + ".json")
        if not os.path.exists(f):
            continue
        J = json.load(open(f)).get("joint", [])
        if J:
            regions.append({"name": name, "style": sty, "large": True,
                            "points": [[0, 0, False]] + sorted([[j["theta"], round(j["closed_pct"], 1), False] for j in J])})
    return {"env": env, "regions": regions}


def check_bjv():
    """Chapter 3's running example: every number the text states, from bjv_trace.py."""
    run([sys.executable, "-I", "bjv_trace.py"])
    N = json.load(open(os.path.join(HERE, "bjv_numbers.json")))
    assert (N["z_ip"], N["z_lp_summed"], N["z_lp_per_flow"]) == (17, 10, 17)
    assert (N["rho_star"], N["rho_min"]) == (7, 6)
    assert [N["z_au"][str(r)] for r in range(9)] == [10, 12, 13, 14, 15, 16, 17, 17, 17]
    assert [N["envelope"][str(k)] for k in range(5)] == [17, 11, 10, 10, 10]
    assert [t["states"] for t in N["dp_trace"]] == [11, 22, 66, 66, 132, 330, 792]
    assert N["best_by_second_block"] == {"OD": 17, "OC": 19}
    assert (N["z_ip_cap3"], N["z_ip_cap1"]) == (11, None)
    assert N["credit"] == {"OA": 6, "OB": 6, "OC": 6, "OD": 6}
    assert N["built_frac"] == {"OA": "1/4", "OB": "1/4", "OC": "1/2", "OD": "1/2"}
    run([sys.executable, "-I", "fig_chapter3.py"])
    for f in ("ch3_three_plans", "ch3_lines"):
        shutil.copy(os.path.join(HERE, "figs", f + ".png"), os.path.join(DOCS, "figs", f + ".png"))


def main():
    os.makedirs(os.path.join(HERE, "figs"), exist_ok=True)
    run([sys.executable, "-I", "tcspp.py"], out="tcspp_output.txt")
    check_numbers()
    run([sys.executable, "-I", "fig_chapter.py"])
    for f in PAPER_FIGS:
        shutil.copy(os.path.join(DOCS, "figs", f + ".png"), os.path.join(HERE, "figs", f + ".png"))

    # PDF
    run(["pandoc", "chapter.md", "-o", "chapter.tex", "--template", "chapter.latex", "--lua-filter", "book.lua",
         "--number-sections", "--columns=250"])
    run(["latexmk", "-xelatex", "-interaction=nonstopmode", "-halt-on-error", "chapter.tex"])
    log = open(os.path.join(HERE, "chapter.log")).read()
    bad = [l for l in log.splitlines() if "undefined" in l.lower() or "Overfull \\hbox" in l]
    print("latex warnings:", len(bad), *bad[:5], sep="\n  ")
    shutil.copy(os.path.join(HERE, "chapter.pdf"), os.path.join(HERE, PDF))

    # HTML
    html = run(["pandoc", "chapter.md", "-t", "html5", "-s", "--template", "frag.html", "--lua-filter", "book.lua",
                "--mathjax", "--toc", "--toc-depth=1", "--number-sections", "--section-divs", "--columns=250"])
    part = lambda tag: re.search(f"<!--{tag}-->(.*)<!--/{tag}-->", html, re.S).group(1).strip()
    page = open(os.path.join(DOCS, "explainer_template.html")).read()
    page = (page.replace("<!--CHAPTER_TOC-->", part("TOC")).replace("<!--CHAPTER_ABSTRACT-->", part("ABSTRACT"))
                .replace("<!--CHAPTER_BODY-->", part("BODY")).replace("{{PDF}}", PDF))
    open(os.path.join(DOCS, "index.html"), "w").write(page)
    for f in CH_FIGS:
        shutil.copy(os.path.join(HERE, "figs", f + ".png"), os.path.join(DOCS, "figs", f + ".png"))
    shutil.copy(os.path.join(HERE, PDF), os.path.join(DOCS, PDF))
    shutil.copy(os.path.join(HERE, "tcspp_numbers.json"), os.path.join(DOCS, "tcspp_numbers.json"))
    print("wrote", PDF, "and docs/index.html")
    sys.path.insert(0, HERE)
    from paper_tables import TABLES
    check_bjv()
    for src, pdf, page_out, tmpl in MORE:
        md = open(os.path.join(HERE, src)).read()
        md = re.sub(r"\{\{T:(\w+)\}\}", lambda m: TABLES[m.group(1)], md)
        stem = src[:-3]
        open(os.path.join(HERE, stem + ".expanded.md"), "w").write(md)
        run(["pandoc", stem + ".expanded.md", "-o", stem + ".tex", "--template", "chapter.latex", "--lua-filter", "book.lua",
             "--number-sections", "--columns=80"])
        run(["latexmk", "-xelatex", "-interaction=nonstopmode", "-halt-on-error", stem + ".tex"])
        shutil.copy(os.path.join(HERE, stem + ".pdf"), os.path.join(HERE, pdf))
        html = run(["pandoc", stem + ".expanded.md", "-t", "html5", "-s", "--template", "frag.html", "--lua-filter", "book.lua",
                    "--mathjax", "--toc", "--toc-depth=1", "--number-sections", "--section-divs", "--columns=250"])
        page = open(os.path.join(DOCS, tmpl)).read()
        page = page.replace("/*RAS_DATA*/null", json.dumps(ras_data(), separators=(",", ":")))
        title = re.search(r"^title: (.*)$", md, re.M).group(1)
        sub = re.search(r"^subtitle: (.*)$", md, re.M).group(1)
        page = (page.replace("{{TITLE}}", title).replace("{{SUBTITLE}}", sub).replace("{{PDF}}", pdf)
                    .replace("<!--CHAPTER_TOC-->", part("TOC")).replace("<!--CHAPTER_ABSTRACT-->", part("ABSTRACT"))
                    .replace("<!--CHAPTER_BODY-->", part("BODY")))
        open(os.path.join(DOCS, page_out), "w").write(page)
        shutil.copy(os.path.join(HERE, pdf), os.path.join(DOCS, pdf))
        for ext in (".aux", ".log", ".fls", ".fdb_latexmk", ".xdv", ".out", ".toc", ".tex", ".pdf", ".expanded.md"):
            f = os.path.join(HERE, stem + ext)
            if os.path.exists(f) and not f.endswith(pdf):
                os.remove(f)
        print("wrote", pdf, "and docs/" + page_out)


if __name__ == "__main__":
    main()
