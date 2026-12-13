"""The Lagrangian bound of Barnhart, Jin and Vance (2000) beside the bounds of Table 9, on the same two RAS regions.

Same model as ras_small.py (Table 9 of V7.3): sequences x, blocks y, rows D (one sequence per car flow), E (forcing,
minimum volume, cars handled at a hub) and T (tracks per yard).  BJV relax the forcing rows and solve a shortest path
per car flow and a block selection per yard, with subgradient optimization.  Here every E row is dualized, D stays in
the car flows' choice and T in the yards' choice (Model.lagrangian).  Both subproblems have the integrality property,
so the best Lagrangian bound equals the LP bound z (Geoffrion 1974); subgradient steps approach it from below.
The inequalities BJV add to one subproblem are not reproduced: their text was not at hand.

Subgradient: from mu = 0, step lam (U - L)/||g||^2 with U = v (the bound's target; in use an incumbent), lam = 2 halved
after 30 steps without improvement, 1,000 steps (Held, Wolfe and Crowder 1974; Fisher 1981).  Each row is scaled by
its largest coefficient, and a component with price 0 on a slack row is left out of the step (Fisher 1981). Without the
scaling the minimum-volume rows, slack by thousands of cars, swamp the forcing rows and the best L stays 1.0% (AL6) and
3.4% (GA5) below z; with it the best L reaches z.

Branching: the yard of interest of ras_small.layer_tree, the yard picked by the node's LP in all three trees, so the
trees differ only in the bound at a node: (a) z, the LP bound of branch-and-price; (b) the subgradient Lagrangian bound,
warm-started from the parent's prices; (c) max(z, q) at 1% of rho*, Table 9.
Usage: python3 ras_lagrangian.py AL6     (or GA5)
"""
import sys, os, math, time, itertools, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ras_small import Small, SMALL


def lagr(S, mu, yfix):
    """L(mu) with the blocks in yfix fixed: car flows take their least priced sequence, yards their negative blocks."""
    m = S.m
    red = m.c + m.E.T @ mu
    x = np.zeros(m.n)
    for seqs in S.seqs_of_k:
        x[min(seqs, key=lambda j: red[j])] = 1
    rb = red[m.nS:]
    T = m.T.tocsr(); tracked = np.zeros(m.nB, bool)
    for r in range(T.shape[0]):
        cols = T.indices[T.indptr[r]:T.indptr[r + 1]] - m.nS
        tracked[cols] = True
        room = int(m.tb[r]) - sum(1 for b in cols if yfix.get(b) == 1)
        for b in cols:
            if b in yfix: x[m.nS + b] = yfix[b]
        free = [b for b in cols if b not in yfix and rb[b] < 0]
        free.sort(key=lambda b: rb[b])
        for b in free[:max(room, 0)]: x[m.nS + b] = 1
    for b in np.nonzero(~tracked)[0]:
        x[m.nS + b] = yfix.get(b, 1 if rb[b] < 0 else 0)
    return float(red @ x - mu @ m.b), x


def subgradient(S, U, yfix=None, mu0=None, steps=1000, lam0=2.0, patience=30, scale=True):
    """Each row is divided by its largest coefficient (a forcing row by 1, a minimum-volume row by the block's minimum,
    a hub row by its largest car flow), so that one step moves every kind of row alike; prices are returned unscaled."""
    m = S.m; yfix = yfix or {}
    E = m.E.tocsr()
    s = np.array([np.abs(E.data[E.indptr[r]:E.indptr[r + 1]]).max() if E.indptr[r + 1] > E.indptr[r] else 1.0
                  for r in range(m.m)]) if scale else np.ones(m.m)
    nu = np.zeros(m.m) if mu0 is None else mu0 * s          # nu = s * mu, the price of the scaled row
    best, best_mu, lam, stall, hist = -math.inf, nu / s, lam0, 0, []
    for it in range(steps):
        L, x = lagr(S, nu / s, yfix)
        if L > best + 1e-9: best, best_mu, stall = L, nu / s, 0
        else:
            stall += 1
            if stall >= patience: lam, stall = lam / 2, 0
        hist.append(best)
        g = (m.E @ x - m.b) / s
        g[(nu <= 0) & (g < 0)] = 0.0              # a row at price 0 that is slack cannot move: leave it out of the step
        gg = float(g @ g)
        if gg < 1e-12 or best >= U - 1e-6: break
        nu = np.maximum(0.0, nu + lam * (U - L) / gg * g)
    return best, best_mu, hist


def tree(S, v, rho, z0, mu0, x0, kind, max_layers=5):
    """kind: 'lp' (z), 'lag' (subgradient L), 'asu' (max(z, q) at rho).  Same yard rule as ras_small.layer_tree."""
    tol = 1e-6 * v
    def bound(zc, muc, yfix, mu_parent):
        if kind == "lp": return zc, None
        if kind == "lag":
            L, mu_b, _ = subgradient(S, v, yfix, mu_parent, steps=300)
            return L, mu_b
        qc = S.joint_min(muc, rho, yfix=yfix, ub=v + tol)[0]
        return max(zc, min(qc, v)), None
    b0, mub0 = bound(z0, mu0, {}, None)
    open_ = [dict(yfix={}, bound=b0, x=x0, mu=mub0)] if b0 < v - tol else []
    rows, lps = [(0, "-", 1, len(open_), b0, 100 * (v - b0) / v)], 1
    for layer in range(1, max_layers + 1):
        if not open_: break
        made, nxt, names = 0, [], set()
        for nd in open_:
            fixed = {a for a in S.yards if all(b in nd["yfix"] for b in S.yard_blocks[a])}
            free = [a for a in S.yards if a not in fixed]
            if not free: continue
            ylp = nd["x"][S.nS:]
            yard = max(free, key=lambda a: sum(min(ylp[b], 1 - ylp[b]) for b in S.yard_blocks[a]))
            names.add(yard); bl = S.yard_blocks[yard]
            for bits in itertools.product((0, 1), repeat=len(bl)):
                yfix = dict(nd["yfix"]); yfix.update(zip(bl, bits)); made += 1; lps += 1
                zc, muc, xc = S.lp(yfix)
                if zc >= v - tol: continue
                bc, mub = bound(zc, muc, yfix, nd["mu"])
                if bc < v - tol: nxt.append(dict(yfix=yfix, bound=bc, x=xc, mu=mub))
        lo = min([nd["bound"] for nd in nxt], default=v)
        rows.append((layer, ",".join(str(a) for a in sorted(names)), made, len(nxt), lo, 100 * (v - lo) / v))
        print(f"    {kind:3s} layer {layer}: yard(s) {sorted(names)}, children {made}, open {len(nxt)}, "
              f"gap left {100 * (v - lo) / v:.3f}%")
        open_ = nxt
    return rows, lps


if __name__ == "__main__":
    key = sys.argv[1] if len(sys.argv) > 1 else "AL6"
    S = Small(key); m = S.m
    v = float(m.mip(time_limit=600)["v"])
    z, mu_lp, x0 = S.lp()
    print(f"{key}: {SMALL[key][0]}; v = {v:,.0f}, z = {z:,.0f}, gap {100 * (v - z) / v:.2f}%")
    L_lp, _ = lagr(S, mu_lp, {})
    print(f"  L at the LP prices = {L_lp:,.1f} (z = {z:,.1f})")
    t = time.time(); L, _, hist = subgradient(S, v)
    reach = {p: next((i + 1 for i, h in enumerate(hist) if h >= z - p * (z - 0)), None) for p in (0.01, 0.001)}
    first = lambda f: next((i + 1 for i, h in enumerate(hist) if h >= z - f * z), None)
    print(f"  subgradient from mu = 0: best L = {L:,.1f} after {len(hist)} steps ({time.time() - t:.1f} s); "
          f"gap left {100 * (v - L) / v:.2f}%; below z by {100 * (z - L) / z:.3f}% of z; "
          f"within 1% of z at step {first(0.01)}, within 0.1% at step {first(0.001)}")
    thr = 2 * (v - z)
    out = dict(region=key, v=v, z=z, L_at_lp=L_lp, L_subgradient=L, steps=len(hist))
    for kind in ("lp", "lag", "asu"):
        t = time.time(); rows, lps = tree(S, v, 0.01 * thr, z, mu_lp, x0, kind)
        print(f"  tree with bound '{kind}': {len(rows) - 1} layers, {lps} LPs, gap left {rows[-1][5]:.3f}% "
              f"({time.time() - t:.1f} s)")
        out[f"tree_{kind}"] = dict(rows=rows, lps=lps)
    json.dump(out, open(os.path.join(HERE, f"ras_lagrangian_{key}.json"), "w"), indent=1, default=float)
