"""The medium rung: second-order pricing on regional cuts of the RAS 2026 benchmark (built by ras_region.py).

The model is the column form of the live document, written over 0-1 variables:
  x_j  one per block sequence j of a commodity (direct, through one hub, or "unserved")   -- commodity subunits
  y_b  one per candidate block b                                                          -- yard subunits
  X  (kept in every subproblem):  sum_{j in k} x_j = 1 for each commodity k;  sum_{b out of yard i} y_b <= tracks_i
  E x <= b  (the coupling rows, priced and penalized):
     forcing      x_j - y_b <= 0                      for every block b on sequence j     (unit: 0/1)
     min volume   m_b y_b - sum_j v_j x_j <= 0         for every block b                   (unit: cars)
     handling     sum_{j through hub h} v_j x_j <= cap_h                                   (unit: cars)
At 0.5x demand some volumes end in .5, so every car row is measured in half cars there; every residual is an integer.

Functions:
  lp(M, fix)                 linear bound z and the row prices mu (HiGHS duals);  = the Dantzig-Wolfe bound here
  lagrangian(M, mu)          L(mu) = min over X of c'x + mu'(Ex - b)  (separable: commodities and yards)
  joint_min(M, mu, rho, U)   q_rho(mu) = min over X of c'x + sum_i g_i(a_i),  a = Ex - b,
                             g_i(a) = min over integer s >= 0 of mu_i (a+s) + rho/2 (a+s)^2   (paper, Section 3)
     solved exactly as a 0-1 program: g_i is convex on the integers, so P_i >= every chord of g_i between consecutive
     integers gives g_i exactly at integer a.  Chords stop at K = ceil(sqrt(2(U - L)/rho)): a row missing by more than K
     already costs U - L, so that plan cannot be a minimizer below U.  Result: q exactly when q < U, and "q >= U" else.
  exact(M)                   the optimum v (HiGHS branch and bound on the 0-1 program)
  tree(M, rule, U)           branch and bound with the linear bound; rule "mf" = most fractional block,
                             rule "glba" = layers (a commodity's sequence, or a block built or not) scored by GLB-A
  rho_rounds(M, scheme, U)   how many joint minima a node needs under four ways of choosing mu and rho
"""
import math, time
import numpy as np
import scipy.sparse as sp
from scipy.optimize import linprog, milp, LinearConstraint, Bounds
from . import ras_region as R


class Model:
    def __init__(self, inst):
        S, B = inst["seqs"], list(inst["blocks"]); s = inst["setting"]; nodes = inst["nodes"]
        self.inst, self.S, self.B = inst, S, B
        nS, nB = len(S), len(B); self.nS, self.nB, self.n = nS, nB, nS + nB
        bidx = {b: i for i, b in enumerate(B)}
        unit = 0.5 if any(abs(q["v"] - round(q["v"])) > 1e-9 for q in S) else 1.0
        self.unit = unit
        self.c = np.r_[[q["cost"] for q in S], [s["block_fixed_cost"]] * nB]
        # X rows
        self.ks = sorted({q["k"] for q in S})
        D = sp.lil_matrix((len(self.ks), self.n))
        for r, k in enumerate(self.ks):
            for j, q in enumerate(S):
                if q["k"] == k: D[r, j] = 1
        yards = sorted({b[0] for b in B})
        T = sp.lil_matrix((len(yards), self.n)); tb = []
        for r, y in enumerate(yards):
            for b in B:
                if b[0] == y: T[r, nS + bidx[b]] = 1
            tb.append(float(nodes[y]["num_tracks"]))
        self.D, self.T, self.tb, self.yards = D.tocsr(), T.tocsr(), np.array(tb), yards
        # coupling rows E x <= b
        rows, rhs, kind = [], [], []
        for j, q in enumerate(S):
            for b in q["blocks"]:
                rows.append({j: 1.0, nS + bidx[b]: -1.0}); rhs.append(0.0); kind.append(("force", j, b))
        for b in B:
            e = {j: -q["v"] / unit for j, q in enumerate(S) if b in q["blocks"]}
            e[nS + bidx[b]] = R.min_vol(inst["blocks"][b], s) / unit
            rows.append(e); rhs.append(0.0); kind.append(("minvol", b))
        for h in sorted({h for q in S for h in q["stops"][1:-1]}):
            rows.append({j: q["v"] / unit for j, q in enumerate(S) if h in q["stops"][1:-1]})
            rhs.append(float(nodes[h]["handling_capacity"]) / unit); kind.append(("handle", h))
        E = sp.lil_matrix((len(rows), self.n))
        for i, e in enumerate(rows):
            for j, a in e.items(): E[i, j] = a
        self.E, self.b, self.kind = E.tocsr(), np.array(rhs), kind
        self.m = len(rows)
        # range of a = Ex - b over 0-1 x
        Ed = self.E.toarray()
        self.amin = np.minimum(Ed, 0).sum(1) - self.b
        self.amax = np.maximum(Ed, 0).sum(1) - self.b

    # ---------------------------------------------------------------- the linear bound
    def lp(self, lo=None, hi=None):
        lo = np.zeros(self.n) if lo is None else lo; hi = np.ones(self.n) if hi is None else hi
        A_ub = sp.vstack([self.E, self.T]).tocsr(); b_ub = np.r_[self.b, self.tb]
        res = linprog(self.c, A_ub=A_ub, b_ub=b_ub, A_eq=self.D, b_eq=np.ones(len(self.ks)),
                      bounds=list(zip(lo, hi)), method="highs")
        if res.status != 0:
            return math.inf, None, None
        mu = np.maximum(0.0, -res.ineqlin.marginals[:self.m])
        return res.fun, res.x, mu

    # ---------------------------------------------------------------- L(mu): separable over the subunits
    def lagrangian(self, mu):
        red = self.c + self.E.T @ mu
        x = np.zeros(self.n)
        Dc = self.D.tocoo(); groups = {}
        for r, j in zip(Dc.row, Dc.col): groups.setdefault(r, []).append(j)
        for r, js in groups.items():
            x[min(js, key=lambda j: red[j])] = 1
        Tc = self.T.tocoo(); yg = {}
        for r, j in zip(Tc.row, Tc.col): yg.setdefault(r, []).append(j)
        for r, js in yg.items():
            neg = sorted([j for j in js if red[j] < 0], key=lambda j: red[j])[:int(self.tb[r])]
            x[neg] = 1
        return float(red @ x - mu @ self.b), x

    # ---------------------------------------------------------------- the augmented objective and its joint minimum
    @staticmethod
    def g(a, mu, rho):
        """min over integer s >= 0 of mu r + rho/2 r^2, r = a + s (a integer)."""
        t0 = round(-mu / rho) if rho > 0 else 0
        t = max(a, min(0, t0)) if a <= 0 else a
        best = mu * t + 0.5 * rho * t * t
        for tt in (math.floor(-mu / rho), math.ceil(-mu / rho), 0):
            if tt >= a: best = min(best, mu * tt + 0.5 * rho * tt * tt)
        return best

    def phi(self, x, mu, rho):
        a = np.rint(self.E @ x - self.b)
        return float(self.c @ x) + sum(self.g(int(a[i]), mu[i], rho) for i in range(self.m))

    def residual(self, x, mu, rho):
        a = np.rint(self.E @ x - self.b); r = np.zeros(self.m)
        for i in range(self.m):
            ai = int(a[i]); best = None
            for t in {ai, max(ai, math.floor(-mu[i] / rho)), max(ai, math.ceil(-mu[i] / rho)), max(ai, 0)}:
                v = mu[i] * t + 0.5 * rho * t * t
                if best is None or v < best[0] - 1e-12: best = (v, t)
            r[i] = best[1]
        return r

    def joint_min(self, mu, rho, U, lo=None, hi=None, time_limit=600):
        L, _ = self.lagrangian(mu)
        K = max(1, math.ceil(math.sqrt(max(2 * (U - L) / rho, 1.0)))) if np.isfinite(U) else None
        cuts_r, cuts_c, cuts_s, cuts_k = [], [], [], []   # P_i >= slope * a_i + icpt
        for i in range(self.m):
            lo_a = int(round(self.amin[i])); hi_a = int(round(self.amax[i]))
            t_un = math.floor(-mu[i] / rho)
            start = max(lo_a, min(0, t_un))
            stop = hi_a if K is None else min(hi_a, K)
            pts = list(range(start, max(stop, start) + 1))
            gv = [self.g(a, mu[i], rho) for a in pts]
            cuts_r.append(i); cuts_s.append(0.0); cuts_k.append(min(gv))       # the flat part
            for a0, a1, g0, g1 in zip(pts, pts[1:], gv, gv[1:]):
                sl = g1 - g0
                cuts_r.append(i); cuts_s.append(sl); cuts_k.append(g0 - sl * a0)
        nc = len(cuts_r); n, m = self.n, self.m
        # variables: x (n, binary), P (m, free).  cut: slope*(E_i x - b_i) - P_i <= -icpt
        Ec = self.E.tocsr()
        rows = [sp.csr_matrix((1, 0))] if False else []
        S = sp.diags(cuts_s) @ Ec[cuts_r, :]
        Pm = sp.csr_matrix((-np.ones(nc), (np.arange(nc), cuts_r)), shape=(nc, m))
        A_cut = sp.hstack([S, Pm]).tocsr()
        ub_cut = -np.array(cuts_k) + np.array(cuts_s) * self.b[cuts_r]
        A_D = sp.hstack([self.D, sp.csr_matrix((self.D.shape[0], m))]); A_T = sp.hstack([self.T, sp.csr_matrix((self.T.shape[0], m))])
        cons = [LinearConstraint(A_cut, -np.inf, ub_cut), LinearConstraint(A_D, 1, 1), LinearConstraint(A_T, -np.inf, self.tb)]
        lo = np.zeros(n) if lo is None else lo; hi = np.ones(n) if hi is None else hi
        bounds = Bounds(np.r_[lo, -np.full(m, np.inf)], np.r_[hi, np.full(m, np.inf)])
        t = time.time()
        res = milp(np.r_[self.c, np.ones(m)], constraints=cons, bounds=bounds,
                   integrality=np.r_[np.ones(n), np.zeros(m)], options={"time_limit": time_limit, "mip_rel_gap": 1e-9})
        sec = time.time() - t
        if res.x is None:
            return dict(q=math.inf, x=None, sec=sec, status=res.status, L=L, K=K, cuts=nc)
        x = np.rint(res.x[:n]); q = res.fun
        exact_val = self.phi(x, mu, rho)
        r = self.residual(x, mu, rho)
        return dict(q=q, x=x, phi=exact_val, sec=sec, status=res.status, L=L, K=K, cuts=nc,
                    miss=int(np.sum(np.abs(r) > 1e-9 & (r > 0))) if False else int(np.sum(r > 1e-9)),
                    r=r, feasible=bool(np.all(self.E @ x - self.b <= 1e-9)), cost=float(self.c @ x))

    # ---------------------------------------------------------------- the optimum
    def exact(self, time_limit=600):
        A = sp.vstack([self.E, self.T, self.D]).tocsr()
        lo = np.r_[np.full(self.m + len(self.tb), -np.inf), np.ones(len(self.ks))]
        hi = np.r_[self.b, self.tb, np.ones(len(self.ks))]
        t = time.time()
        res = milp(self.c, constraints=LinearConstraint(A, lo, hi), bounds=Bounds(0, 1), integrality=np.ones(self.n),
                   options={"time_limit": time_limit, "mip_rel_gap": 1e-9})
        return res.fun, np.rint(res.x), time.time() - t

    # ---------------------------------------------------------------- branch and bound with the linear bound
    def layers(self, x, lo, hi):
        """candidate layers at a node: a commodity whose sequence is fractional, or a block built fractionally."""
        out = []
        for k in self.ks:
            js = [j for j in range(self.nS) if self.S[j]["k"] == k and hi[j] > 0.5]
            frac = [j for j in js if 1e-6 < x[j] < 1 - 1e-6]
            if frac:
                pos = [j for j in js if x[j] > 1e-6]
                kids = [("one", j) for j in pos]
                rest = [j for j in js if j not in pos]
                if rest: kids.append(("none_of", tuple(pos)))
                out.append((("commodity", k), kids, js))
        for i in range(self.nB):
            v = x[self.nS + i]
            if 1e-6 < v < 1 - 1e-6:
                out.append((("block", self.B[i]), [("y", i, 1), ("y", i, 0)], None))
        return out

    def child_bounds(self, kid, js, lo, hi):
        lo, hi = lo.copy(), hi.copy()
        if kid[0] == "one":
            for j in js: hi[j] = 0
            hi[kid[1]] = 1; lo[kid[1]] = 1
        elif kid[0] == "none_of":
            for j in kid[1]: hi[j] = 0
        else:
            lo[self.nS + kid[1]] = hi[self.nS + kid[1]] = kid[2]
        return lo, hi

    def tree(self, rule="mf", U=math.inf, node_limit=2000, time_limit=900):
        """depth first, better child first; U = the incumbent given (math.inf: none). Returns the node log."""
        t0 = time.time(); best = U; log = []; lps = 0
        stack = [(np.zeros(self.n), np.ones(self.n), 0, None)]
        while stack and len(log) < node_limit and time.time() - t0 < time_limit:
            lo, hi, depth, z = stack.pop()
            if z is None or True:
                z, x, _ = self.lp(lo, hi); lps += 1
            entry = dict(node=len(log), depth=depth, z=z)
            log.append(entry)
            if z >= best - 1e-6:
                entry["fate"] = "pruned"; continue
            frac = [i for i in range(self.n) if 1e-6 < x[i] < 1 - 1e-6]
            if not frac:
                best = z; entry["fate"] = "integral, new incumbent"; continue
            if rule == "mf":
                cand = [i for i in frac if i >= self.nS] or frac
                i = min(cand, key=lambda i: abs(x[i] - 0.5))
                kids = []
                for v in (1, 0):
                    l2, h2 = lo.copy(), hi.copy(); l2[i] = h2[i] = v
                    zc, _, _ = self.lp(l2, h2); lps += 1; kids.append((zc, l2, h2))
                entry["branch"] = ("block" if i >= self.nS else "seq", self.B[i - self.nS] if i >= self.nS else i)
            else:
                best_layer = None
                for name, ks, js in self.layers(x, lo, hi):
                    kids = []
                    for kid in ks:
                        l2, h2 = self.child_bounds(kid, js, lo, hi)
                        zc, _, _ = self.lp(l2, h2); lps += 1; kids.append((zc, l2, h2))
                    glba = min(k[0] for k in kids)
                    if best_layer is None or glba > best_layer[0] + 1e-9:
                        best_layer = (glba, name, kids)
                glba, name, kids = best_layer
                entry["branch"] = name; entry["glba"] = glba
            entry["fate"] = "branched"
            for zc, l2, h2 in sorted(kids, key=lambda k: -k[0]):        # push worse first: better child popped first
                if zc < best - 1e-6:
                    stack.append((l2, h2, depth + 1, zc))
        return dict(nodes=len(log), lps=lps, best=best, sec=time.time() - t0, done=not stack, log=log)
