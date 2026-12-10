"""Section 5: a RAS region with five yards, solved two ways.

  Way 1, the reference: HiGHS on the 0-1 program (Model.mip), for v.
  Way 2, ours: one LP for the prices (the master LP); the joint minimum q_rho(mu) computed exactly by our own
         depth-first search over commodities, no mixed-integer solver; a minimizer with r = 0 is a certificate.
         Then branching on a yard of interest, layer by layer: one child per block set the yard may build, each child
         re-priced by its own LP, its bound max(z_child, q_child) at the root's penalty.

Inside the search, the blocks are solved exactly once the sequences are fixed: each block's forcing rows and its
minimum-volume row involve only y_b and the sequences on b. Hub rows (handling) are kept exactly. Track rows do not bind
in these regions (checked). Lower bound at a node: the cost of the commodities fixed so far, the least cost of the rest,
and for each block and hub the least value its rows can still take (every row term is nondecreasing in its row
activity, so the least value is at the least reachable activity).
Usage: python3 ras_small.py AL6     (or GA5)
"""
import sys, time, json, itertools, math, os
import numpy as np
import scipy.sparse as sp
from scipy.optimize import linprog
HERE = os.path.dirname(os.path.abspath(__file__))
RAS = os.environ.get("RAS_LADDER") or os.path.join(HERE, "ras")
sys.path.insert(0, RAS)
from sop_ras import data as Dt, instance as I, model as M

g_vec = M.Model.g_vec
SMALL = {"AL6": ("Alabama and Georgia, five yards", lambda x, y: -87 < x < -83 and 32.5 < y < 34.5),
         "GA5": ("Georgia and northeast Florida, five yards", lambda x, y: -85 < x < -80 and 29.5 < y < 34.5)}
Dt.REGIONS.update(SMALL)


def g1(a, mu, rho):
    return float(g_vec(np.array([float(a)]), np.array([float(mu)]), rho)[0][0])


class Small:
    def __init__(self, key, mult=1.0):
        self.inst = I.build(region=key, mult=mult, respect_allowed=False)
        self.m = m = M.Model(self.inst)
        assert m.unit == 1.0
        T = m.T.tocsr()
        assert all(T[r].nnz <= m.tb[r] for r in range(T.shape[0])), "a track row can bind"
        inst = self.inst
        self.K, self.nS, self.nB, self.nf = m.K, m.nS, m.nB, m.rows_force
        self.cost = inst["seq_cost"]; self.vol = np.rint(inst["seq_v"]).astype(int)
        self.f = float(m.c[m.nS])
        E = m.E.tocsr()
        self.mv = np.array([E[m.rows_force + b, m.nS + b] for b in range(self.nB)])
        pj, pb = m.force_pairs
        self.pj, self.pb = pj, pb
        self.pairs_of_block = [[i for i in range(self.nf) if pb[i] == b] for b in range(self.nB)]
        self.pairs_of_seq = [[i for i in range(self.nf) if pj[i] == j] for j in range(self.nS)]
        self.seqs_of_k = [list(range(s, e)) for s, e in zip(m.seq_start, list(m.seq_start[1:]) + [m.nS])]
        self.hrow0 = m.rows_force + m.rows_minvol
        self.hubs_of_seq = [[h for h in range(m.rows_handle) if E[self.hrow0 + h, j] != 0] for j in range(self.nS)]
        self.cap = m.b[self.hrow0:]
        bl = inst["blocks"]
        self.yard_blocks = {}
        for b, (a, _, t, _) in enumerate(bl): self.yard_blocks.setdefault(a, []).append(b)
        self.yards = sorted(set(self.yard_blocks))

    # ---------------------------------------------------------------- the master LP (the only solver call of way 2)
    def lp(self, yfix=None):
        m = self.m; n = m.n
        bounds = [(0, 1)] * n
        for b, y in (yfix or {}).items(): bounds[m.nS + b] = (y, y)
        r = linprog(m.c, A_ub=sp.vstack([m.E, m.T]).tocsr(), b_ub=np.r_[m.b, m.tb], A_eq=m.D, b_eq=np.ones(m.K),
                    bounds=bounds, method="highs")
        if r.status != 0: return math.inf, None, None
        return float(r.fun), np.maximum(0.0, -r.ineqlin.marginals[:m.m]), r.x

    # ---------------------------------------------------------------- the joint minimum, exact, no solver
    def joint_min(self, mu, rho, yfix=None, ub=math.inf):
        nf, nB = self.nf, self.nB; yfix = yfix or {}
        gF = np.array([[g1(a, mu[i], rho) for a in (-1, 0, 1)] for i in range(nf)])     # a = x - y
        base = np.zeros((nB, 2)); dlt = np.zeros((nf, 2))
        for i in range(nf):
            b = self.pb[i]
            for y in (0, 1):
                off = gF[i, 1 - y]          # x = 0: a = -y  -> column index 1 - y  (a=-1 -> 0, a=0 -> 1)
                on = gF[i, 2 - y]           # x = 1: a = 1 - y -> column index 2 - y
                base[b, y] += off; dlt[i, y] = on - off
        Y = [(yfix[b],) if b in yfix else (0, 1) for b in range(nB)]
        mvrow = self.nf; mub = mu[mvrow:mvrow + nB]; muh = mu[self.hrow0:]
        def gM(b, y, V): return g1(self.mv[b] * y - V, mub[b], rho)
        def gH(h, V): return g1(V - self.cap[h], muh[h], rho)
        order = sorted(range(self.K), key=lambda k: -self.vol[self.seqs_of_k[k][0]])
        mincost = np.array([min(self.cost[j] for j in self.seqs_of_k[k]) for k in order])
        remc = np.r_[np.cumsum(mincost[::-1])[::-1], 0.0]
        # what the commodities from position t on can still add to each block and hub
        addV = np.zeros((self.K + 1, nB), int); addH = np.zeros((self.K + 1, len(self.cap)), int)
        negd = np.zeros((self.K + 1, nB, 2))                       # sum over their pairs on b of min(0, delta)
        for t in range(self.K - 1, -1, -1):
            k = order[t]; addV[t] = addV[t + 1]; addH[t] = addH[t + 1]; negd[t] = negd[t + 1]
            bs, hs = set(), set()
            for j in self.seqs_of_k[k]:
                for i in self.pairs_of_seq[j]:
                    bs.add(self.pb[i])
                    for y in (0, 1): negd[t, self.pb[i], y] += min(0.0, dlt[i, y])
                hs.update(self.hubs_of_seq[j])
            for b in bs: addV[t, b] += self.vol[self.seqs_of_k[k][0]]
            for h in hs: addH[t, h] += self.vol[self.seqs_of_k[k][0]]
        V = np.zeros(nB, int); H = np.zeros(len(self.cap), int); on = np.zeros((nB, 2))
        best = [ub, None, None]; nodes = [0]

        def block_terms(t, exact):
            tot = 0.0; ys = []
            for b in range(nB):
                vb = None
                for y in Y[b]:
                    if exact: val = self.f * y + base[b, y] + on[b, y] + gM(b, y, V[b])
                    else: val = self.f * y + base[b, y] + on[b, y] + negd[t, b, y] + gM(b, y, V[b] + addV[t, b])
                    if vb is None or val < vb[0]: vb = (val, y)
                tot += vb[0]; ys.append(vb[1])
            for h in range(len(self.cap)):
                tot += gH(h, H[h]) if exact else gH(h, H[h])            # nondecreasing: least at the current volume
            return tot, ys

        sel = []
        def dfs(t, part):
            nodes[0] += 1
            if t == self.K:
                val, ys = block_terms(t, True)
                val += part
                if val < best[0] - 1e-6: best[0], best[1], best[2] = val, tuple(sel), tuple(ys)
                return
            k = order[t]
            cand = sorted(self.seqs_of_k[k], key=lambda j: self.cost[j])
            for j in cand:
                w = self.vol[j]
                for i in self.pairs_of_seq[j]:
                    b = self.pb[i]; V[b] += w; on[b, 0] += dlt[i, 0]; on[b, 1] += dlt[i, 1]
                for h in self.hubs_of_seq[j]: H[h] += w
                sel.append(j)
                lb = part + self.cost[j] + remc[t + 1] + block_terms(t + 1, False)[0]
                if lb < best[0] - 1e-6: dfs(t + 1, part + self.cost[j])
                sel.pop()
                for i in self.pairs_of_seq[j]:
                    b = self.pb[i]; V[b] -= w; on[b, 0] -= dlt[i, 0]; on[b, 1] -= dlt[i, 1]
                for h in self.hubs_of_seq[j]: H[h] -= w
        dfs(0, 0.0)
        if best[1] is None: return best[0], None, None, nodes[0]
        x = np.zeros(self.m.n); x[list(best[1])] = 1; x[self.nS + np.arange(nB)] = best[2]
        r = self.m.residual(x, mu, rho)
        return best[0], x, r, nodes[0]


def layer_tree(S, v, rho, z0, mu0, x0, theta, max_layers=5, log=print):
    """Branch on a yard of interest, layer by layer. Returns rows: (layer, yard, nodes made, open, bound, gap left %)."""
    tol = 1e-6 * v
    q0 = S.joint_min(mu0, rho, ub=v + tol)[0]
    root = dict(yfix={}, bound=max(z0, min(q0, v)), x=x0)
    rows = [(0, "-", 1, int(root["bound"] < v - tol), root["bound"], 100 * (v - root["bound"]) / v)]
    open_ = [root] if root["bound"] < v - tol else []
    for layer in range(1, max_layers + 1):
        if not open_: break
        made, nxt, yard_names = 0, [], set()
        for nd in open_:
            fixed_yards = {a for a in S.yards if all(b in nd["yfix"] for b in S.yard_blocks[a])}
            free = [a for a in S.yards if a not in fixed_yards]
            if not free: continue
            ylp = nd["x"][S.nS:]
            yard = max(free, key=lambda a: sum(min(ylp[b], 1 - ylp[b]) for b in S.yard_blocks[a]))
            yard_names.add(yard)
            bl = S.yard_blocks[yard]
            for bits in itertools.product((0, 1), repeat=len(bl)):
                yfix = dict(nd["yfix"]); yfix.update(zip(bl, bits)); made += 1
                zc, muc, xc = S.lp(yfix)
                if zc >= v - tol: continue                          # infeasible or already at v: closed
                qc = S.joint_min(muc, rho, yfix=yfix, ub=v + tol)[0]
                bc = max(zc, min(qc, v))
                if bc < v - tol: nxt.append(dict(yfix=yfix, bound=bc, x=xc))
        lo = min([nd["bound"] for nd in nxt], default=v)
        rows.append((layer, ",".join(str(a) for a in sorted(yard_names)), made, len(nxt), lo, 100 * (v - lo) / v))
        log(f"    layer {layer}: yard(s) {sorted(yard_names)}, children {made}, open {len(nxt)}, gap left {100 * (v - lo) / v:.3f}%")
        open_ = nxt
    return rows


if __name__ == "__main__":
    key = sys.argv[1] if len(sys.argv) > 1 else "AL6"
    S = Small(key); m = S.m
    t = time.time(); mip = m.mip(time_limit=600); v = float(mip["v"])
    print(f"{key}: {SMALL[key][0]}; {len(S.yards)} yards, {S.K} commodities, {S.nS} sequences, {S.nB} blocks, "
          f"{m.m} coupling rows")
    print(f"way 1 (HiGHS on the 0-1 program): v = {v:,.0f}  ({mip['status']}, {time.time() - t:.2f} s)")
    t = time.time(); z, mu, x0 = S.lp()
    print(f"way 2, LP: z = {z:,.0f}; original gap (4.1) {100 * (v - z) / v:.2f}%; threshold rho* = {2 * (v - z):,.0f}")
    thr = 2 * (v - z); out = dict(region=key, v=v, z=z, rows=[])
    for th in (0.01, 0.1, 0.25, 0.5):
        t = time.time(); q, x, r, nodes = S.joint_min(mu, th * thr)
        B = min(q, v); cert = bool(np.all(np.abs(r) < 1e-9))
        print(f"  theta {th:5.2f}: q = {q:,.0f}  gap left {100 * (v - B) / v:.2f}%  closed {100 * (B - z) / (v - z):.1f}%  "
              f"certificate {cert}  ({nodes} search nodes, {time.time() - t:.2f} s)")
        out["rows"].append(dict(theta=th, q=q, left=100 * (v - B) / v, closed=100 * (B - z) / (v - z), cert=cert,
                                nodes=nodes, sec=time.time() - t))
    lo, hi = 0.0, thr
    for _ in range(30):
        mid = (lo + hi) / 2
        if S.joint_min(mu, mid, ub=v * (1 + 1e-6))[0] >= v * (1 - 1e-9): hi = mid
        else: lo = mid
    print(f"  smallest closing penalty rho_v = {hi:,.0f} = {100 * hi / thr:.1f}% of rho*")
    out["rho_v_share"] = hi / thr
    for th in (0.01, 0.1):
        print(f"  branching on a yard of interest at theta = {th}:")
        out[f"tree_{th}"] = layer_tree(S, v, th * thr, z, mu, x0, th)
    json.dump(out, open(os.path.join(HERE, f"ras_small_{key}.json"), "w"), indent=1, default=float)
