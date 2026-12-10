"""Teams: inside a team the augmented Lagrangian, between teams the Lagrangian (prices only).
Split the subunits into teams. A row whose columns all belong to one team (an internal row) gets the price and the penalty
rho/2 r^2; a row shared by two or more teams (a cross row) gets the price only. Each team then solves its own joint minimum
(cumulative-count DP over its own internal rows), so the bound separates by team:
    L(mu) <= q_T(mu, rho) <= q_rho(mu) <= v,
one team = the joint minimum q, all singletons = L plus the self terms. Merging teams can only raise the bound.
Upper side: k-exchange (k subunits move together, the rest frozen) from random starts.
    python3 -m sop.apps.teams_bound"""
import itertools, time, numpy as np
from ..core import dw_lp, row_term, joint_min, k_exchange, al_value
from . import blocking4, bjv2000

def team_bound(P, mu, rho, teams):
    sub_of = {}
    for t, T in enumerate(teams):
        for k in T: sub_of[k] = t
    m = len(P.R); touch = [set() for _ in range(m)]
    for j, c in enumerate(P.cols):
        for i in P.load[j]: touch[i].add(sub_of[c.k])
    internal = [i for i in range(m) if len(touch[i]) == 1]
    cross = [i for i in range(m) if len(touch[i]) != 1]
    total = sum(row_term(0.0, P.rhs[i], P.sense[i], mu[i], 0.0)[0] for i in cross)   # -mu_i b_i
    states_total = 0
    for t, T in enumerate(teams):
        rows_t = [i for i in internal if touch[i] == {t}]; idx = {i: a for a, i in enumerate(rows_t)}
        states = {tuple([0.0] * len(rows_t)): 0.0}
        for k in T:
            nxt = {}
            for s, c in states.items():
                for j in P.by_k[k]:
                    s2 = list(s); c2 = c + P.cols[j].cost
                    for i, v in P.load[j].items():
                        if i in idx: s2[idx[i]] += v
                        else: c2 += mu[i] * v
                    s2 = tuple(s2)
                    if s2 not in nxt or c2 < nxt[s2]: nxt[s2] = c2
            states = nxt; states_total += len(states)
        total += min(c + sum(row_term(s[a], P.rhs[i], P.sense[i], mu[i], rho)[0] for a, i in enumerate(rows_t))
                     for s, c in states.items())
    return total, len(internal), states_total

def partitions_of_size(U, s, rng):
    u = list(U); rng.shuffle(u); return [u[i:i + s] for i in range(0, len(u), s)]

def study(name, P, v, structured, starts=40, seed=7):
    z, lam, mu = dw_lp(P); mu = np.array(mu, float); rho = 2 * (v - z) * 1.01
    q = joint_min(P, mu, rho)[0]
    out = [f"== {name}: L = {z:,.2f}, v = {v:,.0f}, rho = 1.01 x threshold = {rho:,.1f}, joint minimum q = {q:,.2f}"]
    out.append("lower side, teams (inside: augmented; between: prices only):")
    out.append(f"  {'teams':58s} {'internal rows':>13s} {'bound':>12s} {'gap closed':>10s} {'DP states':>9s}")
    U = P.subunits
    for label, teams in structured:
        b, ni, st = team_bound(P, mu, rho, teams)
        out.append(f"  {label:58s} {ni:13d} {b:12,.1f} {100 * (b - z) / (v - z):9.1f}% {st:9d}")
    rng = np.random.default_rng(seed)
    for s in range(1, len(U) + 1):
        vals = []; sts = []
        for _ in range(30):
            b, ni, st = team_bound(P, mu, rho, partitions_of_size(U, s, rng)); vals.append(b); sts.append(st)
        out.append(f"  {'random teams of size ' + str(s) + ' (30 draws: mean / best)':58s} {'':13s} {np.mean(vals):12,.1f} "
                   f"{100 * (np.mean(vals) - z) / (v - z):9.1f}% {int(np.mean(sts)):9d}   best {100 * (max(vals) - z) / (v - z):.1f}%")
    out.append("upper side, k-exchange from random starts (value of the augmented objective where it stops):")
    out.append(f"  {'k':>3s} {'reach q':>8s} {'mean above q':>13s} {'worst above q':>14s} {'s/start':>8s}")
    S = [tuple(int(rng.choice(P.by_k[k])) for k in U) for _ in range(starts)]
    for k in range(1, min(4, len(U)) + 1):
        t0 = time.time(); vals = np.array([k_exchange(P, mu, rho, s, k=k)[0] for s in S]); dt = (time.time() - t0) / len(S)
        out.append(f"  {k:3d} {100 * np.mean(vals <= q + 1e-6):7.0f}% {np.mean(vals - q):13,.1f} {np.max(vals - q):14,.1f} {dt:8.2f}")
    return out

def _first_main():
    D = blocking4.build(1.0)
    Dstruct = [("all singletons (9 teams)", [[k] for k in D.subunits]),
               ("by yard: {a, ab, ac, ad} {b, bc, bd} {c, cd}", [["yard a", "kab", "kac", "kad"], ["yard b", "kbc", "kbd"], ["yard c", "kcd"]]),
               ("{a, ab, ac} + the six that move together", [["yard a", "kab", "kac"], ["kad", "kbc", "kbd", "kcd", "yard b", "yard c"]]),
               ("one team (the joint minimum)", [list(D.subunits)])]
    B = bjv2000.build(forcing="aggregate")
    Bstruct = [("all singletons", [[k] for k in B.subunits]),
               ("by yard: {O, k1, k4} {A, k2} {B, k3}", [["yard O", "k1", "k4"], ["yard A", "k2"], ["yard B", "k3"]]),
               ("one team (the joint minimum)", [list(B.subunits)])]
    lines = study("Example D, four-yard line, demand 1.0x", D, 556000.0, Dstruct)
    lines += [""] + study("Example B, BJV Appendix B, aggregate linking (2')", B, 17.0, Bstruct)
    open("results/teams_bound.txt", "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
    return D, Dstruct, B, Bstruct

def two_level(P, mu, rho, teams):
    """Divide and combine: inside each team a DP over its own rows gives a menu {counts on the cross rows -> least cost};
    between teams a DP over the cumulative counts on the cross rows only. Exact: returns q_rho(mu) itself.
    Work: the teams' states plus the cross-row states, instead of the states over all rows."""
    sub_of = {k: t for t, T in enumerate(teams) for k in T}
    m = len(P.R); touch = [set() for _ in range(m)]
    for j, c in enumerate(P.cols):
        for i in P.load[j]: touch[i].add(sub_of[c.k])
    cross = [i for i in range(m) if len(touch[i]) > 1]; cidx = {i: a for a, i in enumerate(cross)}
    lvl1 = 0; menus = []
    for t, T in enumerate(teams):
        rows_t = [i for i in range(m) if touch[i] == {t}]; idx = {i: a for a, i in enumerate(rows_t)}
        states = {(tuple([0.0] * len(rows_t)), tuple([0.0] * len(cross))): 0.0}
        for k in T:
            nxt = {}
            for (si, sc), c in states.items():
                for j in P.by_k[k]:
                    a = list(si); b = list(sc)
                    for i, v in P.load[j].items():
                        if i in idx: a[idx[i]] += v
                        elif i in cidx: b[cidx[i]] += v
                    key = (tuple(a), tuple(b)); c2 = c + P.cols[j].cost
                    if key not in nxt or c2 < nxt[key]: nxt[key] = c2
            states = nxt; lvl1 += len(states)
        menu = {}
        for (si, sc), c in states.items():
            val = c + sum(row_term(si[a], P.rhs[i], P.sense[i], mu[i], rho)[0] for a, i in enumerate(rows_t))
            if sc not in menu or val < menu[sc]: menu[sc] = val
        menus.append(menu)
    states = {tuple([0.0] * len(cross)): 0.0}; lvl2 = 0
    for menu in menus:
        nxt = {}
        for s, c in states.items():
            for sc, val in menu.items():
                key = tuple(x + y for x, y in zip(s, sc)); c2 = c + val
                if key not in nxt or c2 < nxt[key]: nxt[key] = c2
        states = nxt; lvl2 += len(states)
    q = min(c + sum(row_term(s[a], P.rhs[i], P.sense[i], mu[i], rho)[0] for a, i in enumerate(cross)) for s, c in states.items())
    return q, len(cross), lvl1, lvl2

def tradeoff(name, P, v, structured, seed=11):
    z, lam, mu = dw_lp(P); mu = np.array(mu, float); rho = 2 * (v - z) * 1.01
    out = [f"== {name}: L = {z:,.2f}, v = {v:,.0f}, rho = 1.01 x threshold"]
    out.append(f"  {'teams':46s} {'M':>2s} {'cross rows':>10s} {'LB, cross rows priced only':>27s} {'exact two-level q':>18s} {'states (inside + between)':>26s}")
    rng = np.random.default_rng(seed); U = P.subunits
    rows = list(structured)
    for s in (2, 3, 4, 5):
        for d in range(3): rows.append((f"random teams of size {s}, draw {d + 1}", partitions_of_size(U, s, rng)))
    for label, teams in rows:
        lb = team_bound(P, mu, rho, teams)[0]; q, nc, l1, l2 = two_level(P, mu, rho, teams)
        out.append(f"  {label:46s} {len(teams):2d} {nc:10d} {lb:16,.1f} ({100 * (lb - z) / (v - z):5.1f}%) {q:18,.1f} {l1:>12,d} + {l2:<11,d}")
    return out

if __name__ == "__main__":
    D, Dstruct, B, Bstruct = _first_main(); print()
    lines = tradeoff("Example D", D, 556000.0, Dstruct) + [""] + tradeoff("Example B (aggregate linking)", B, 17.0, Bstruct)
    open("results/teams_tradeoff.txt", "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
