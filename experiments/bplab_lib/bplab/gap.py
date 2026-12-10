"""Example 3: the generalized assignment problem (minimization, OR-Library format), branch-and-price as in Savelsbergh (1997)
and Barnhart et al. (1998): a column is a set of jobs for one machine, pricing is one 0-1 knapsack per machine (dynamic
programming), branching fixes x_ij (job j on machine i).

Master:  min sum c(S) lam   s.t.  sum_{S contains j} lam = 1 for every job j [pi_j],  sum_{S of machine i} lam <= 1 [sigma_i <= 0],
         an artificial per job (cost M).
Lagrangian bound at any pi:  L(pi) = sum_j pi_j + sum_i min(0, min_S c_i(S) - pi(S)): valid for every pi.
A node fixes pairs: fix[(i, j)] = 1 (job j on machine i; every other machine excludes j) or 0 (machine i excludes j)."""
import math
import os

import numpy as np
from scipy.optimize import linprog, minimize

EPS = 1e-6


def load(path):
    t = list(map(int, open(path).read().split()))
    m, n = t[0], t[1]
    c = np.array(t[2:2 + m * n]).reshape(m, n); w = np.array(t[2 + m * n:2 + 2 * m * n]).reshape(m, n)
    d = np.array(t[2 + 2 * m * n:2 + 2 * m * n + m])
    return dict(name=os.path.basename(path), m=m, n=n, c=c, w=w, d=d)


class GapEngine:
    def __init__(self, I):
        self.I, self.calls = I, 0

    def status(self, fix, i, j):
        """+1 job j must be on machine i, -1 must not be, 0 free."""
        if fix.get((i, j)) == 1:
            return 1
        if fix.get((i, j)) == 0:
            return -1
        if any(v == 1 and jj == j and ii != i for (ii, jj), v in fix.items()):
            return -1
        return 0

    def knapsack(self, i, profit, fix):
        """max sum profit_j y_j over feasible job sets of machine i under the fixings. Returns (value, set)."""
        I = self.I; cap = int(I["d"][i]); forced = [j for j in range(I["n"]) if self.status(fix, i, j) == 1]
        wf = sum(int(I["w"][i][j]) for j in forced)
        if wf > cap:
            return -math.inf, None
        free = [j for j in range(I["n"]) if self.status(fix, i, j) == 0 and profit[j] > 1e-12]
        C = cap - wf; best = np.zeros(C + 1); keep = [[[] for _ in range(C + 1)]][0]
        take = np.zeros((len(free), C + 1), bool)
        for k, j in enumerate(free):
            wj = int(I["w"][i][j])
            for r in range(C, wj - 1, -1):
                v = best[r - wj] + profit[j]
                if v > best[r] + 1e-12:
                    best[r] = v; take[k, r] = True
        r = int(np.argmax(best)); S = []
        for k in range(len(free) - 1, -1, -1):
            if take[k, r]:
                S.append(free[k]); r -= int(I["w"][i][free[k]])
        S = sorted(S + forced)
        return sum(profit[j] for j in S), S

    def report(self, fix, pi):
        """The second-order report of the knapsacks at pi, one pricing call: for every machine i and every job j, the least
        reduced cost of a set of machine i that contains j (plus[i][j]) and that avoids j (minus[i][j]), from one forward
        and one backward DP per machine. Forced and forbidden jobs of the node are respected; inf where impossible."""
        self.calls += 1; I = self.I; m, n = I["m"], I["n"]
        plus = np.full((m, n), math.inf); minus = np.full((m, n), math.inf)
        for i in range(m):
            cap = int(I["d"][i]); forced = [j for j in range(n) if self.status(fix, i, j) == 1]
            wf = sum(int(I["w"][i][j]) for j in forced); C = cap - wf
            if C < 0:
                continue
            base = sum(I["c"][i][j] - pi[j] for j in forced)
            free = [j for j in range(n) if self.status(fix, i, j) == 0]
            p = {j: pi[j] - I["c"][i][j] for j in free}; w = {j: int(I["w"][i][j]) for j in free}
            NEG = -1e18; k = len(free)
            F = np.full((k + 1, C + 1), NEG); F[0, :] = 0.0
            for a, j in enumerate(free):
                F[a + 1] = F[a]
                if w[j] <= C:
                    F[a + 1, w[j]:] = np.maximum(F[a + 1, w[j]:], F[a, :C + 1 - w[j]] + p[j])
            B = np.full((k + 2, C + 1), NEG); B[k, :] = 0.0
            for a in range(k - 1, -1, -1):
                j = free[a]; B[a] = B[a + 1]
                if w[j] <= C:
                    B[a, w[j]:] = np.maximum(B[a, w[j]:], B[a + 1, :C + 1 - w[j]] + p[j])
            for a, j in enumerate(free):           # F[a] = jobs before j, B[a+1] = jobs after j (capacity <= r, monotone)
                best_without = max(F[a][r] + B[a + 1][C - r] for r in range(C + 1))
                minus[i][j] = base - best_without
                if w[j] <= C:
                    Cw = C - w[j]
                    best_with = p[j] + max(F[a][r] + B[a + 1][Cw - r] for r in range(Cw + 1))
                    plus[i][j] = base - best_with
            best_all = F[k][C]
            for j in forced:
                plus[i][j] = base - best_all
            # (a forbidden job keeps plus = inf, minus = base - best_all)
            for j in range(n):
                if self.status(fix, i, j) == -1:
                    minus[i][j] = base - best_all
        return plus, minus

    def price(self, fix, pi):
        """One pricing call = one knapsack per machine. Returns per machine (reduced cost of the best set, the set)."""
        self.calls += 1; I = self.I; out = []
        for i in range(I["m"]):
            profit = [pi[j] - I["c"][i][j] for j in range(I["n"])]
            v, S = self.knapsack(i, profit, fix)
            out.append((-v if S is not None else math.inf, S))
        return out

    def has_forced(self, fix, i):
        return any(v == 1 and ii == i for (ii, jj), v in fix.items())

    def lagrangian(self, fix, pi):
        """A machine with a forced job must take a set that contains it, so its term is not capped at 0."""
        res = self.price(fix, pi)
        if any(S is None for _, S in res):
            return math.inf, res
        return sum(pi) + sum(v if self.has_forced(fix, i) else min(0.0, v) for i, (v, _) in enumerate(res)), res


def col_cost(I, i, S):
    return float(sum(I["c"][i][j] for j in S))


def rmp(I, cols, M=1000.0):
    n, m = I["n"], I["m"]; N = len(cols)
    c = [col_cost(I, i, S) for i, S in cols] + [M] * n
    Aeq = np.zeros((n, N + n))
    for k, (i, S) in enumerate(cols):
        for j in S:
            Aeq[j, k] = 1.0
    Aeq[:, N:] = np.eye(n)
    Aub = np.zeros((m, N + n))
    for k, (i, S) in enumerate(cols):
        Aub[i, k] = 1.0
    res = linprog(c, A_ub=Aub, b_ub=np.ones(m), A_eq=Aeq, b_eq=np.ones(n), bounds=[(0, None)] * (N + n), method="highs")
    return res.fun, res.x, list(res.eqlin.marginals), list(res.ineqlin.marginals)


def allowed(eng, fix, col):
    i, S = col
    return all(eng.status(fix, i, j) != -1 for j in S) and all(j in S for j in range(eng.I["n"]) if eng.status(fix, i, j) == 1)


def column_generation(eng, fix, pool, M=1000.0, maxit=500):
    I = eng.I; cols = [col for col in pool if allowed(eng, fix, col)]
    for _ in range(maxit):
        z, x, pi, sig = rmp(I, cols, M)
        res = eng.price(fix, pi); added = False
        for i, (v, S) in enumerate(res):
            if S is not None and v - sig[i] < -1e-9 and (i, tuple(S)) not in [(a, tuple(b)) for a, b in cols]:
                cols.append((i, S)); added = True
        if not added:
            break
    N = len(cols); infeasible = x[N:].sum() > 1e-7
    xij = np.zeros((I["m"], I["n"]))
    for k, (i, S) in enumerate(cols):
        for j in S:
            xij[i, j] += x[k]
    return dict(z=math.inf if infeasible else z, x=xij, pi=pi, cols=cols, infeasible=infeasible)


def st_r(eng, fix, pi0, r=3, t0=4.0, kappa=0.1):
    I = eng.I; n = I["n"]
    def oracle(u):
        L, res = eng.lagrangian(fix, list(u))
        if L == math.inf:
            return math.inf, None
        const, g = 0.0, np.ones(n)
        for i, (v, S) in enumerate(res):
            if v < 0 or eng.has_forced(fix, i):
                const += col_cost(I, i, S)
                for j in S:
                    g[j] -= 1.0
        return L, (const, g)
    u = np.array(pi0, float); Lc, cut = oracle(u)
    if cut is None:
        return math.inf
    cuts = [cut]; best = Lc; t = t0
    for _ in range(r - 1):
        negf = lambda z: -(z[n] - np.sum((z[:n] - u) ** 2) / (2 * t))
        cons = [{"type": "ineq", "fun": (lambda z, c=c, g=g: c + np.dot(g, z[:n]) - z[n])} for c, g in cuts]
        sol = minimize(negf, np.concatenate([u, [Lc]]), constraints=cons, bounds=[(None, None)] * (n + 1), method="SLSQP",
                       options=dict(ftol=1e-12, maxiter=500))
        un = sol.x[:n]; pred = sol.x[n] - Lc
        if pred <= 1e-9:
            break
        Ln, cut = oracle(un)
        if cut is None:
            return math.inf
        cuts.append(cut); best = max(best, Ln)
        if Ln >= Lc + kappa * pred:
            u, Lc, t = un, Ln, t * 2
        else:
            t = max(t / 2, 1e-4)
    return best


def report_children(eng, fix, pi):
    """First-order child values of every child 'job j on machine i' at the parent's pi, all from one report:
    L = sum pi + plus[i][j] + sum_{k != i} minus[k][j]  (each machine takes the best set; empty allowed via min with 0
    when the machine has no forced job)."""
    I = eng.I; plus, minus = eng.report(fix, pi); out = {}
    has_forced = [any(eng.status(fix, i, j) == 1 for j in range(I["n"])) for i in range(I["m"])]
    cap0 = lambda i, v: v if has_forced[i] else min(0.0, v)
    for i in range(I["m"]):
        for j in range(I["n"]):
            if eng.status(fix, i, j) != 0:
                continue
            v = sum(pi) + plus[i][j] + sum(cap0(k, minus[k][j]) for k in range(I["m"]) if k != i)
            out[(i, j)] = v if v < math.inf else math.inf
    return out


def truncated_cg(eng, fix, pool, r, M=1000.0):
    """r rounds of column generation on the child, starting from the parent's columns: each round solves the child's
    restricted master and prices once exactly; returns the best Lagrangian value seen (a valid bound)."""
    I = eng.I; cols = [col for col in pool if allowed(eng, fix, col)]; best = -math.inf
    for _ in range(r):
        z, x, pi, sig = rmp(I, cols, M)
        L, res = eng.lagrangian(fix, pi)
        if L == math.inf:
            return math.inf
        best = max(best, L); added = False
        for i, (v, S) in enumerate(res):
            if S is not None and v - sig[i] < -1e-9 and (i, tuple(S)) not in [(a, tuple(b)) for a, b in cols]:
                cols.append((i, S)); added = True
        pool.extend(c for c in cols if c not in pool)
        if not added:
            best = max(best, z) if x[len(cols):].sum() < 1e-7 else best   # converged: the child LP itself
            break
    return best


def estimate(eng, fix, how, pi, pool):
    if how in ("cr1", "cr2", "cr3"):
        return truncated_cg(eng, fix, pool, int(how[2]))
    if how == "first":
        return eng.lagrangian(fix, pi)[0]
    if how == "st3":
        return st_r(eng, fix, pi, 3)
    if how == "exact":
        r = column_generation(eng, fix, pool); pool.extend(c for c in r["cols"] if c not in pool)
        return r["z"]
    raise ValueError(how)


def joint_min(eng, fix, lam, rho, time_limit=120.0, secants=6):
    """The augmented Lagrangian node bound (tier 2): min over whole choices (one feasible job set per machine under the
    fixings) of  c.x + lam.(s - 1) + rho/2 |s - 1|^2,  s_j = number of machines that take job j. Solved exactly as a 0-1
    program in the x_ij: the penalty of job j is a convex function of the whole number s_j, so it is the largest of its
    secants through consecutive whole numbers. Valid for every lam and rho >= 0. Returns (bound, certified cost or None)."""
    from scipy.optimize import milp, Bounds, LinearConstraint
    from scipy.sparse import lil_matrix
    import time as _t
    I = eng.I; m, n = I["m"], I["n"]; N = m * n; K = min(m, secants)
    lo = np.zeros(N + n); hi = np.ones(N + n); lo[N:] = -np.inf; hi[N:] = np.inf
    for i in range(m):
        for j in range(n):
            st = eng.status(fix, i, j)
            if st == -1:
                hi[i * n + j] = 0
            elif st == 1:
                lo[i * n + j] = 1
    f = lambda s: lam * (s - 1) + 0.5 * rho * (s - 1) ** 2
    A = lil_matrix((m + K * n, N + n)); bl, bu = [], []
    for i in range(m):
        for j in range(n):
            A[i, i * n + j] = I["w"][i][j]
        bl.append(-np.inf); bu.append(float(I["d"][i]))
    r = m
    for k in range(K):
        slope = f(k + 1) - f(k); const = f(k) - slope * k
        for j in range(n):
            for i in range(m):
                A[r, i * n + j] = -slope[j]
            A[r, N + j] = 1.0; bl.append(const[j]); bu.append(np.inf); r += 1
    c = np.concatenate([np.asarray(I["c"], float).ravel(), np.ones(n)])
    t0 = _t.perf_counter()
    res = milp(c, integrality=np.concatenate([np.ones(N), np.zeros(n)]), bounds=Bounds(lo, hi),
               constraints=LinearConstraint(A.tocsr(), np.array(bl), np.array(bu)), options={"time_limit": time_limit, "mip_rel_gap": 0.0})
    eng.joint_calls = getattr(eng, "joint_calls", 0) + 1; eng.joint_seconds = getattr(eng, "joint_seconds", 0.0) + _t.perf_counter() - t0
    if res.x is None:
        return (float(res.mip_dual_bound) if res.mip_dual_bound is not None else -math.inf), None
    x = np.rint(res.x[:N]).reshape(m, n); s = x.sum(0); ok = res.status == 0
    bound = float(res.fun) if ok else float(res.mip_dual_bound)
    cert = float((np.asarray(I["c"]) * x).sum()) if ok and np.all(s == 1) else None
    return bound, cert


def price_and_branch_ub(eng, cols, M=1000.0):
    """The base case: the 0-1 restricted master on the columns column generation produced at the root."""
    from scipy.optimize import milp, Bounds, LinearConstraint
    I = eng.I; n, m = I["n"], I["m"]; N = len(cols)
    if N == 0:
        return math.inf
    A = np.zeros((n + m, N))
    for k, (i, S) in enumerate(cols):
        A[n + i, k] = 1.0
        for j in S:
            A[j, k] = 1.0
    c = np.array([col_cost(I, i, S) for i, S in cols])
    res = milp(c, integrality=np.ones(N), bounds=Bounds(0, 1),
               constraints=LinearConstraint(A, np.concatenate([np.ones(n), np.zeros(m)]), np.concatenate([np.ones(n), np.ones(m)])))
    return float(res.fun) if res.status == 0 else math.inf


def solve(eng, rule, M=1000.0, node_limit=5000, init_ub=False, al=None, time_limit=None):
    """al = None (tier 1, the LP bound) or "c1": at a node that the LP bound cannot close while an incumbent UB is known,
    one augmented Lagrangian bound at the LP duals with rho = 2 (UB - 1 - z) + 0.5 (just enough to close the node when its
    optimum is not below UB; otherwise the minimizer is the node's optimum and becomes the incumbent). init_ub: start from
    the base case (0-1 on the root columns), the same incumbent for every rule."""
    import time as _t
    I = eng.I; c0 = eng.calls; pool, UB, best = [], math.inf, None
    eng.joint_calls = 0; eng.joint_seconds = 0.0; t_start = _t.perf_counter(); timed_out = False
    heap = [(-math.inf, 0, dict(fix={}, tag="root"))]; cnt = 1
    nodes, dropped, log, root_floor = 0, 0, [], None
    while heap and nodes < node_limit:
        if time_limit is not None and _t.perf_counter() - t_start > time_limit:
            timed_out = True; break
        heap.sort(key=lambda h: (h[0], h[1])); key, _, nd = heap.pop(0)
        if key == math.inf or (key > -math.inf and math.ceil(key - 1e-9) >= UB):
            dropped += 1; continue
        nodes += 1
        r = column_generation(eng, nd["fix"], pool, M); pool.extend(c for c in r["cols"] if c not in pool)
        if r["infeasible"]:
            continue
        z = max(r["z"], key)
        if init_ub and nd["tag"] == "root" and UB == math.inf:
            UB = min(UB, price_and_branch_ub(eng, r["cols"], M))
        if math.ceil(z - 1e-9) >= UB:
            if nd["tag"] == "root":
                root_floor = z
            continue
        X = r["x"]
        if al == "c1" and any(EPS < v < 1 - EPS for v in X.ravel()):
            # Corollary C1: at the LP duals every infeasible whole choice pays at least rho/2 on top of z, so
            # q_rho >= min(v(node), z + rho/2). With an incumbent, one rho closes the node or finds its optimum; without
            # one, each step proves the next whole number t = ceil(z) or certifies the node's optimum.
            lam = -np.array(r["pi"])
            while True:
                t = UB - 1 if UB < math.inf else math.ceil(z - 1e-9)
                q, cert = joint_min(eng, nd["fix"], lam, max(2.0 * (t - z) + 0.5, 0.5))
                if cert is not None:
                    UB = min(UB, cert)
                if q <= z + 1e-9 or cert is not None or math.ceil(q - 1e-9) >= UB:
                    z = max(z, q); break
                z = max(z, q)
            if math.ceil(z - 1e-9) >= UB:
                if nd["tag"] == "root":
                    root_floor = z
                continue
        frac = [(i, j) for i in range(I["m"]) for j in range(I["n"]) if EPS < X[i, j] < 1 - EPS]
        if not frac:
            if z < UB:
                UB = z
            if nd["tag"] == "root":
                root_floor = z
            log.append((nd["tag"], "integer", round(z, 3))); continue
        pi = r["pi"]; floor = -math.inf
        if rule == "mf":
            i, j = min(frac, key=lambda p: (abs(X[p] - 0.5), p)); what = f"x[{i},{j}]"
            kids = [(f"{what}=1", {**nd["fix"], (i, j): 1}, z), (f"{what}=0", {**nd["fix"], (i, j): 0}, z)]
        elif rule in ("first", "st3", "strong"):
            how = {"first": "first", "st3": "st3", "strong": "exact"}[rule]; best_s, choice = -1.0, None
            for (i, j) in frac:
                f1, f0 = {**nd["fix"], (i, j): 1}, {**nd["fix"], (i, j): 0}
                e1, e0 = estimate(eng, f1, how, pi, pool), estimate(eng, f0, how, pi, pool)
                g = lambda e: 1e6 if e == math.inf else max(e - z, EPS)
                s = g(e0) * g(e1)
                if s > best_s + 1e-9:
                    best_s, choice = s, (i, j, f1, f0, e1, e0)
            i, j, f1, f0, e1, e0 = choice; what = f"x[{i},{j}]"
            kids = [(f"{what}=1", f1, max(z, e1)), (f"{what}=0", f0, max(z, e0))]
        elif rule.startswith("layer_top"):
            K = int(rule[len("layer_top")]); how = rule.split("_")[-1]
            rep = report_children(eng, nd["fix"], pi); jobs = sorted({j for _, j in frac})
            frac_of = lambda j: max(min(X[i, j], 1 - X[i, j]) for i in range(I["m"]))
            ranked = sorted(jobs, key=lambda j: (-min(rep[(i, j)] for i in range(I["m"]) if (i, j) in rep), -frac_of(j), j))[:K]
            best_w, choice = -math.inf, None
            for j in ranked:
                ch = [(f"{j}->{i}", {**nd["fix"], (i, j): 1}) for i in range(I["m"]) if eng.status(nd["fix"], i, j) == 0]
                est = [(cn, cf, estimate(eng, cf, how, pi, pool)) for cn, cf in ch]
                w = min(e for _, _, e in est)
                if w > best_w + 1e-9:
                    best_w, choice = w, (f"job {j}", est)
            what, est = choice; floor = best_w
            kids = [(f"{what}: {cn}", cf, max(z, e, floor)) for cn, cf, e in est]
        elif rule in ("layer_st3", "layer_exact", "layer_cr1", "layer_cr2", "layer_cr3", "layer_report"):
            how = rule.split("_")[1]; best_w, choice = -math.inf, None
            jobs = sorted({j for _, j in frac})
            rep = report_children(eng, nd["fix"], pi) if how == "report" else None
            if rule.startswith("layer_top"):
                pass
            for j in jobs:
                ch = [(f"{j}->{i}", {**nd["fix"], (i, j): 1}, i) for i in range(I["m"]) if eng.status(nd["fix"], i, j) == 0]
                est = [(cn, cf, rep[(i, j)] if rep is not None else estimate(eng, cf, how, pi, pool)) for cn, cf, i in ch]
                w = min(e for _, _, e in est)
                if w > best_w + 1e-9:
                    best_w, choice = w, (f"job {j}", est)
            what, est = choice; floor = best_w
            kids = [(f"{what}: {cn}", cf, max(z, e, floor)) for cn, cf, e in est]
        else:
            raise ValueError(rule)
        if nd["tag"] == "root":
            root_floor = max(z, floor)
        log.append((nd["tag"], "branch on " + what, round(z, 3)))
        for tag, f, k in kids:
            heap.append((k, cnt, dict(fix=f, tag=tag))); cnt += 1
    open_keys = [h[0] for h in heap if not (h[0] == math.inf or (h[0] > -math.inf and math.ceil(h[0] - 1e-9) >= UB))]
    lower = UB if not open_keys else min(open_keys)
    return dict(rule=rule, nodes=nodes, dropped=dropped, UB=UB, lower=lower, timed_out=timed_out, pricing_calls=eng.calls - c0,
                joint_calls=eng.joint_calls, joint_seconds=round(eng.joint_seconds, 3),
                root_bound_before_children=root_floor, solved=(not timed_out) and (not heap or nodes < node_limit), log=log)
