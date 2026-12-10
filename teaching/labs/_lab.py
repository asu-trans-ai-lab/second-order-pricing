"""Shared helpers for the lesson labs: paths, one comparison line per number, and a pass/fail exit code.

Every lab prints the numbers it computes beside the numbers Version 6.4 of the paper states, one line each:

    [ok  ] Table 1, path a: cost       paper 5            computed 5
    [DIFF] ...

and ends with "Lesson N: all K numbers match the paper" (exit code 0) or lists the numbers that differ (exit code 1).
"""
import os, subprocess, sys, time

LABS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(LABS))
EXP = os.path.join(ROOT, "experiments")
for p in (EXP, ROOT):
    if p not in sys.path:
        sys.path.insert(0, p)

_log = []
_t0 = time.time()


def check(label, got, want, tol=1e-6, rel=False):
    """Compare one number with the paper. tol is absolute unless rel=True. Strings and booleans compare exactly."""
    if isinstance(want, (bool, str, tuple, list)) or want is None:
        ok = got == want
    else:
        scale = abs(want) if rel and want not in (float("inf"), float("-inf")) else 1.0
        if want in (float("inf"), float("-inf")) or got in (float("inf"), float("-inf")):
            ok = got == want
        else:
            ok = abs(float(got) - float(want)) <= tol * max(scale, 1e-12)
    _log.append((label, ok))
    g = got if isinstance(got, (str, bool, tuple, list)) or got is None else _fmt(got)
    w = want if isinstance(want, (str, bool, tuple, list)) or want is None else _fmt(want)
    print(f"  [{'ok  ' if ok else 'DIFF'}] {label}: paper {w}, computed {g}")
    return ok


def _fmt(x):
    x = float(x)
    if x in (float("inf"), float("-inf")):
        return "+inf" if x > 0 else "-inf"
    if abs(x - round(x)) < 1e-9:
        return f"{int(round(x)):,}"
    return f"{x:,.4f}".rstrip("0").rstrip(".")


def section(title):
    print("\n" + title)


def done(name):
    bad = [l for l, ok in _log if not ok]
    secs = time.time() - _t0
    if bad:
        print(f"\n{name}: {len(bad)} of {len(_log)} numbers differ from the paper: " + "; ".join(bad) + f"  ({secs:.1f} s)")
        sys.exit(1)
    print(f"\n{name}: all {len(_log)} numbers match the paper  ({secs:.1f} s)")
    sys.exit(0)


def run(script, *args, env=None):
    """Run an experiment script from experiments/ and return its standard output."""
    e = dict(os.environ)
    if env:
        e.update(env)
    r = subprocess.run([sys.executable, os.path.join(EXP, script), *args], cwd=EXP, capture_output=True, text=True, env=e)
    if r.returncode != 0:
        print(r.stdout[-2000:], r.stderr[-2000:])
        raise SystemExit(f"{script} {' '.join(args)} failed")
    return r.stdout


# ---- Example 1: the network of Ahuja, Magnanti and Orlin (1993, Fig. 16.1) ---------------------------------------
def example1():
    """Arcs {(i, j): (cost, time)} and the nine paths from 1 to 6, each (name, nodes, cost, time), by cost."""
    import csv
    rows = csv.DictReader(open(os.path.join(ROOT, "data", "instances", "ex1_tcspp", "link.csv")))
    A = {(int(r["from_node_id"]), int(r["to_node_id"])): (int(r["cost"]), int(r["travel_time"])) for r in rows}
    paths, stack = [], [(1, (1,))]
    while stack:
        u, p = stack.pop()
        if u == 6:
            paths.append(p)
            continue
        for (a, b) in A:
            if a == u and b not in p:
                stack.append((b, p + (b,)))
    out = []
    for p in paths:
        e = list(zip(p, p[1:]))
        out.append(("-".join(map(str, p)), p, sum(A[x][0] for x in e), sum(A[x][1] for x in e)))
    out.sort(key=lambda t: (t[2], t[3]))
    return A, out


LIMIT = 14
NAMES = {"1-2-5-6": "a", "1-3-2-5-6": "b", "1-3-2-4-6": "c"}


def row_value(t, mu, rho, limit=LIMIT):
    """Best integer slack s >= 0 on the time row: returns (mu r + rho/2 r^2, r) with r = t + s - limit."""
    best = None
    for s in range(0, 60):
        r = t + s - limit
        val = mu * r + rho / 2 * r * r
        if best is None or val < best[0] - 1e-12:
            best = (val, r)
    return best


def q_example1(mu, rho, paths=None):
    """Augmented bound (2.6) on Example 1: min over paths and integer slacks; returns (q, path name, r)."""
    if paths is None:
        paths = example1()[1]
    best = None
    for name, p, c, t in paths:
        val, r = row_value(t, mu, rho)
        if best is None or c + val < best[0] - 1e-12:
            best = (c + val, name, r)
    return best
