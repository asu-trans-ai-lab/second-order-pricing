"""Mixed merging on Example 5: flow rows (values -1, 0, 1) kept exact, volume rows (min, handle, link) in buckets of width w."""
import numpy as np
exec(open("agg_ex5.py").read().split("RULES = [")[0])
exec("def run" + open("agg_ex5.py").read().split("def run")[1].split("print(f\"z =")[0])
for w in (2, 4, 8, 16, 32):
    key = lambda s, w=w: tuple(s[F]) + tuple(np.floor(s[VOL] / w).astype(int)); out = []
    for th in (0.1, 0.5, 1.01, 2.0):
        qh, built, feas, cost, cert = run(key, th * rs)
        out.append(f"{th}: q {qh:,.1f} ({100*(qh-z)/(V-z):.1f}%){' cert' if cert else (' feas '+format(cost,',.0f') if feas else '')}")
    print(f"flow exact, volume width {w}: states {built:,} | " + " | ".join(out))
