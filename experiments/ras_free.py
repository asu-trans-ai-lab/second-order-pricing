"""Solver-free augmented bound on a RAS region (no mixed-integer solver; one LP for the prices).

The joint minimum q_rho(mu) = min over X of  c'x + f'y + sum_i g_i(a_i),  a = E(x, y) - b,  is split by block:
every forcing row (sequence j, block b) and the minimum-volume row of b involve only y_b and the sequences on b.
Each sequence choice is copied into every block it uses; the copies are tied to the commodity's choice by
multipliers lam (Lagrangian decomposition, Guignard and Kim 1987).  For any lam,
    LD(lam) = sum_k min_j (c_j - sum_{b on j} lam_jb)  +  sum_b min_{y_b, copies} [ f y_b + forcing terms
              + min-volume term + sum lam_jb x_j^b ]  <=  q_rho(mu)  <=  v,
and each block's minimum is a dynamic program over the block's cumulative volume (the cumulative service state).
Handling rows (hubs) and track rows (yards) are kept only if they can bind; otherwise their terms are identically 0.
lam is improved by subgradient steps (Polyak, target v).  The bound is valid at every step.
"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys, time, json, math
import numpy as np
sys.path.insert(0, _RAS)
from sop_ras import instance as I, model as M

g_vec = M.Model.g_vec


def g1(a, mu, rho):
    return float(g_vec(np.array([float(a)]), np.array([mu]), rho)[0][0])


class Region:
    def __init__(self, region, mult, respect_allowed=False):
        self.inst = I.build(region=region, mult=mult, respect_allowed=respect_allowed)
        self.m = M.Model(self.inst)
        m, inst = self.m, self.inst
        assert m.unit == 1.0, "half-car units not handled in this prototype"
        self.k = inst["seq_k"]; self.cost = inst["seq_cost"]; self.vol = np.rint(inst["seq_v"]).astype(int)
        pj, pb = m.force_pairs                                   # forcing row i <-> (sequence pj[i], block pb[i])
        self.pj, self.pb = pj, pb
        self.nf, self.nB, self.K = m.rows_force, m.nB, m.K
        self.f = float(m.c[m.nS])                                # block fixed cost
        E = m.E.tocsr()
        self.mv = np.array([E[m.rows_force + b, m.nS + b] for b in range(self.nB)])
        self.pairs_of_block = [[] for _ in range(self.nB)]
        for i in range(self.nf): self.pairs_of_block[pb[i]].append(i)
        self.pairs_of_seq = [[] for _ in range(m.nS)]
        for i in range(self.nf): self.pairs_of_seq[pj[i]].append(i)
        self.seqs_of_k = [list(range(s, e)) for s, e in zip(m.seq_start, list(m.seq_start[1:]) + [m.nS])]

    def check_slack_rows(self, mu):
        """True if every handling row and every track row is identically inactive (term 0 for every plan)."""
        m = self.m; E = m.E.tocsr(); ok = True
        for h in range(m.rows_handle):
            i = m.rows_force + m.rows_minvol + h
            row = E[i]; maxv = sum(max(self.vol[j] for j in self.seqs_of_k[kk] if row[0, j] != 0)
                                   for kk in set(self.k[row.indices].tolist()))
            if mu[i] > 1e-9 or maxv > m.b[i]: ok = False
        T = m.T.tocsr()
        for r in range(T.shape[0]):
            if T[r].nnz > m.tb[r]: ok = False
        return ok

    def lp(self):
        r = self.m.lp(); return r["z"], r["mu"]

    def bound(self, mu, rho, v, iters=1500, lam0=None, log=False, time_limit=600):
        nf = self.nf; t0 = time.time()
        mvrow0 = self.m.rows_force
        if lam0 is None:   # start where each block copy carries no linear price: LD(lam0) is close to L(mu)
            lam = -(mu[:nf] - self.vol[self.pj] * mu[mvrow0 + self.pb])
        else:
            lam = lam0.copy()
        # rows left out of the split (hubs, tracks): a hub row with mu = 0 has g >= 0, so dropping it keeps a lower
        # bound; with mu > 0 its least value -mu^2/(2 rho) is added; track rows only shrink X when dropped
        drop_const = 0.0
        for h in range(self.m.rows_handle):
            i = self.nf + self.nB + h
            if mu[i] > 1e-12: drop_const += -mu[i] ** 2 / (2 * rho)
        # forcing terms at a = x - y in {-1, 0, 1}
        gF = {}
        for i in range(nf):
            mu_i = mu[i]; gF[i] = (g1(-1, mu_i, rho), g1(0, mu_i, rho), g1(1, mu_i, rho))
        gFa = np.array([gF[i] for i in range(nf)])               # columns: a = -1, 0, 1
        best, best_lam, step_scale, stall = -math.inf, lam.copy(), 1.0, 0
        mvrow = self.m.rows_force
        hist = []
        for it in range(iters):
            # master: each commodity picks the sequence with least c_j - sum lam_jb
            red = self.cost.copy()
            np.subtract.at(red, self.pj, lam)
            xm = np.zeros(len(red)); master = 0.0
            for seqs in self.seqs_of_k:
                j = seqs[int(np.argmin(red[seqs]))]; xm[j] = 1; master += red[j]
            # blocks: DP over cumulative volume, for y = 0 and y = 1
            xb = np.zeros(nf); blocks = 0.0
            for b in range(self.nB):
                P = self.pairs_of_block[b]
                if not P: continue
                mu_b = mu[mvrow + b]; best_b = None
                for y in (0, 1):
                    base = self.f * y + gFa[P, 0 if y == 1 else 1].sum()          # every pair at x = 0: a = -y
                    delta = gFa[P, 2 if y == 0 else 1] - gFa[P, 0 if y == 1 else 1] + lam[P]   # switch pair to x = 1
                    vols = self.vol[self.pj[P]]
                    Vmax = int(vols.sum())
                    dp = np.full(Vmax + 1, np.inf); dp[0] = 0.0; arg = [None] * 0
                    choice = np.zeros((len(P), Vmax + 1), dtype=bool)
                    for t, (d, w) in enumerate(zip(delta, vols)):
                        shifted = np.full(Vmax + 1, np.inf); shifted[w:] = dp[:Vmax + 1 - w] + d
                        take = shifted < dp; choice[t] = take; dp = np.where(take, shifted, dp)
                    Vs = np.arange(Vmax + 1)
                    gm = g_vec((self.mv[b] * y - Vs).astype(float), np.full(Vmax + 1, mu_b), rho)[0]
                    tot = dp + gm; V = int(np.argmin(tot)); val = base + tot[V]
                    if best_b is None or val < best_b[0]:
                        sel = np.zeros(len(P), dtype=bool); w = V
                        for t in range(len(P) - 1, -1, -1):
                            if choice[t, w]: sel[t] = True; w -= vols[t]
                        best_b = (val, sel)
                blocks += best_b[0]; xb[P] = best_b[1]
            LD = master + blocks + drop_const
            if LD > best: best, best_lam, stall = LD, lam.copy(), 0
            else: stall += 1
            hist.append(LD)
            if log and it % 250 == 0: print(f"  it {it:4d}  LD {LD:,.1f}  best {best:,.1f}", flush=True)
            if best >= v - 1e-6 * abs(v) or time.time() - t0 > time_limit: break
            s = xb - xm[self.pj]                                   # subgradient of LD in lam
            nrm = float(s @ s)
            if nrm == 0: break
            if stall >= 20: step_scale *= 0.5; stall = 0; lam = best_lam.copy()
            lam = lam + step_scale * (v - LD) / nrm * s
        return best, best_lam, dict(iters=it + 1, sec=time.time() - t0)


if __name__ == "__main__":
    rid = sys.argv[1] if len(sys.argv) > 1 else "R01"
    cfg = {r["id"]: r for r in json.load(open(_os.path.join(_RAS, "ladder.json")))["rungs"]}[rid]
    ref = json.load(open(f"{_RAS}/reference/results/{rid}.json"))
    R = Region(cfg["region"], cfg["mult"], cfg.get("respect_allowed", False))
    z, mu = R.lp(); v = ref["incumbent"]["U"]
    print(rid, "z", round(z), "v", round(v), "slack rows inactive:", R.check_slack_rows(mu))
    thr = 2 * (v - z)
    for th in [float(a) for a in (sys.argv[2:] or ["0.5"])]:
        B, lam, st = R.bound(mu, th * thr, v, log=True)
        print(f"theta {th}: bound {B:,.1f}  gap closed {100 * (min(B, v) - z) / (v - z):.1f}%  {st}")
