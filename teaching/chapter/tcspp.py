"""Every number of the teaching chapter on the time constrained shortest path problem (TCSPP).

The network is that of Desrosiers et al., Branch-and-Price (2026), Figure 6.2 (also Ahuja, Magnanti and
Orlin 1993, Figure 16.1, there with the limit 10): go from node 1 to node 6 within 14 time units.
A path is written as its node string, as in the book: 1256 is the path 1-2-5-6.

Sign convention.  The book prices the time constraint with pi7 <= 0 and writes LR(pi7) = min c_p + (14 - t_p) pi7.
Here mu = -pi7 >= 0, and the residual of a path is r = t_p + s - 14 with an integer slack s >= 0, so
    z_LR(mu)     = min_p  c_p + mu r                     (s = 0 is best when mu >= 0)
    z_AU(mu,rho) = min_{p, s}  c_p + mu r + rho r^2       (the square has no factor 1/2)

Run:  python3 -I tcspp.py            prints every table of the chapter and writes tcspp_numbers.json
No package beyond the Python standard library is needed; fractions keep every number exact.
"""
import json
import os
from fractions import Fraction as F

# arc (i, j): (cost c_ij, time t_ij), Figure 6.2 of the book
ARCS = {(1, 2): (1, 10), (1, 3): (10, 3), (2, 4): (1, 1), (2, 5): (2, 3), (3, 2): (1, 2),
        (3, 4): (5, 7), (3, 5): (12, 3), (4, 5): (10, 1), (4, 6): (1, 7), (5, 6): (2, 2)}
ORIGIN, DEST, LIMIT = 1, 6, 14
BOOK_ORDER = ["1246", "1256", "12456", "13246", "13256", "132456", "1346", "13456", "1356"]
NICK = {"1246": "L'", "1256": "L", "13246": "O", "13256": "E"}   # names used in the paper
Z_IP = 13          # path 13246, checked below by enumeration
UB_BOOK = 15       # incumbent of the book's Illustration 6.6 (path 13256)
SMAX = 40          # largest slack tried; a larger slack only moves r further from 0


def paths():
    """All paths from node 1 to node 6, by depth-first search: {name: (cost, time)}."""
    out, succ = {}, {}
    for (i, j) in ARCS:
        succ.setdefault(i, []).append(j)

    def dfs(v, seq, c, t):
        if v == DEST:
            out["".join(map(str, seq))] = (c, t)
            return
        for w in succ.get(v, []):
            if w not in seq:
                cij, tij = ARCS[(v, w)]
                dfs(w, seq + [w], c + cij, t + tij)
    dfs(ORIGIN, [ORIGIN], 0, 0)
    return {p: out[p] for p in BOOK_ORDER}


P = paths()


def lp():
    """The master LP min sum c lambda, sum t lambda <= 14, sum lambda = 1: an optimal basis holds at most two paths."""
    best = None
    for a in P:
        for b in P:
            (ca, ta), (cb, tb) = P[a], P[b]
            if a == b or ta == tb:
                cand = [(F(1), a)] if ta <= LIMIT else []
            elif (ta - LIMIT) * (tb - LIMIT) < 0:          # one late, one early: mix to meet the limit exactly
                w = F(tb - LIMIT, tb - ta)
                cand = [(w, a), (1 - w, b)]
            else:
                continue
            if not cand:
                continue
            z = sum(w * P[p][0] for w, p in cand)
            if best is None or z < best[0]:
                best = (z, cand)
    z, mix = best
    # the price mu = slope of the chord through the two basic paths
    if len(mix) == 2:
        (_, a), (_, b) = mix
        mu = F(P[a][0] - P[b][0], P[b][1] - P[a][1])
    else:
        mu = F(0)
    return z, mix, mu


def r_of(t, s=0):
    return t + s - LIMIT


def zlr(mu):
    """Lagrangian bound and its minimizers."""
    vals = {p: c + mu * r_of(t) for p, (c, t) in P.items()}
    z = min(vals.values())
    return z, [p for p in P if vals[p] == z]


def best_slack(c, t, mu, rho, continuous=False):
    """Least c + mu r + rho r^2 over r = t + s - 14, s >= 0 (integer slack, or continuous for the exercise)."""
    lo = r_of(t)
    if continuous:
        r = max(F(lo), F(-mu) / (2 * rho)) if rho > 0 else F(lo)
        return c + mu * r + rho * r * r, r
    v, _, r = min((c + mu * (lo + s) + rho * (lo + s) ** 2, abs(lo + s), lo + s) for s in range(SMAX + 1))
    return v, r          # on a tie, the residual nearest 0


def zau(mu, rho, continuous=False):
    vals = {p: best_slack(c, t, mu, rho, continuous) for p, (c, t) in P.items()}
    z = min(v for v, _ in vals.values())
    return z, [(p, vals[p][1]) for p in P if vals[p][0] == z], vals


def threshold_exact(mu):
    """Smallest rho with z_AU(mu, rho) >= z_IP: every (path, residual) choice with r != 0 must cost at least z_IP."""
    need = F(0)
    for p, (c, t) in P.items():
        for s in range(SMAX + 1):
            r = r_of(t, s)
            if r != 0 and c + mu * r < Z_IP:
                need = max(need, F(Z_IP - c - mu * r, r * r))
    return need


def zlr_breakpoints():
    """Breakpoints of the concave piecewise-linear z_LR(mu) on mu >= 0, with the path that attains each piece."""
    cands = sorted({F(P[a][0] - P[b][0], P[b][1] - P[a][1]) for a in P for b in P
                    if P[a][1] != P[b][1] and F(P[a][0] - P[b][0], P[b][1] - P[a][1]) > 0})
    bps = [m for m in cands if len(zlr(m)[1]) > 1]
    pieces = []
    edges = [F(0)] + bps + [bps[-1] + 2]
    for lo, hi in zip(edges[:-1], edges[1:]):
        pieces.append((lo, hi if hi != edges[-1] else None, zlr((lo + hi) / 2)[1][0]))
    return bps, pieces


def labels():
    """Forward label setting on (node, time used): the least cost to reach each node at each time.
    The square is a function of the time used at node 6 only, so pricing with it adds no state:
    it is the time resource of the SPPRC (book, Chapter 5) with a terminal cost."""
    lab = {(ORIGIN, 0): (0, None)}
    order = [1, 3, 2, 4, 5, 6]          # a topological order of the network
    for v in order:
        for (node, tm), (c, _) in sorted(lab.items()):
            if node != v:
                continue
            for (i, j), (cij, tij) in ARCS.items():
                if i == v:
                    key = (j, tm + tij)
                    if key not in lab or c + cij < lab[key][0]:
                        lab[key] = (c + cij, (v, tm))
    at_dest = {tm: c for (node, tm), (c, _) in lab.items() if node == DEST}
    return lab, dict(sorted(at_dest.items()))


def path_of(lab, node, tm):
    seq = []
    key = (node, tm)
    while key is not None:
        seq.append(key[0])
        key = lab[key][1]
    return "".join(map(str, reversed(seq)))


def two_travelers(mu, rho):
    """Two travelers share 28 time units (paper, Figure 6): each pair priced and squared on its joint residual."""
    rows = []
    for a in P:
        for b in P:
            if a > b:
                continue
            c = P[a][0] + P[b][0]
            t = P[a][1] + P[b][1]
            lo = t - 2 * LIMIT
            v, r = min((c + mu * (lo + s) + rho * (lo + s) ** 2, lo + s) for s in range(2 * SMAX))
            rows.append((a, b, c, t, c + mu * lo, v, r))
    return rows


def other_limit(T):
    """The same network with another limit T (Ahuja, Magnanti and Orlin use 10): optimum, Lagrangian top and its minimizers."""
    feas = {p: c for p, (c, t) in P.items() if t <= T}
    zstar = min(feas.values())
    lines = {p: (c, t - T) for p, (c, t) in P.items()}
    cands = sorted({F(0)} | {F(ca - cb, sb - sa) for (ca, sa) in lines.values() for (cb, sb) in lines.values()
                             if sa != sb and F(ca - cb, sb - sa) > 0})
    val = lambda m: min(c + m * sl for c, sl in lines.values())
    top = max(val(m) for m in cands)
    arg = [m for m in cands if val(m) == top]
    mid = (arg[0] + arg[-1]) / 2 if len(arg) > 1 else arg[0]
    mins = [p for p, (c, sl) in lines.items() if c + mid * sl == top]
    return {"T": T, "z_ip": zstar, "opt": min(feas, key=feas.get), "z_lp": top, "mu_range": [arg[0], arg[-1]],
            "minimizer_mid": mins, "residual_mid": [lines[p][1] for p in mins]}


def fmt(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{float(x):.4g}"


def main():
    out = {}
    a = other_limit(10)
    print(f"0. Limit 10 (Ahuja, Magnanti and Orlin): z_IP = {a['z_ip']} at {a['opt']}; the Lagrangian bound reaches "
          f"{fmt(a['z_lp'])} for mu in [{fmt(a['mu_range'][0])}, {fmt(a['mu_range'][1])}]; inside that range its minimizer is "
          + ", ".join(f"{p} (r = {r})" for p, r in zip(a["minimizer_mid"], a["residual_mid"])) + ": feasible, with mu r = 0, so optimal")
    out["limit10"] = {"z_ip": a["z_ip"], "opt": a["opt"], "z_lp": float(a["z_lp"]), "mu_range": [float(x) for x in a["mu_range"]],
                      "minimizer_mid": a["minimizer_mid"], "residual_mid": a["residual_mid"]}
    print()
    print("1. The nine paths (book Table 6.2), residual r = t - 14")
    print(f"   {'path':>7} {'name':>4} {'cost':>5} {'time':>5} {'r':>4}")
    for p, (c, t) in P.items():
        print(f"   {p:>7} {NICK.get(p, ''):>4} {c:>5} {t:>5} {t - LIMIT:>4}")
    out["paths"] = [{"path": p, "name": NICK.get(p, ""), "cost": c, "time": t, "r": t - LIMIT} for p, (c, t) in P.items()]
    feas = {p: c for p, (c, t) in P.items() if t <= LIMIT}
    assert min(feas.values()) == Z_IP and min(feas, key=feas.get) == "13246"

    z, mix, mu_lp = lp()
    print(f"\n2. The master LP: z_LP = {fmt(z)} at mu = {fmt(mu_lp)} (book pi7 = {fmt(-mu_lp)}), mixture "
          + " + ".join(f"{fmt(w)}*{p}" for w, p in mix))
    out["lp"] = {"z": float(z), "mu": float(mu_lp), "mix": [[p, float(w)] for w, p in mix]}

    bps, pieces = zlr_breakpoints()
    print("\n3. z_LR(mu), the lower envelope of nine lines c_p + mu (t_p - 14)")
    for lo, hi, p in pieces:
        c, t = P[p]
        print(f"   mu in [{fmt(lo)}, {fmt(hi) if hi is not None else 'inf'}): line of {p}: {c} {'+' if t >= LIMIT else '-'} {abs(t - LIMIT)} mu")
    print("   breakpoints mu =", ", ".join(fmt(b) for b in bps), "  values", ", ".join(fmt(zlr(b)[0]) for b in bps))
    zl = {fmt(m): fmt(zlr(F(m))[0]) for m in [0, 1, 2, 3]}
    print("   z_LR at mu = 0, 1, 2, 3:", zl)
    out["zlr"] = {"breakpoints": [float(b) for b in bps], "values": [float(zlr(b)[0]) for b in bps],
                  "pieces": [[float(lo), None if hi is None else float(hi), p] for lo, hi, p in pieces],
                  "at": {k: float(F(v)) for k, v in zl.items()}}

    print("\n4. z_AU(mu = 2, rho): the least augmented cost, its minimizer and residual (integer slack)")
    rows = []
    for rho in [0, 1, 2, 3, 4, 5, 6, F(707, 100), 7, F(808, 100), 10]:
        zz, arg, vals = zau(F(2), F(rho))
        closed = (zz - 7) / (Z_IP - 7)
        print(f"   rho = {fmt(rho):>5}: z_AU = {fmt(zz):>5}  gap closed {float(closed):6.1%}  minimizer "
              + ", ".join(f"{p} (r = {r})" for p, r in arg))
        rows.append({"rho": float(rho), "z": float(zz), "closed": float(closed), "argmin": [[p, r] for p, r in arg],
                     "cost": {p: float(v) for p, (v, _) in vals.items()}, "res": {p: r for p, (_, r) in vals.items()}})
    out["zau_mu2"] = rows

    print("\n   Table 2: each path's least augmented cost at mu = 2 (residual chosen in brackets)")
    grid = [0, 2, 4, 6, F(808, 100)]
    print("   " + f"{'path':>7}" + "".join(f"{'rho=' + fmt(g):>16}" for g in grid))
    per = {}
    for p_, (c, t) in P.items():
        cells = [best_slack(c, t, F(2), F(g)) for g in grid]
        per[p_] = [[float(v), r] for v, r in cells]
        print("   " + f"{p_:>7}" + "".join(f"{fmt(v) + ' [' + str(r) + ']':>16}" for v, r in cells))
    out["table2"] = {"rho": [float(g) for g in grid], "rows": per}

    print("\n5. The threshold: rho*(mu) = (z_IP - z_LR(mu)) / delta^2 with delta = 1, and the least rho that reaches 13")
    th = []
    for m in [0, F(1, 2), F(2, 3), 1, F(3, 2), 2, F(5, 2), 3, 4]:
        zl_m = zlr(F(m))[0]
        th.append({"mu": float(m), "zlr": float(zl_m), "rho_star": float(Z_IP - zl_m), "rho_exact": float(threshold_exact(F(m)))})
        print(f"   mu = {fmt(m):>4}: z_LR = {fmt(zl_m):>4}  rho* = {fmt(Z_IP - zl_m):>4}  least rho = {fmt(threshold_exact(F(m)))}")
    out["threshold"] = th

    lab, at6 = labels()
    print(f"\n6. Label setting on (node, time): {len(lab)} labels; least cost at node 6 by time used")
    print("   " + "  ".join(f"t={tm}: {c} ({path_of(lab, 6, tm)})" for tm, c in at6.items()))
    term = []
    for tm, c in at6.items():
        v, r = best_slack(c, tm, F(2), F(6))
        term.append({"time": tm, "cost": c, "path": path_of(lab, 6, tm), "r": r, "terminal": float(v - c), "total": float(v)})
    print("   with the terminal cost 2 r + 6 r^2 (best slack): " + ", ".join(f"t={x['time']}: {fmt(x['total'])}" for x in term))
    pareto = [x for x in term if not any(y["time"] <= x["time"] and y["cost"] <= x["cost"] and y is not x
                                         and (y["time"], y["cost"]) != (x["time"], x["cost"]) for y in term)]
    print("   labels at node 6 not dominated in (time, cost): " + ", ".join(f"t={x['time']}: {x['cost']}" for x in pareto))
    out["labels_pareto6"] = [[x["time"], x["cost"], x["path"]] for x in pareto]
    out["labels"] = {"count": len(lab), "per_node": {n: sum(1 for (v, _) in lab if v == n) for n in range(1, 7)},
                     "at6": term}

    rho_ub = F(101, 100) * (UB_BOOK - zlr(F(2))[0])
    zz, arg, _ = zau(F(2), rho_ub)
    print(f"\n7. The penalty from the book's incumbent UB = {UB_BOOK} (path 13256): rho = 1.01 (15 - 7) / 1 = {fmt(rho_ub)}")
    print(f"   z_AU = {fmt(zz)}, minimizer " + ", ".join(f"{p} (r = {r})" for p, r in arg)
          + ("  -> zero residual and a unique minimizer: a certificate" if len(arg) == 1 and arg[0][1] == 0 else ""))
    out["ub_rule"] = {"ub": UB_BOOK, "rho": float(rho_ub), "z": float(zz), "argmin": [[p, r] for p, r in arg]}

    for ub in [10, 14, 24]:          # 10: an incumbent from a sibling, below this node's optimum
        rr = F(101, 100) * (ub - 7)
        z2, a2, _ = zau(F(2), rr)
        print(f"   with UB = {ub}: rho = {fmt(rr)}, z_AU = {fmt(z2)}, minimizer " + ", ".join(f"{p} (r = {r})" for p, r in a2))
        out[f"ub_rule_{ub}"] = {"rho": float(rr), "z": float(z2), "argmin": [[p, r] for p, r in a2]}
    print("   z_AU(rho, mu = 1) at rho = 0, 2, 4, 7: " + ", ".join(fmt(zau(F(1), F(g))[0]) for g in [0, 2, 4, 7]))
    out["zau_mu1"] = {str(g): float(zau(F(1), F(g))[0]) for g in [0, 2, 4, 7]}

    print("\n8. Mixtures: the LP mixture 0.8*1256 + 0.2*13256 has average residual "
          f"{fmt(F(4, 5) * 1 + F(1, 5) * (-4))} and average squared residual {fmt(F(4, 5) * 1 + F(1, 5) * 16)};")
    print("   a penalty on the average residual leaves the bound at 7 for every rho; z_AU charges each whole path.")

    print("\n9. A continuous slack (Exercise): z_AU(2, rho) with s >= 0 real")
    cont = []
    for rho in [6, 12, 24, 100]:
        zc, argc, _ = zau(F(2), F(rho), continuous=True)
        cont.append({"rho": rho, "z": float(zc), "argmin": [[p, float(r)] for p, r in argc]})
        print(f"   rho = {rho:>3}: z_AU = {float(zc):.4f}  minimizer " + ", ".join(f"{p} (r = {fmt(r)})" for p, r in argc))
    out["continuous_slack"] = cont

    print("\n10. Two travelers sharing 28 time units, mu = 2, rho = 4 (paper Figure 6): the pairs at the LP bound 14")
    tt = two_travelers(F(2), F(4))
    low = sorted(tt, key=lambda x: (x[4], x[5]))
    for a, b, c, t, priced, v, r in low[:8]:
        print(f"   {a}+{b}: cost {c}, time {t}, priced {fmt(priced)}, augmented {fmt(v)} (r = {r})")
    out["two_travelers"] = [{"pair": [a, b], "cost": c, "time": t, "priced": float(pr), "aug": float(v), "r": r}
                            for a, b, c, t, pr, v, r in sorted(tt, key=lambda x: x[5])]
    zp = min(x[5] for x in tt)
    print(f"   least augmented cost over all pairs: {fmt(zp)}; least cost of a pair within 28: "
          f"{min(c for a, b, c, t, *_ in tt if t <= 28)}")

    out["book_tree"] = [{"node": "BB0", "rule": "root", "bound": "LB = 7"},
                        {"node": "BB1", "rule": "x13 + x32 = 0", "bound": "UB = 14"},
                        {"node": "BB2", "rule": "x13 + x32 >= 1", "bound": "LB = 9"},
                        {"node": "BB3", "rule": "x12 = 0", "bound": "LB = UB = 13"},
                        {"node": "BB4", "rule": "x12 = 1", "bound": "infeasible"}]
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "tcspp_numbers.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("\nwrote tcspp_numbers.json")


if __name__ == "__main__":
    main()
