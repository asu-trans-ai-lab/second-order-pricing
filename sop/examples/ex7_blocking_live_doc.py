"""Example 7 -- every number of the live document "Railroad Blocking with Second-Order Pricing" that is not in Example 6.

PART A. BARNHART, JIN AND VANCE (2000), APPENDIX B (sop/apps/bjv2000.py)
    Node O sends four commodities (2, 1, 3, 4 cars) to A, B, C, D.  Candidate blocks O-A, O-B, O-C, O-D, A-B, B-C, B-D;
    O may build 2 blocks, A and B one each.  Cost = car handlings.  Column form: 25 columns (9 paths, 16 block sets),
    7 rows D, 14 forcing rows E (disaggregate) or 7 (aggregate), no rows H.
    * optimum 17; LP with disaggregate rows 17 (integral); LP with aggregate rows 10.
    * root LP prices (rows (2)): all six positive prices sit on blocks out of O, and each of O's four blocks is worth
      sum_k lambda = 6 to the yard;  L(mu*) = 17.
    * node 2 under the aggregate rows (O does not build O-C): z = 13, one price (3) on the row of O-C; with U = 19,
      Corollary 1 gives rho = 2(19 - 1 - 13) = 10 and the joint minimum q = 17 with r = 0.
PART B. THE FOUR-YARD LINE AT 1.0x (sop/apps/blocking4.py), the figures of models 6 and 7
    * a stalled plan at the certifying rho: 572,335.66; it differs from the optimum in six subunits; the best move of
      k = 1..6 of them toward the optimum costs 616,482 / 683,477 / 623,199 / 597,990 / 573,990 / 556,000;
      no move of any three subunits (all their columns) improves it.
    * the children of four layers, each re-priced: a->d (inf, 599,500, inf, 556,000, 1,442,500); yard b's block set
      (1,442,500, 556,000, 599,500, inf); yard c builds c-d (546,179, 599,500); a->c (inf, 513,508, 599,500).
PART C. HUB SECOND DIFFERENCES (Hubs section): Delta^2 V = V(1,1) - V(1,0) - V(0,1) + V(0,0), V(si, sj) the least
    plan cost with commodity i served (1) or not (0), the rest re-optimized:
      a->c & b->c: -118,500 at 1.0x, +inf at 2.0x;  b->d & c->d: -inf / +264,000;  a->d & b->d: -inf / -inf;
      a->b & c->d: 0 / +34,500.
PART D. SERVICE NETWORK DESIGN (sop/apps/snd_pairs.py), a teaching instance in the format of Boland, Hewitt, Marshall
    and Savelsbergh (2017): V(S) for the 8 sets of three shipments, 0, 380, 380, 380, 500, 760, 380, 760; second
    differences k1&k2 -260 (0 with k3), k2&k3 -380 (-120 with k1), k1&k3 0 (+260 with k2).  And the Theorem 1 example
    of Hewitt and Lehuede (2023): sizes 50, 25, 40, capacity 100: a pair alone -1 vehicle, with the third +1; pruned.
PART E. EXAMPLE 1 OF HEWITT AND LEHUEDE (SNSP, IJOC in press), in the time-expanded writing (sop/apps/snsp_ex1.py):
    LP 4.55 = L(mu*), optimum 7; augmented bound at the LP prices 6.1075 at 1% of the threshold, 7 with r = 0 from 5%.

RUN
    cd code && python3 -m sop.examples.ex7_blocking_live_doc      (under a minute)
"""
import itertools, math
import numpy as np
from sop.core import dw_lp, exact, lagrangian, joint_min, al_value
from sop.apps import bjv2000, blocking4, snd_pairs, snsp_ex1
from sop.examples import check, summary

INF = math.inf


def bjv_part(log):
    P = bjv2000.build(forcing="disaggregate")
    check("BJV columns", len(P.cols), 25, log=log); check("BJV forcing rows (disaggregate)", len(P.R), 14, log=log)
    v = exact(P)[0]; z, lam, mu = dw_lp(P); L = lagrangian(P, mu)[0]
    check("BJV optimum", v, 17, log=log); check("BJV LP, rows (2)", round(z, 6), 17, log=log)
    check("BJV L(mu*)", round(L, 6), 17, log=log)
    pos = {P.R[i][1]: round(m, 6) for i, m in enumerate(mu) if m > 1e-9}
    check("BJV root prices", pos, {"f:1:OA": 6, "f:2:OB": 1, "f:3:OB": 3, "f:3:OC": 6, "f:4:OB": 2, "f:4:OD": 6}, log=log)
    for blk in ("OA", "OB", "OC", "OD"):
        check(f"BJV value of block {blk} to yard O", sum(m for r, m in pos.items() if r.endswith(":" + blk)), 6, log=log)
    A = bjv2000.build(forcing="aggregate")
    check("BJV LP, rows (2')", round(dw_lp(A)[0], 6), 10, log=log)
    allowed = {k: [j for j in A.by_k[k] if not (k == "yard O" and "OC" in A.cols[j].name)] for k in A.subunits}
    z2, _, mu2 = dw_lp(A, allowed=allowed)
    check("node 2 linear bound", round(z2, 6), 13, log=log)
    rho = 2 * (19 - 1 - 13)
    check("node 2 rho (Corollary 1)", rho, 10, log=log)
    q, sel, _ = joint_min(A, mu2, rho, allowed=allowed)
    r = A.residual(sel, mu2, rho)
    check("node 2 joint minimum q", round(q, 6), 17, log=log)
    check("node 2 minimizer has r = 0", bool(np.all(np.abs(r) < 1e-9)), True, log=log)


def four_yard_part(log):
    P = blocking4.build(1.0); z, lam, mu = dw_lp(P); v, vs, _ = exact(P); L = lagrangian(P, mu)[0]
    rho = 2 * (v - L) + 1
    name = {P.cols[j].name: j for j in range(len(P.cols))}
    stuck = ['ab:ab', 'ac:ab+bc', 'ad:ab+bd', 'bc:unserved', 'bd:bd', 'cd:unserved', 'a:ab', 'b:bd', 'c:none']
    st = {P.cols[name[n]].k: n for n in stuck}; opt = {P.cols[j].k: P.cols[j].name for j in vs}
    base = [name[st[k]] for k in P.subunits]; idx = {k: i for i, k in enumerate(P.subunits)}
    check("stalled plan value", round(al_value(P, base, mu, rho), 2), 572335.66, tol=0.01, log=log)
    diff = [k for k in P.subunits if st[k] != opt[k]]
    check("subunits that differ from the optimum", diff, ['kad', 'kbc', 'kbd', 'kcd', 'yard b', 'yard c'], log=log)
    want = {1: 616482, 2: 683477, 3: 623199, 4: 597990, 5: 573990, 6: 556000}
    for k in range(1, 7):
        best = min(al_value(P, [name[opt[s]] if s in sub else base[idx[s]] for s in P.subunits], mu, rho)
                   for sub in itertools.combinations(diff, k))
        check(f"best move of {k} subunits", round(best), want[k], log=log)
    v0 = al_value(P, base, mu, rho); improving = False
    for trip in itertools.combinations(range(len(P.subunits)), 3):
        for combo in itertools.product(*[P.by_k[P.subunits[t]] for t in trip]):
            s = base.copy()
            for t, j in zip(trip, combo): s[t] = j
            if al_value(P, s, mu, rho) < v0 - 1e-6: improving = True; break
        if improving: break
    check("an improving move of three subunits exists", improving, False, log=log)
    base_allowed = {k: list(P.by_k[k]) for k in P.subunits}
    r = lambda x: INF if x == INF else round(x)
    for layer, want_kids in (("kad", [INF, 599500, INF, 556000, 1442500]), ("yard b", [1442500, 556000, 599500, INF]),
                             ("kac", [INF, 513508, 599500])):
        kids = [r(dw_lp(P, {**base_allowed, layer: [j]})[0]) for j in base_allowed[layer]]
        check(f"children of layer {layer}", kids, want_kids, log=log)
    yes = [j for j in base_allowed["yard c"] if "cd" in P.cols[j].name.split(":")[1].split("+")]
    kids = [r(dw_lp(P, {**base_allowed, "yard c": yes})[0]),
            r(dw_lp(P, {**base_allowed, "yard c": [j for j in base_allowed["yard c"] if j not in yes]})[0])]
    check("children of layer yard c builds c-d", kids, [546179, 599500], log=log)


def hub_part(log):
    def V(P, i, si, j, sj):
        allowed = {k: list(P.by_k[k]) for k in P.subunits}
        for k, s in ((i, si), (j, sj)):
            allowed[k] = [c for c in P.by_k[k] if ("unserved" in P.cols[c].name) != bool(s)]
        val = exact(P, allowed=allowed)[0]
        return INF if val is None or val != val else val
    def d2(P, i, j):
        a, b, c, d = V(P, i, 1, j, 1), V(P, i, 1, j, 0), V(P, i, 0, j, 1), V(P, i, 0, j, 0)
        if a == INF: return INF
        val = a - b - c + d
        return val if math.isinf(val) else round(val)
    want = {("kac", "kbc"): (-118500, INF), ("kbd", "kcd"): (-INF, 264000), ("kad", "kbd"): (-INF, -INF),
            ("kab", "kcd"): (0, 34500)}
    for mult, col in ((1.0, 0), (2.0, 1)):
        P = blocking4.build(mult)
        for (i, j), w in want.items():
            check(f"Delta2 V {i}&{j} at {mult:g}x", d2(P, i, j), w[col], log=log)


def snd_part(log):
    import itertools
    ks = list(snd_pairs.SHIP)
    val = {S: snd_pairs.V(S) for r in range(4) for S in itertools.combinations(ks, r)}
    check("SND V(S) for all 8 sets", [val[S] for S in val], [0, 380, 380, 380, 500, 760, 380, 760], log=log)
    def d2(i, j, ctx=()):
        g = lambda *a: val[tuple(sorted(set(a) | set(ctx), key=ks.index))]
        return g(i, j) - g(i) - g(j) + g()
    for (i, j, c), w in {("k1", "k2", ()): -260, ("k1", "k2", ("k3",)): 0, ("k2", "k3", ()): -380, ("k2", "k3", ("k1",)): -120,
                         ("k1", "k3", ()): 0, ("k1", "k3", ("k2",)): 260}.items():
        check(f"SND Delta2 {i}&{j}" + (f" with {c[0]}" if c else ""), d2(i, j, c), w, log=log)
    # Hewitt and Lehuede (2023), Theorem 1 example: sizes 50, 25, 40, vehicle capacity 100, s = ceil(sum q / u)
    q = {"k1": 50, "k2": 25, "k3": 40}
    s_ = lambda *ks: math.ceil(sum(q[k] for k in ks) / 100)
    check("HL2023 Delta2 k1&k2 alone (vehicles)", s_("k1", "k2") - s_("k1") - s_("k2") + s_(), -1, log=log)
    check("HL2023 Delta2 k1&k2 with k3 (vehicles)", s_("k1", "k2", "k3") - s_("k1", "k3") - s_("k2", "k3") + s_("k3"), 1, log=log)
    check("HL2023 pruning: s(k1,k2,k3) = s(k1,k2) + s(k3)", s_("k1", "k2", "k3") == s_("k1", "k2") + s_("k3"), True, log=log)


def snsp_part(log):
    z, mu = snsp_ex1.lp(); v = snsp_ex1.optimum(); L = snsp_ex1.joint_min(mu, 0.0)[0]
    check("SNSP Ex.1 LP of the time-expanded writing", round(z, 4), 4.55, tol=1e-4, log=log)
    check("SNSP Ex.1 L(mu*)", round(L, 4), 4.55, tol=1e-4, log=log)
    check("SNSP Ex.1 optimum", v, 7, log=log)
    thr = 2 * (v - L)
    q1, _, r1 = snsp_ex1.joint_min(mu, 0.01 * thr)
    check("SNSP Ex.1 augmented bound at 1% of the threshold", round(q1, 4), 6.1075, tol=1e-4, log=log)
    q5, _, r5 = snsp_ex1.joint_min(mu, 0.05 * thr)
    check("SNSP Ex.1 augmented bound at 5%", round(q5, 4), 7, tol=1e-4, log=log)
    check("SNSP Ex.1 certificate at 5% (r = 0)", r5 == 0, True, log=log)


def main():
    log = []
    print("Part A: Barnhart, Jin and Vance (2000), Appendix B"); bjv_part(log)
    print("Part B: the four-yard line at 1.0x, stalled plan and layers"); four_yard_part(log)
    print("Part C: second differences at the hub"); hub_part(log)
    print("Part D: service network design, three shipments"); snd_part(log)
    print("Part E: Example 1 of Hewitt and Lehuede (SNSP)"); snsp_part(log)
    return summary("Example 7", log)


if __name__ == "__main__":
    main()
