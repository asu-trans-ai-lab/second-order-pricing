"""Check every number the teaching package tells a student.

    python -m teaching.check_all            # all twelve labs and the dashboard, about 160 s; Lesson 9 fetches the RAS data once
    python -m teaching.check_all 1 2b 8b    # only these lessons ("dash" for the dashboard)

Each lab prints the paper's value beside the computed one and exits 0 when all agree. This script runs the labs in
teaching order, then the dashboard's check (node dashboard/check_dashboard.js, skipped if Node.js is missing), prints
one line per item with its count and runtime, and exits 1 if any number differs.
"""
import os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
LABS = [("1", "lesson01_one_price.py"), ("2", "lesson02_square_the_miss.py"), ("2b", "lesson02b_choosing_rho.py"),
        ("2c", "lesson02c_proof_steps.py"),
        ("3", "lesson03_two_subunits.py"), ("4", "lesson04_many_subunits.py"), ("5", "lesson05_yard_of_interest.py"),
        ("6", "lesson06_whole_vehicles.py"), ("7", "lesson07_seven_ways.py"), ("8a", "lesson08a_merged_states.py"),
        ("8b", "lesson08b_refine_and_certify.py"), ("9", "lesson09_regional_scale.py")]


def main(argv):
    want = set(argv) or {k for k, _ in LABS} | {"dash"}
    bad, total, t0 = [], 0, time.time()
    root = os.path.dirname(HERE)
    items = [(k, [sys.executable, os.path.join(HERE, "labs", s)]) for k, s in LABS]
    if shutil.which("node"):
        items.append(("dash", ["node", os.path.join(root, "dashboard", "check_dashboard.js")]))
    elif "dash" in want:
        print("dash: Node.js not found; the dashboard's check is skipped")
    print(f"{'Lesson':7s} {'numbers':>8s} {'seconds':>8s}  result")
    for key, cmd in items:
        if key not in want:
            continue
        t = time.time()
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=root)
        secs = time.time() - t
        last = (r.stdout.strip().split("\n") or [""])[-1]
        m = re.search(r"all (\d+) numbers match", last)
        n = int(m.group(1)) if m else 0
        total += n
        ok = r.returncode == 0 and m is not None
        print(f"{key:7s} {n:8d} {secs:8.1f}  {'ok' if ok else 'FAILED'}")
        if not ok:
            bad.append(key)
            print("\n".join(l for l in r.stdout.split("\n") if "[DIFF]" in l)[-3000:])
            print(r.stderr[-2000:])
    print(f"\n{total} numbers checked in {time.time() - t0:.0f} s; " +
          ("all match Version 6.4 of the paper." if not bad else f"lessons with differences: {', '.join(bad)}"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
