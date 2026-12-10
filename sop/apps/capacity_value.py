"""Section 7 of the paper: what one more track or a piece of capacity is worth on Example D.

For demand 1.0x and 2.0x, re-solves the four-yard line exactly with one more classification track at yard b or c,
250 more cars on segment b-c, 250 more cars of classification capacity at b, and both capacities together.
Run:  python3 -m sop.apps.capacity_value
"""
import importlib
from sop.core import exact
import sop.apps.blocking4 as b4

EXPECT = {1.0: (556000, 0, 0, 0, 0, 0), 2.0: (1194000, 0, 0, 81500, 0, 81500)}


def value(mult, tracks=None, **caps):
    importlib.reload(b4)
    if tracks:
        b4.TRACKS.update(tracks)
    for k, val in caps.items():
        setattr(b4, k, val)
    return exact(b4.build(mult=mult))[0]


def main():
    ok = True
    for mult, exp in EXPECT.items():
        base = value(mult)
        row = (base, base - value(mult, {"b": 3}), base - value(mult, {"c": 2}),
               base - value(mult, LINK_BC_CAP=1750), base - value(mult, HANDLE_CAP_B=1250),
               base - value(mult, LINK_BC_CAP=1750, HANDLE_CAP_B=1250))
        cross = row[5] - row[3] - row[4]
        print(f"demand {mult}x: optimum {row[0]:,.0f}; one more track at b {row[1]:,.0f}, at c {row[2]:,.0f}; "
              f"+250 cars on b-c {row[3]:,.0f}; +250 cars classified at b {row[4]:,.0f}; both {row[5]:,.0f}; cross term {cross:,.0f}")
        ok &= all(abs(a - b) < 1e-6 for a, b in zip(row, exp)) and abs(cross) < 1e-6
    print("\nCAPACITY VALUES AS IN THE PAPER" if ok else "\nMISMATCH WITH THE PAPER")
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
