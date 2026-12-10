"""The paper's table of the three larger RAS cuts (one command): python3 -I large_scale_tex.py [OUT.tex]
Reads results/{EAST,EC,US}.json written by large_scale_v86.py; writes tab_ras_large.tex (default: next to this script).
Each cell gives the share of the LP gap that the bound closes. Where HiGHS stops at its limit on the whole 0-1 program,
z_IP is not known: the gap is measured to its incumbent, and its own dual bound is shown beside the joint minimizations."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CODES = ("EAST", "EC", "US")
NAMES = {"EAST": "East (Southeast and Northeast)", "EC": "East and Central", "US": "National"}


def secs(s):
    return f"{s:,.0f}~s".replace(",", "{,}")


def num(n):
    return f"{n:,}".replace(",", "{,}")


rows = []
for code in CODES:
    d = json.load(open(os.path.join(HERE, "results", f"{code}.json")))
    lp, m = d["lp"]["z"], d["mip"]
    inc = m["incumbent"]
    gap = 100 * (inc - lp) / inc
    if m["status"] == 0:
        hi = f"optimal, {m['sec']:.1f}~s"
    else:
        hi = f"{100 * (m['dual'] - lp) / (inc - lp):.1f}\\%, stopped at {secs(m['sec'])}"
    j = {x["theta"]: x for x in d["joint"]}

    def cell(th):
        if th not in j:
            return "not run"
        x = j[th]
        tail = ", certificate" if x["certificate"] else ""
        when = f"{secs(x['sec'])}" if x["status"] == 0 else f"stopped at {secs(x['sec'])}"
        return f"{x['closed_pct']:.1f}\\%{tail}, {when}"
    rows.append(f"{NAMES[code]} & {num(d['size']['flows'])} & {num(d['size']['linking'])} & {gap:.2f} & {hi} & "
                f"{cell(1.01)} & {cell(0.5)} & {cell(0.1)}\\\\")

tex = r"""\begin{table}[htbp]
\caption{The joint minimization by HiGHS on three larger cuts of the RAS 2026 data at normal demand: the share of the LP gap that each bound closes. Where HiGHS stops on the whole 0-1 program, the gap is measured to its incumbent and its own dual bound is given for comparison. Limits: 900~s per run, 3{,}000~s for the national instance.}
\label{tab:raslarge}
\centering\scriptsize
\begin{tabularx}{\textwidth}{@{}>{\raggedright\arraybackslash}p{2.1cm}rrr*{4}{>{\raggedright\arraybackslash}X}@{}}
\toprule
Region & Car flows & Linking rows & LP gap (\%) & HiGHS, whole 0-1 & At $1.01\rstar$ & At $0.5\rstar$ & At $0.1\rstar$\\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabularx}
\end{table}
"""
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "tab_ras_large.tex")
with open(out, "w") as fh:
    fh.write(tex)
print(tex)
