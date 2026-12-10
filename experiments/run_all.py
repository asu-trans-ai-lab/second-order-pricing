"""Regenerate every table and figure of the paper from its script.

    python experiments/run_all.py           # all tables and the 12 figures, about 10 minutes
    python experiments/run_all.py --quick   # leaves out the four slowest runs (about 3 minutes)

Each script writes its output beside itself (experiments/*.json, *.csv) or prints its table; the logs go to
results/logs/ and the figures to results/figures/. MANIFEST.md lists each table and figure with its script.
The two facility location rows of Table 18 need SSCFL_DIR (see data/fetch_data.py); they are skipped without it.
"""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOGS = os.path.join(ROOT, "results", "logs")
FIGS = os.path.join(ROOT, "results", "figures")
QUICK = "--quick" in sys.argv

RUNS = [  # (table or text, script and arguments, slow)
    ("Section 2: Example 1 numbers", ["check_example1_sec2.py"], False),
    ("Table 2", ["steps_ex1.py"], False),
    ("Section 2.7, Example 2", ["repair_ex2.py"], False),
    ("Section 2.5, the node rule on Example 2", ["rho_rules.py"], False),
    ("Section 3.4, Example 3 read as a QAP", ["gl_view.py"], False),
    ("Section 5.3, states of Example 5", ["cumstate_ex5.py"], False),
    ("Table 11 and Figure 11 data", ["gap_measures.py"], False),
    ("Table 12", ["agg_ex5.py"], False),
    ("Table 12", ["agg_ex5_mixed.py"], False),
    ("Table 12", ["agg_ex5_value.py"], False),
    ("Section 5.3, grouped by yard", ["grouped_dp_ex5.py"], False),
    ("Table 14", ["ablation_seven.py"], False),
    ("Table 14", ["root_solver_six.py"], False),
    ("Table 15", ["branch_gap.py"], False),
    ("Table 16 and 17", ["ras_small.py", "AL6"], False),
    ("Table 16 and 17", ["ras_small.py", "GA5"], False),
    ("Table 18", ["gap_solve.py", "c0515_1", "c0520_2", "c0520_4"], False),
    ("Table 18", ["gap_solve.py", "c0525_1"], True),
    ("Table 18", ["cfl/cfl_solve.py", "p4"], True),
    ("Table 18", ["cfl/cfl_solve.py", "p2"], True),
    ("Section 6.2, Southeast without a solver", ["ras_free.py"], True),
    ("Section 4.4 (supporting): penalties on every example", ["threshold_study.py"], False),
    ("Section 4.5 (supporting): layer branching", ["layer_branching.py"], False),
    ("Section 4.5 (supporting): layers", ["yard_layers.py"], False),
    ("Section 3.6 (supporting): rho on Example 5", ["rho_impact.py"], False),
]


def main():
    os.makedirs(LOGS, exist_ok=True)
    os.makedirs(FIGS, exist_ok=True)
    subprocess.run([sys.executable, os.path.join(ROOT, "data", "fetch_data.py")], check=True)
    bad = []
    for what, cmd, slow in RUNS:
        if slow and QUICK:
            print(f"skip (--quick)  {what}: {' '.join(cmd)}")
            continue
        if cmd[0].startswith("cfl/") and not os.environ.get("SSCFL_DIR"):
            print(f"skip (SSCFL_DIR not set)  {what}: {' '.join(cmd)}")
            continue
        t = time.time()
        log = os.path.join(LOGS, "_".join(c.replace("/", "_").replace(".py", "") for c in cmd) + ".txt")
        with open(log, "w") as fh:
            r = subprocess.run([sys.executable, os.path.join(HERE, cmd[0]), *cmd[1:]], cwd=HERE, stdout=fh,
                               stderr=subprocess.STDOUT)
        print(f"{'ok ' if r.returncode == 0 else 'ERR'} {time.time() - t:6.1f} s  {what}: {' '.join(cmd)}")
        if r.returncode:
            bad.append(cmd[0])
    root_fig = os.path.join(ROOT, "sop", "figures", "v6")
    for f in sorted(os.listdir(root_fig)):
        if f.startswith("fig") and f.endswith(".py"):
            t = time.time()
            r = subprocess.run([sys.executable, os.path.join(root_fig, f), os.path.join(FIGS, f[:-3] + ".png")],
                               capture_output=True, text=True)
            print(f"{'ok ' if r.returncode == 0 else 'ERR'} {time.time() - t:6.1f} s  figure: {f}")
            if r.returncode:
                bad.append(f)
    print("\nall runs finished" if not bad else f"\nfailed: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
