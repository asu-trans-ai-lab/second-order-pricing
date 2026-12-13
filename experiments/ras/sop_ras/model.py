"""The column form of one rung, built with sparse matrices, and the computations the ladder needs.

    lp()                    the linear bound z and the row prices mu (HiGHS duals of the E rows)
    lagrangian(mu)          L(mu): separable over commodities (one sequence each) and yards (blocks within tracks)
    joint_min(mu, rho, U)   q_rho(mu) = min over X of c'x + sum_i g_i(a_i),  a = Ex - b, with
                            g_i(a) = min over integer s >= 0 of mu_i (a + s) + rho/2 (a + s)^2      (paper, Section 3)
                            solved exactly as a 0-1 program in which P_i >= every chord of the convex g_i between
                            consecutive integers.  mode="full": all chords up to K = ceil(sqrt(2(U - L)/rho)) at once
                            (as in the paper's runs); mode="lazy": chords added only where the last solution needs them.
    mip()                   the optimum v, or the incumbent and the dual bound HiGHS proves within the time limit
All car rows are measured in units of one car (half a car when a multiplier leaves half cars), so residuals are integers.
"""
import math, time
import numpy as np
import scipy.sparse as sp
from . import highs as H
from .data import CLASSIFIED, min_vol


class Model:
    def __init__(self, inst):
        t0 = time.time()
        self.inst = inst
        s = inst["setting"]; yards = inst["yards"]
        k, cost, v = inst["seq_k"], inst["seq_cost"], inst["seq_v"]
        b1, b2, b3, hub, hub2 = inst["seq_b1"], inst["seq_b2"], inst["seq_b3"], inst["seq_hub"], inst["seq_hub2"]
        nS, nB = len(k), len(inst["blocks"]); n = nS + nB
        self.nS, self.nB, self.n = nS, nB, n
        self.K = len(inst["commodities"])
        unit = 0.5 if np.any(np.abs(v - np.round(v)) > 1e-9) else 1.0
        self.unit = unit
        self.c = np.r_[cost, np.full(nB, s["block_fixed_cost"])]
        # D: one sequence per commodity
        self.D = sp.csr_matrix((np.ones(nS), (k, np.arange(nS))), shape=(self.K, n))
        self.seq_start = np.r_[0, np.nonzero(np.diff(k))[0] + 1]           # sequences are grouped by commodity
        # T: tracks per yard, classified blocks only
        bl = inst["blocks"]
        tracked = [i for i, (a, b, t, mi) in enumerate(bl) if t in CLASSIFIED]
        ty = sorted({bl[i][0] for i in tracked}); tpos = {y: r for r, y in enumerate(ty)}
        self.T = sp.csr_matrix((np.ones(len(tracked)), ([tpos[bl[i][0]] for i in tracked], [nS + i for i in tracked])),
                               shape=(len(ty), n))
        self.tb = np.array([yards[y]["tracks"] for y in ty]); self.track_yards = ty
        # E rows
        r_, c_, a_, rhs, kind = [], [], [], [], []
        # forcing: one row per (sequence, block on it)
        pairs = sorted([(j, 0, b) for j, b in enumerate(b1) if b >= 0] + [(j, 1, b) for j, b in enumerate(b2) if b >= 0]
                       + [(j, 2, b) for j, b in enumerate(b3) if b >= 0])
        pairs = [(j, b) for j, _, b in pairs]                         # sequence by sequence, blocks in route order
        nf = len(pairs)
        if nf:
            pj = np.array([p[0] for p in pairs]); pb = np.array([p[1] for p in pairs])
            rows = np.arange(nf)
            r_ += [rows, rows]; c_ += [pj, nS + pb]; a_ += [np.ones(nf), -np.ones(nf)]
            rhs.append(np.zeros(nf)); self.force_pairs = (pj, pb)
        # minimum volume per block
        mv = np.array([min_vol(mi, s) for (a, b, t, mi) in bl]) / unit
        base = nf
        if nB:
            uj = np.r_[np.nonzero(b1 >= 0)[0], np.nonzero(b2 >= 0)[0], np.nonzero(b3 >= 0)[0]]
            ub = np.r_[b1[b1 >= 0], b2[b2 >= 0], b3[b3 >= 0]]
            r_ += [base + ub, base + np.arange(nB)]; c_ += [uj, nS + np.arange(nB)]; a_ += [-v[uj] / unit, mv]
            rhs.append(np.zeros(nB))
        # handling per hub
        base2 = nf + nB
        hj = np.r_[np.nonzero(hub >= 0)[0], np.nonzero(hub2 >= 0)[0]]
        hh = np.r_[hub[hub >= 0], hub2[hub2 >= 0]]
        hubs_used = sorted(set(hh.tolist())); hpos = {h: i for i, h in enumerate(hubs_used)}
        if len(hj):
            r_ += [base2 + np.array([hpos[h] for h in hh])]; c_ += [hj]; a_ += [v[hj] / unit]
            rhs.append(np.array([yards[h]["cap"] for h in hubs_used]) / unit)
        self.m = nf + nB + len(hubs_used)
        self.rows_force, self.rows_minvol, self.rows_handle = nf, nB, len(hubs_used)
        self.hubs_used = hubs_used
        self.E = sp.csr_matrix((np.concatenate(a_), (np.concatenate(r_), np.concatenate(c_))), shape=(self.m, n))
        self.b = np.concatenate(rhs) if rhs else np.zeros(0)
        Ec = self.E.tocoo()
        self.amax = np.bincount(Ec.row, weights=np.maximum(Ec.data, 0), minlength=self.m) - self.b
        self.amin = np.bincount(Ec.row, weights=np.minimum(Ec.data, 0), minlength=self.m) - self.b
        self.build_sec = time.time() - t0

    def size(self):
        return dict(columns=self.n, sequences=self.nS, blocks=self.nB, coupling_rows=self.m, forcing_rows=self.rows_force,
                    minvol_rows=self.rows_minvol, handling_rows=self.rows_handle, track_rows=len(self.tb),
                    commodity_rows=self.K, nonzeros=int(self.E.nnz + self.D.nnz + self.T.nnz), unit=self.unit)

    # ------------------------------------------------------------------ the linear bound
    def _rows(self):
        A = sp.vstack([self.E, self.T, self.D]).tocsr()
        lo = np.r_[np.full(self.m + len(self.tb), -np.inf), np.ones(self.K)]
        hi = np.r_[self.b, self.tb, np.ones(self.K)]
        return A, lo, hi

    def lp(self, time_limit=3600, duals="highspy"):
        """duals="scipy" solves the same LP with scipy.optimize.linprog (HiGHS inside SciPy), the route the paper's
        regional runs took.  When the LP is degenerate the two routes may return different optimal row prices: z and
        the threshold are the same, but q at small fractions of the threshold can differ (see RUNBOOK.md)."""
        if duals == "scipy":
            from scipy.optimize import linprog
            t = time.time()
            res = linprog(self.c, A_ub=sp.vstack([self.E, self.T]).tocsr(), b_ub=np.r_[self.b, self.tb], A_eq=self.D,
                          b_eq=np.ones(self.K), bounds=(0, 1), method="highs", options={"time_limit": float(time_limit)})
            if res.status != 0:
                return dict(z=math.inf, status=res.message, sec=time.time() - t, mu=None, x=None)
            return dict(z=res.fun, status="Optimal", sec=time.time() - t,
                        mu=np.maximum(0.0, -res.ineqlin.marginals[:self.m]), x=res.x)
        A, lo, hi = self._rows()
        r = H.solve(self.c, A, lo, hi, np.zeros(self.n), np.ones(self.n), None, time_limit=time_limit)
        if not r.get("optimal"):
            return dict(z=math.inf, status=r["status"], sec=r["sec"], mu=None, x=None)
        mu = np.maximum(0.0, -r["row_dual"][:self.m])
        return dict(z=r["obj"], status=r["status"], sec=r["sec"], mu=mu, x=r["x"])

    # ------------------------------------------------------------------ L(mu)
    def lagrangian(self, mu):
        red = self.c + self.E.T @ mu
        x = np.zeros(self.n)
        rs = red[:self.nS]
        mins = np.minimum.reduceat(rs, self.seq_start)
        # first argmin within each commodity
        k = self.inst["seq_k"]
        is_min = rs <= mins[k] + 1e-12
        first = np.full(self.K, -1)
        idx = np.nonzero(is_min)[0]
        kk = k[idx]
        order = np.unique(kk, return_index=True)[1]
        first[kk[order]] = idx[order]
        x[first] = 1
        # yards: classified blocks up to tracks, cheapest negative first; direct-only blocks whenever negative
        rb = red[self.nS:]
        T = self.T.tocsr()
        tracked = np.zeros(self.nB, dtype=bool)
        for r in range(T.shape[0]):
            cols = T.indices[T.indptr[r]:T.indptr[r + 1]] - self.nS
            tracked[cols] = True
            neg = cols[rb[cols] < 0]
            if len(neg):
                neg = neg[np.argsort(rb[neg])][:int(self.tb[r])]
                x[self.nS + neg] = 1
        free = np.nonzero(~tracked & (rb < 0))[0]
        x[self.nS + free] = 1
        return float(red @ x - mu @ self.b), x

    # ------------------------------------------------------------------ g, phi, residual
    @staticmethod
    def g_vec(a, mu, rho):
        """min over integer t >= a of mu t + rho/2 t^2 (vectorized; a integer)."""
        t_star = -mu / rho
        cands = np.stack([a, np.maximum(a, np.floor(t_star)), np.maximum(a, np.ceil(t_star))])
        vals = mu * cands + 0.5 * rho * cands ** 2
        i = np.argmin(vals, axis=0)
        return vals[i, np.arange(len(a))], cands[i, np.arange(len(a))]

    def residual(self, x, mu, rho):
        a = np.rint(self.E @ x - self.b)
        return self.g_vec(a, mu, rho)[1]

    def phi(self, x, mu, rho):
        a = np.rint(self.E @ x - self.b)
        return float(self.c @ x) + float(self.g_vec(a, mu, rho)[0].sum())

    # ------------------------------------------------------------------ the joint minimum
    def _chords(self, rows, lo_pts, hi_pts, mu, rho):
        """chord cuts P_i >= sl * a_i + ic for consecutive integers in [lo_pts, hi_pts] of each row in rows."""
        R, S, I = [], [], []
        for i, l, h in zip(rows, lo_pts, hi_pts):
            if h <= l:
                continue
            pts = np.arange(l, h + 1, dtype=float)
            gv = self.g_vec(pts, np.full(len(pts), mu[i]), rho)[0]
            sl = np.diff(gv)
            R.append(np.full(len(sl), i)); S.append(sl); I.append(gv[:-1] - sl * pts[:-1])
        if not R:
            return np.zeros(0, dtype=int), np.zeros(0), np.zeros(0)
        return np.concatenate(R), np.concatenate(S), np.concatenate(I)

    def joint_min(self, mu, rho, U, mode="full", time_limit=600, max_rounds=30, x_start=None, scale=1000.0):
        """Variables: x (0-1), a = Ex - b (one per coupling row), P (one per row, P_i >= g_i(a_i) through chords).
        Writing the chords on a instead of on Ex keeps the coefficients small (slopes times car volumes reached 1e10
        in the Northeast rung and HiGHS returned a point above a known plan).  The objective is scaled by 1/scale.
        x_start (a known plan, e.g. the MIP incumbent) is passed to HiGHS as a starting solution, and the result is
        checked against it: q can never exceed phi(x_start)."""
        t0 = time.time()
        L, _ = self.lagrangian(mu)
        Kcap = max(1, math.ceil(math.sqrt(max(2 * (U - L) / rho, 1.0)))) if np.isfinite(U) else None
        lo_a = np.rint(self.amin).astype(np.int64); hi_a = np.rint(self.amax).astype(np.int64)
        t_un = np.floor(-mu / rho).astype(np.int64)
        start = np.maximum(lo_a, np.minimum(0, t_un))
        stop = hi_a if Kcap is None else np.minimum(hi_a, Kcap)
        stop = np.maximum(stop, start)
        gmin = self.g_vec(start.astype(float), mu, rho)[0]          # the flat part: P_i >= g_i(start_i)
        all_rows = np.arange(self.m)
        if mode == "full":
            cr, cs, ci = self._chords(all_rows, start, stop, mu, rho)
        else:
            cr, cs, ci = self._chords(all_rows, start, np.minimum(stop, start + 1), mu, rho)
        n, m = self.n, self.m
        nv = n + 2 * m
        A_link = sp.hstack([self.E, -sp.identity(m, format="csr"), sp.csr_matrix((m, m))])          # Ex - a = b
        A0 = sp.hstack([sp.vstack([self.T, self.D]), sp.csr_matrix((len(self.tb) + self.K, 2 * m))])
        c = np.r_[self.c, np.zeros(m), np.ones(m)] / scale
        integ = np.r_[np.ones(n, dtype=bool), np.zeros(2 * m, dtype=bool)]
        col_lo = np.r_[np.zeros(n), lo_a.astype(float), gmin]
        col_hi = np.r_[np.ones(n), hi_a.astype(float), np.full(m, np.inf)]
        x0 = None
        if x_start is not None:
            a0 = np.rint(self.E @ x_start - self.b)
            x0 = np.r_[x_start, a0, np.maximum(self.g_vec(a0, mu, rho)[0], gmin)]
        rounds, total_cuts = 0, len(cr)
        while True:
            rounds += 1
            nc = len(cr)
            A_cut = sp.csr_matrix((np.r_[cs, -np.ones(nc)], (np.r_[np.arange(nc), np.arange(nc)], np.r_[n + cr, n + m + cr])),
                                  shape=(nc, nv))
            A = sp.vstack([A_cut, A_link, A0]).tocsc()
            lo = np.r_[np.full(nc, -np.inf), self.b, np.full(len(self.tb), -np.inf), np.ones(self.K)]
            hi = np.r_[-ci, self.b, self.tb, np.ones(self.K)]
            left = time_limit - (time.time() - t0)
            res = H.solve(c, A, lo, hi, col_lo, col_hi, integ, time_limit=max(1.0, left), start=x0)
            if res["x"] is None:
                return dict(q=None, bound=None if res.get("bound") is None else res["bound"] * scale, status=res["status"],
                            sec=time.time() - t0, L=L, K=Kcap, cuts=total_cuts, rounds=rounds, exact=False)
            x = np.rint(res["x"][:n]); P = res["x"][n + m:]
            a = np.rint(self.E @ x - self.b)
            gx = self.g_vec(a, mu, rho)[0]
            short = np.nonzero(P < gx - 1e-6 * np.maximum(1.0, np.abs(gx)))[0]
            if mode == "full" or len(short) == 0 or rounds >= max_rounds or time.time() - t0 > time_limit:
                break
            ai = a[short].astype(np.int64)
            l2 = np.maximum(start[short], ai - 1); h2 = np.minimum(np.maximum(hi_a[short], ai), ai + 1)
            r2, s2, i2 = self._chords(short, l2, h2, mu, rho)
            cr, cs, ci = np.r_[cr, r2], np.r_[cs, s2], np.r_[ci, i2]
            total_cuts += len(r2)
        val = float(self.c @ x) + float(gx.sum())                    # phi at the point returned
        exact = res["status"] == "Optimal" and (mode == "full" or len(short) == 0)
        q = val if exact else (None if res.get("bound") is None else res["bound"] * scale)
        warn = None
        if x_start is not None:
            ref = self.phi(x_start, mu, rho)
            if q is not None and q > ref + 1e-6 * max(1.0, abs(ref)):
                warn = f"returned {q:,.1f} above phi(start) {ref:,.1f}: numerical trouble; q set to HiGHS's bound"
                exact = False
                q = min(ref, res["bound"] * scale) if res.get("bound") is not None else ref
        r = self.residual(x, mu, rho)
        return dict(q=q, q_plan=val, bound=None if res.get("bound") is None else res["bound"] * scale, status=res["status"],
                    sec=time.time() - t0, L=L, K=Kcap, cuts=total_cuts, rounds=rounds, exact=exact, warning=warn,
                    misses=int(np.sum(r > 1e-9)), feasible=bool(np.all(self.E @ x - self.b <= 1e-9)),
                    cost=float(self.c @ x), x=x)

    # ------------------------------------------------------------------ the optimum or the incumbent
    def mip(self, time_limit=3600, mip_rel_gap=1e-9):
        A, lo, hi = self._rows()
        r = H.solve(self.c, A, lo, hi, np.zeros(self.n), np.ones(self.n), np.ones(self.n, dtype=bool),
                    time_limit=time_limit, mip_rel_gap=mip_rel_gap)
        x = None if r["x"] is None else np.rint(r["x"])
        return dict(v=r["obj"], bound=r["bound"], gap=r["gap"], nodes=r["nodes"], status=r["status"], sec=r["sec"], x=x)

    def plan_summary(self, x):
        nS = self.nS; hub = self.inst["seq_hub"]
        sel = np.nonzero(x[:nS] > 0.5)[0]
        cars = self.inst["seq_v"][sel]
        served = hub[sel] != -2; via = hub[sel] >= 0
        return dict(blocks_built=int(round(x[nS:].sum())), commodities_served=int(served.sum()),
                    via_hub=int(via.sum()), cars_served=float(cars[served].sum()), cars_unserved=float(cars[~served].sum()),
                    cost=float(self.c @ x))
