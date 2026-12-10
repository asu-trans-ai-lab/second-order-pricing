"""EC.7.3 of the paper: 0-1 ADMM moving one, two or three vehicles at once on Solomon instances.

Reads results/admm_solomon_iterations.csv (iterations until the distance at which one-vehicle ADMM stops is reached)
and prints the table and the averages quoted in Section 6.3.
Run:  python3 -m sop.apps.admm_solomon_table
"""
import csv, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    rows = [r for r in csv.DictReader(l for l in open(os.path.join(ROOT, "results", "admm_solomon_iterations.csv"))
                                      if not l.startswith("#"))]
    print("| Instance | One vehicle (Yao et al. 2019) | Two vehicles | Three vehicles |\n|---|---|---|---|")
    for r in rows:
        print(f"| {r['instance']} | {r['k1']} | {r['k2']} | {r['k3'] or 'not reached'} |")
    out = {}
    for k in ("k2", "k3"):
        ok = [r for r in rows if r[k]]
        a = sum(int(r["k1"]) for r in ok) / len(ok); b = sum(int(r[k]) for r in ok) / len(ok)
        out[k] = (len(ok), round(a, 1), round(b, 1), round(100 * (a - b) / a, 1))
        print(f"{k}: reaches the target on {len(ok)} of {len(rows)}; mean iterations {a:.1f} -> {b:.1f}, {100 * (a - b) / a:.1f}% fewer")
    ok = out == {"k2": (9, 67.7, 46.7, 31.0), "k3": (8, 64.0, 26.0, 59.4)}
    print("\nEC.7.3 AS IN THE PAPER" if ok else "\nMISMATCH WITH THE PAPER")
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
