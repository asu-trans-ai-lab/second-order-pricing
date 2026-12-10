"""GAP, the instances with a root LP gap that the paper's Table 6 did not run (D5, December 10).
1. For each of the 25 instances (data/instances/ex3b_gap_c0515): root LP z by column generation and the optimum v of
   reference/book.json; a root gap when v - z > 1e-6 (raw) and when v > ceil(z) (after rounding up, costs integer).
2. gap_solve.run on each instance with a raw gap that is not among the four already run, one subprocess each,
   with a time limit; each result is written to gap_rest/<name>.json.
Run: python3 -I gap_rest.py [seconds per instance, default 900]          table: python3 -I gap_rest.py --table"""
import json
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "gap_rest")
DONE = ("c0515_1", "c0520_2", "c0520_4", "c0525_1")          # run for V8.6 (run_all.py, Table 18 lines)


def roots():
    sys.path.insert(0, HERE)
    import gap_solve
    names = sorted(n for n in os.listdir(gap_solve.folder) if n.startswith("c0"))
    rows = []
    for name in names:
        m, n, v, z, *_ = gap_solve.setup(name)
        rows.append(dict(name=name, m=m, n=n, z=z, v=v, raw_gap=v - z > 1e-6, rounded_gap=v > math.ceil(z - 1e-9)))
    return rows


def one(name, tl):
    code = ("import sys, json; sys.path.insert(0, %r); import gap_solve; r = gap_solve.run(%r); "
            "print('JSON' + json.dumps({k: v for k, v in r.items() if k != 'log'} | {'log': [list(x) for x in r['log']]}, default=float))") % (HERE, name)
    try:
        p = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=tl, cwd=HERE)
        line = [l for l in p.stdout.splitlines() if l.startswith("JSON")]
        res = json.loads(line[-1][4:]) if line else dict(name=name, error=p.stderr[-500:])
    except subprocess.TimeoutExpired:
        res = dict(name=name, stopped=f"not finished in {tl} s")
    with open(os.path.join(OUT, f"{name}.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    return res


def main():
    os.makedirs(OUT, exist_ok=True)
    if "--table" in sys.argv:
        rows = json.load(open(os.path.join(OUT, "roots.json")))
    else:
        tl = float(sys.argv[1]) if len(sys.argv) > 1 else 900
        rows = roots()
        json.dump(rows, open(os.path.join(OUT, "roots.json"), "w"), indent=1, default=float)
        todo = [r["name"] for r in rows if r["raw_gap"] and r["name"] not in DONE]
        print("root gap (raw):", [r["name"] for r in rows if r["raw_gap"]], "| after rounding:",
              [r["name"] for r in rows if r["rounded_gap"]], "| to run:", todo, flush=True)
        with ThreadPoolExecutor(2) as ex:
            for res in ex.map(lambda nm: one(nm, tl), todo):
                print(res.get("name"), {k: res.get(k) for k in ("z", "v", "rho", "q", "feas", "cost", "sec", "stopped", "error")}, flush=True)
    print("| Instance | m x n | Root LP | Optimum | Gap after rounding | Run | Bound q | Certificate | Seconds |")
    print("|:--|:--|--:|--:|:--|:--|--:|:--|--:|")
    for r in rows:
        if not r["raw_gap"]:
            continue
        f = os.path.join(OUT, f"{r['name']}.json")
        if r["name"] in DONE:
            run, q, cert, sec = "V8.6 (Table 6)", "", "", ""
        elif os.path.exists(f):
            d = json.load(open(f))
            run = d.get("stopped") or ("error" if "error" in d else "here")
            q = f"{d['q']:.3f}" if d.get("q") is not None else "-"
            cert = "yes" if d.get("feas") else "no"
            sec = f"{d['sec']:.1f}" if d.get("sec") is not None else "-"
        else:
            run, q, cert, sec = "not run", "", "", ""
        print(f"| {r['name']} | {r['m']} x {r['n']} | {r['z']:.3f} | {r['v']:.0f} | {'yes' if r['rounded_gap'] else 'no'} | {run} | {q} | {cert} | {sec} |")


if __name__ == "__main__":
    main()
