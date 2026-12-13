"""Worked examples for the paper "Second-Order Pricing" (V2) and the proof document.

Each example is one small instance that can be checked by hand, run in a second, and compared line by line with the
paper.  Run from the `code` folder:

    python3 -m sop.examples.ex1_amo_bound
    python3 -m sop.examples.ex2_gap_two_states_and_layers
    python3 -m sop.examples.ex3_tsp_as_qap
    python3 -m sop.examples.ex4_pdp_stall
    python3 -m sop.examples.ex5_identical_fleet
    python3 -m sop.examples.run_all          # all five, and a MATCH/DIFFER line per paper number

Every script prints the numbers the paper quotes next to the numbers it computes, and ends with
"all N paper numbers match" or lists the ones that differ.  See README.md in this folder.
"""


def check(label, got, want, tol=1e-6, log=None):
    """print one comparison line 'paper says / computed' and return True if they agree."""
    ok = (got == want) if not isinstance(want, (int, float)) or isinstance(want, bool) else (got == want or abs(got - want) <= tol)
    line = f"  [{'MATCH ' if ok else 'DIFFER'}] {label}: paper {want}, computed {got}"
    print(line)
    if log is not None:
        log.append((label, ok))
    return ok


def summary(name, log):
    bad = [l for l, ok in log if not ok]
    if bad:
        print(f"\n{name}: {len(bad)} of {len(log)} paper numbers differ: {bad}")
    else:
        print(f"\n{name}: all {len(log)} paper numbers match")
    return not bad
