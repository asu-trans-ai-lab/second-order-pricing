"""sop.core -- the framework of the paper in one module, laid out the same way as the doc (whole, parts, whole).

Whole  Problem P: every subunit k in U picks one column (a path in its own time-space-state network N_k);
    three row families tie the columns together (letters as in the paper, V2):
      D  each subunit picks one column              (kept in X, never penalized)
      H  occupancy h = Hx of shared resources        (supply side; capacity rows h <= u, slopes W)
      E  request rows Ex <= b or Ex = b              (demand side: each request once, transfers, a time limit)
    and Q0 is a quadratic cost the objective already carries between two columns (Q0 >= 0).
Part 1 columns come from the adapters (sop/apps/*): one file per application, each returns a Problem.
Part 2 blocks(): K = rho D'D + H'WH + rho E'E + Q0 split into blocks; on X only the cross-subunit part is left (a QAP).
Part 3 bounds: lagrangian() L(mu), dw_lp() z_DW, joint_min() q_rho(mu) (exact: branch and bound, or the
    cumulative-service-state DP), best_q() max over mu, exact() v; one_at_a_time() and k_exchange() are
    upper estimates only.
Part 4 layers(), child bounds, glb_a(), and a small tree() that runs the four node rules on any Problem.
Whole  report(): (lambda, K, R); M, the report on the E rows, is the second difference of the value (0-1).

Everything works on enumerated column pools, which is what the small applications need; the large runs
(T4, T5, T6, Solomon) use the same objects with their own pricing.
"""
from dataclasses import dataclass
import itertools, math, time
import numpy as np
from scipy.optimize import linprog
import scipy.sparse as sp

INF = math.inf


# ---------------------------------------------------------------- whole: the problem P
@dataclass(frozen=True)
class Column:
    k: object            # subunit
    cost: float          # c_p
    h: tuple = ()        # ((resource, amount), ...)   occupancy, the H rows
    e: tuple = ()        # ((row, coef), ...)          the E rows (requests and other side rows)
    name: str = ""


class Problem:
    """P = min c'x + 1/2 x'Q0x  s.t. Dx = 1 (one column per subunit), Hx = h <= u, Ex (sense) b, x in {0,1}."""

    def __init__(self, name, cols, rows=None, caps=None, Q0=None, writing="path", note="", source=""):
        self.name, self.writing, self.note, self.source = name, writing, note, source
        self.cols = list(cols)
        self.subunits = list(dict.fromkeys(c.k for c in self.cols))
        self.by_k = {k: [j for j, c in enumerate(self.cols) if c.k == k] for k in self.subunits}
        self.rows = dict(rows or {})            # E row -> (sense '=' or '<=', rhs)
        self.caps = dict(caps or {})            # H resource -> capacity u
        self.Q0 = {}                            # (j1, j2), j1 < j2, different subunits -> w >= 0
        for (a, b), w in (Q0 or {}).items():
            if w == 0: continue
            assert w > 0, "Q0 must be >= 0 (the separable Lagrangian drops it)"
            assert self.cols[a].k != self.cols[b].k, "Q0 pairs join two different subunits"
            key = (min(a, b), max(a, b)); self.Q0[key] = self.Q0.get(key, 0.0) + w
        self.q0nbr = {}
        for (a, b), w in self.Q0.items():
            self.q0nbr.setdefault(a, []).append((b, w)); self.q0nbr.setdefault(b, []).append((a, w))
        # the coupled rows that the bounds price and penalize: all E rows, and H rows that have a capacity
        self.R = [("E", r) for r in self.rows] + [("H", w) for w in self.caps]
        self.ridx = {rr: i for i, rr in enumerate(self.R)}
        self.sense = [self.rows[r][0] if t == "E" else "<=" for t, r in self.R]
        self.rhs = np.array([self.rows[r][1] if t == "E" else self.caps[r] for t, r in self.R], float)
        self.load = []                          # column -> {coupled row index: coefficient}
        for c in self.cols:
            a = {}
            for r, v in c.e:
                if r in self.rows: a[self.ridx[("E", r)]] = a.get(self.ridx[("E", r)], 0) + v
            for w, v in c.h:
                if w in self.caps: a[self.ridx[("H", w)]] = a.get(self.ridx[("H", w)], 0) + v
            self.load.append(a)

    # -- helpers
    def k_index(self):
        return {k: i for i, k in enumerate(self.subunits)}

    def usage(self, sel):
        n = np.zeros(len(self.R))
        for j in sel:
            for i, v in self.load[j].items(): n[i] += v
        return n

    def q0_of(self, sel):
        s = set(sel); tot = 0.0
        for j in sel:
            for j2, w in self.q0nbr.get(j, ()):
                if j2 in s and j < j2: tot += w
        return tot

    def objective(self, sel):
        return sum(self.cols[j].cost for j in sel) + self.q0_of(sel)

    def feasible(self, sel):
        n = self.usage(sel)
        return all((abs(n[i] - self.rhs[i]) < 1e-9) if self.sense[i] == "=" else (n[i] <= self.rhs[i] + 1e-9)
                   for i in range(len(self.R)))

    def residual(self, sel, mu=None, rho=0.0):
        """r = Ex + s - b with the best integer slack s >= 0 for the <= rows (at mu, rho)."""
        n = self.usage(sel); mu = np.zeros(len(self.R)) if mu is None else mu
        return np.array([row_term(n[i], self.rhs[i], self.sense[i], mu[i], rho)[1] for i in range(len(self.R))])


def row_term(n, b, sense, mu, rho):
    """min over integer slack s >= 0 of mu r + rho/2 r^2, r = n + s - b ('<=' rows); r = n - b for '=' rows."""
    e = n - b
    if sense == "=" or rho == 0:
        if sense != "=" and rho == 0 and mu < 0: raise ValueError("mu must be >= 0 on <= rows")
        return mu * e + 0.5 * rho * e * e, e
    s_star = max(0.0, -mu / rho - e)
    best = None
    for s in {math.floor(s_star), math.ceil(s_star), 0}:
        s = max(s, 0); r = e + s; val = mu * r + 0.5 * rho * r * r
        if best is None or val < best[0] - 1e-12: best = (val, r)
    return best


def row_term_relaxed(n, b, sense, mu, rho):
    """the same with a real slack: a convex lower bound of row_term, used inside branch and bound."""
    e = n - b
    if sense == "=" or rho == 0: return mu * e + 0.5 * rho * e * e
    return mu * e + 0.5 * rho * e * e if e >= -mu / rho else -mu * mu / (2 * rho)


def al_value(P, sel, mu, rho):
    """the augmented objective of one selection: c'x + Q0 + sum_rows [mu r + rho/2 r^2]."""
    n = P.usage(sel)
    return P.objective(sel) + sum(row_term(n[i], P.rhs[i], P.sense[i], mu[i], rho)[0] for i in range(len(P.R)))


# ---------------------------------------------------------------- Part 2: K and its blocks
def matrices(P):
    """D (subunits x columns), H (resources x columns), E (rows x columns) as sparse matrices."""
    N = len(P.cols); kid = P.k_index()
    res = list(dict.fromkeys(w for c in P.cols for w, _ in c.h)); rid = {w: i for i, w in enumerate(res)}
    erows = list(dict.fromkeys(r for c in P.cols for r, _ in c.e)); gid = {r: i for i, r in enumerate(erows)}
    D = sp.csr_matrix((np.ones(N), ([kid[c.k] for c in P.cols], range(N))), shape=(len(kid), N))
    hi, hj, hv, gi, gj, gv = [], [], [], [], [], []
    for j, c in enumerate(P.cols):
        for w, v in c.h: hi.append(rid[w]); hj.append(j); hv.append(v)
        for r, v in c.e: gi.append(gid[r]); gj.append(j); gv.append(v)
    H = sp.csr_matrix((hv, (hi, hj)), shape=(len(res), N))
    E = sp.csr_matrix((gv, (gi, gj)), shape=(len(erows), N))
    return D, H, E


def blocks(P, rho=1.0):
    """mass of the off-diagonal entries of K = rho D'D + H'WH + rho E'E + Q0 (W = rho I here) and of Q0, split into
    same-subunit pairs (they vanish on X: a subunit picks one column) and cross-subunit pairs (the QAP)."""
    D, H, E = matrices(P); kid = P.k_index(); ks = np.array([kid[c.k] for c in P.cols])
    out = {}
    for name, A in (("DD", D), ("HWH", H), ("EE", E)):
        M = (A.T @ A).tocoo()
        off = M.row < M.col
        same = off & (ks[M.row] == ks[M.col]); cross = off & (ks[M.row] != ks[M.col])
        out[name] = dict(same=float(rho * M.data[same].sum()), cross=float(rho * M.data[cross].sum()),
                         cross_pairs=int(cross.sum()))
    out["Q0"] = dict(same=0.0, cross=float(sum(P.Q0.values())), cross_pairs=len(P.Q0))
    return out


def cross_at(P, sel, rho=1.0):
    """the cross terms that are switched on by one selection, block by block."""
    D, H, E = matrices(P); s = sorted(sel); out = {}
    for name, A in (("HWH", H), ("EE", E)):
        B = A[:, s].toarray(); M = B.T @ B
        out[name] = float(rho * (M.sum() - np.trace(M)) / 2)
    out["Q0"] = P.q0_of(sel); out["DD"] = 0.0
    return out


# ---------------------------------------------------------------- Part 3: bounds
def lagrangian(P, mu, allowed=None):
    """L(mu) = sum_k min_j (c_j + mu'a_j) - mu'b. Separable; drops Q0 (>= 0), so it stays a lower bound."""
    tot = -float(mu @ P.rhs); arg = []
    for k in P.subunits:
        cand = allowed[k] if allowed else P.by_k[k]
        if not cand: return INF, None
        j = min(cand, key=lambda j: P.cols[j].cost + sum(mu[i] * v for i, v in P.load[j].items()))
        tot += P.cols[j].cost + sum(mu[i] * v for i, v in P.load[j].items()); arg.append(j)
    return tot, tuple(arg)


def dw_lp(P, allowed=None):
    """z_DW = max_mu L(mu): the master LP over the pool (Q0 dropped). Returns (value, lambda, mu*)."""
    cols = [j for k in P.subunits for j in (allowed[k] if allowed else P.by_k[k])]
    if any(not (allowed[k] if allowed else P.by_k[k]) for k in P.subunits): return INF, None, None
    kid = P.k_index(); m = len(P.R); nk = len(P.subunits)
    Aeq = np.zeros((nk, len(cols))); beq = np.ones(nk); rows_eq = [i for i in range(m) if P.sense[i] == "="]
    rows_ub = [i for i in range(m) if P.sense[i] != "="]
    A1 = np.zeros((len(rows_eq), len(cols))); A2 = np.zeros((len(rows_ub), len(cols)))
    for t, j in enumerate(cols):
        Aeq[kid[P.cols[j].k], t] = 1
        for i, v in P.load[j].items():
            if P.sense[i] == "=": A1[rows_eq.index(i), t] = v
            else: A2[rows_ub.index(i), t] = v
    r = linprog([P.cols[j].cost for j in cols], A_ub=A2 if rows_ub else None, b_ub=P.rhs[rows_ub] if rows_ub else None,
                A_eq=np.vstack([Aeq, A1]), b_eq=np.r_[beq, P.rhs[rows_eq]], bounds=(0, None), method="highs")
    if r.status != 0: return INF, None, None
    mu = np.zeros(m)
    for t, i in enumerate(rows_eq): mu[i] = -r.eqlin.marginals[nk + t]
    for t, i in enumerate(rows_ub): mu[i] = -r.ineqlin.marginals[t]
    lam = {j: x for j, x in zip(cols, r.x) if x > 1e-9}
    return float(r.fun), lam, mu


def joint_min(P, mu, rho, allowed=None, hard=False, time_limit=600):
    """q_rho(mu) = min over X of the augmented objective (exact, depth-first branch and bound).
    hard=True: the original problem (rows enforced, no prices): returns v.
    Lower bound inside: partial value + sum of the remaining subunits' least cost + each row's least term over
    the usage range the remaining subunits can still reach (a real slack: a valid relaxation)."""
    ks = P.subunits; m = len(P.R); t0 = time.time()
    if not hard and not P.Q0 and 0 < m <= 12:          # the cumulative-service-state DP is exact and fast here
        q, sel, st = cumulative_dp(P, mu, rho, allowed=allowed)
        if sel is not None:
            kid = {k: i for i, k in enumerate(P.subunits)}
            return q, tuple(sorted(sel, key=lambda j: kid[P.cols[j].k])), dict(nodes=st["states"], dp=True)
    cand = {k: list(allowed[k] if allowed else P.by_k[k]) for k in ks}
    if any(not cand[k] for k in ks): return INF, None, dict(nodes=0)
    def est(j): return P.cols[j].cost + (0 if hard else sum(mu[i] * v for i, v in P.load[j].items()))
    for k in ks: cand[k].sort(key=est)
    order = sorted(ks, key=lambda k: len(cand[k]))
    K = len(order)
    mincost = [min(P.cols[j].cost for j in cand[k]) for k in order]
    lo = np.zeros((K + 1, m)); hi = np.zeros((K + 1, m))            # usage the subunits from position t on can add
    for t in range(K - 1, -1, -1):
        k = order[t]; L = np.full(m, INF); U = np.full(m, -INF)
        for j in cand[k]:
            a = np.zeros(m)
            for i, v in P.load[j].items(): a[i] = v
            L = np.minimum(L, a); U = np.maximum(U, a)
        lo[t] = lo[t + 1] + L; hi[t] = hi[t + 1] + U
    remc = np.r_[np.cumsum(mincost[::-1])[::-1], 0.0]
    best = [INF, None, INF]; stats = dict(nodes=0, timed_out=False)

    def rowbound(n, t):
        if hard:
            for i in range(m):
                if n[i] + lo[t][i] > P.rhs[i] + 1e-9: return INF
                if P.sense[i] == "=" and n[i] + hi[t][i] < P.rhs[i] - 1e-9: return INF
            return 0.0
        tot = 0.0
        for i in range(m):
            a, b = n[i] + lo[t][i], n[i] + hi[t][i]
            st = P.rhs[i] - mu[i] / rho if rho > 0 else (a if mu[i] >= 0 else b)
            x = min(max(st, a), b)
            tot += min(row_term_relaxed(x, P.rhs[i], P.sense[i], mu[i], rho),
                       row_term_relaxed(a, P.rhs[i], P.sense[i], mu[i], rho),
                       row_term_relaxed(b, P.rhs[i], P.sense[i], mu[i], rho))
        return tot

    sel = []; n = np.zeros(m)
    def dfs(t, part):
        stats["nodes"] += 1
        if time.time() - t0 > time_limit: stats["timed_out"] = True; return
        if t == K:
            terms = [] if hard else [row_term(n[i], P.rhs[i], P.sense[i], mu[i], rho) for i in range(m)]
            val = part + sum(tv for tv, _ in terms)
            if hard and not P.feasible(sel): return
            res = sum(rr * rr for _, rr in terms)
            if val < best[0] - 1e-9 or (abs(val - best[0]) <= 1e-9 and res < best[2]):   # ties: r = 0 first
                best[0], best[1], best[2] = val, tuple(sel), res
            return
        if part + remc[t] + rowbound(n, t) > best[0] + 1e-9: return
        for j in cand[order[t]]:
            add = P.cols[j].cost + sum(w for j2, w in P.q0nbr.get(j, ()) if j2 in sel)
            for i, v in P.load[j].items(): n[i] += v
            sel.append(j)
            if part + add + remc[t + 1] + rowbound(n, t + 1) <= best[0] + 1e-9: dfs(t + 1, part + add)
            sel.pop()
            for i, v in P.load[j].items(): n[i] -= v
    dfs(0, 0.0)
    return best[0], best[1], stats


def exact(P, allowed=None, time_limit=600):
    """v: the optimum of P (hard rows)."""
    return joint_min(P, np.zeros(len(P.R)), 0.0, allowed=allowed, hard=True, time_limit=time_limit)


def cumulative_dp(P, mu, rho, allowed=None):
    """the joint minimum by dynamic programming over the subunits, state = cumulative use of the E (and capacity) rows (the cumulative
    service state across subunits). Exact when Q0 = 0: the penalty only reads the final usage Gx."""
    assert not P.Q0, "the cumulative DP needs Q0 = 0; use joint_min"
    m = len(P.R); states = {tuple([0.0] * m): (0.0, ())}; count = 1
    for k in P.subunits:
        nxt = {}
        if not (allowed[k] if allowed else P.by_k[k]): return INF, None, dict(states=count)
        for s, (c, path) in states.items():
            for j in (allowed[k] if allowed else P.by_k[k]):
                s2 = list(s)
                for i, v in P.load[j].items(): s2[i] += v
                s2 = tuple(s2); c2 = c + P.cols[j].cost
                if s2 not in nxt or c2 < nxt[s2][0] - 1e-12: nxt[s2] = (c2, path + (j,))
        states = nxt; count += len(states)
    best = (INF, None, INF)
    for s, (c, path) in states.items():
        terms = [row_term(s[i], P.rhs[i], P.sense[i], mu[i], rho) for i in range(m)]
        val = c + sum(tv for tv, _ in terms); res = sum(r * r for _, r in terms)
        if val < best[0] - 1e-9 or (abs(val - best[0]) <= 1e-9 and res < best[2]): best = (val, path, res)
    return best[0], best[1], dict(states=count)


def project(P, mu):
    return np.array([x if P.sense[i] == "=" else max(x, 0.0) for i, x in enumerate(mu)])


def best_q(P, rho, mu0=None, iters=40, allowed=None):
    """max over mu of q_rho(mu) (concave in mu). One row: golden-section search. Several rows: at each step try the
    multiplier step mu + rho r and a diminishing subgradient step, keep the better, remember the best value seen.
    Any mu gives a valid bound; this only searches for a good one."""
    m = len(P.R)
    def q_at(mu):
        q, sel, _ = joint_min(P, mu, rho, allowed=allowed)
        return q, sel
    if m == 1:
        big = 2 * max(abs(c.cost) for c in P.cols) + 10
        lo, hi = (0.0 if P.sense[0] != "=" else -big), big
        g = (5 ** 0.5 - 1) / 2
        a, b = hi - g * (hi - lo), lo + g * (hi - lo); fa, fb = q_at(np.array([a]))[0], q_at(np.array([b]))[0]
        for _ in range(iters):
            if fa < fb: lo, a, fa = a, b, fb; b = lo + g * (hi - lo); fb = q_at(np.array([b]))[0]
            else: hi, b, fb = b, a, fa; a = hi - g * (hi - lo); fa = q_at(np.array([a]))[0]
        cands = [np.array([x]) for x in (a, b, 0.0 if P.sense[0] != "=" else a)]
        if mu0 is not None: cands.append(project(P, np.array(mu0, float)))
        best = max(((q_at(c)[0], c) for c in cands), key=lambda t: t[0])
        return best[0], best[1], q_at(best[1])[1]
    mu = project(P, np.zeros(m) if mu0 is None else np.array(mu0, float))
    q, sel = q_at(mu); best = (q, mu.copy(), sel)
    for k in range(iters):
        r = P.residual(sel, mu, rho)
        if np.all(np.abs(r) < 1e-9): break
        step = max(1.0, abs(best[0])) / (k + 1) / max(1.0, float(r @ r))
        trials = [project(P, mu + rho * r), project(P, mu + step * r)]
        vals = [q_at(t) for t in trials]
        i = int(np.argmax([v[0] for v in vals])); mu, (q, sel) = trials[i], vals[i]
        if q > best[0] + 1e-12: best = (q, mu.copy(), sel)
    return best


def one_at_a_time(P, mu, rho, start=None, allowed=None, sweeps=100):
    """Gauss-Seidel / ADMM-style: re-optimize one subunit with the others fixed until nothing changes.
    Its value is an UPPER estimate of q_rho(mu); it can stop above the joint minimum."""
    cand = {k: (allowed[k] if allowed else P.by_k[k]) for k in P.subunits}
    sel = list(start) if start else [min(cand[k], key=lambda j: P.cols[j].cost) for k in P.subunits]
    for _ in range(sweeps):
        changed = False
        for t, k in enumerate(P.subunits):
            cur = al_value(P, sel, mu, rho)
            for j in cand[k]:
                trial = sel.copy(); trial[t] = j; v = al_value(P, trial, mu, rho)
                if v < cur - 1e-9: sel, cur, changed = trial, v, True
        if not changed: break
    return al_value(P, sel, mu, rho), tuple(sel)


def k_exchange(P, mu, rho, start, k=2, allowed=None, top=None, sweeps=50):
    """move k subunits together (all their column combinations, optionally the `top` cheapest of each) until no
    move of k improves. An UPPER estimate of q_rho(mu); with hard rows it gives incumbents U."""
    cand = {kk: (allowed[kk] if allowed else P.by_k[kk]) for kk in P.subunits}
    if top: cand = {kk: sorted(v, key=lambda j: P.cols[j].cost)[:top] for kk, v in cand.items()}
    sel = list(start); cur = al_value(P, sel, mu, rho)
    for _ in range(sweeps):
        improved = False
        for group in itertools.combinations(range(len(P.subunits)), k):
            for combo in itertools.product(*[cand[P.subunits[t]] for t in group]):
                trial = sel.copy()
                for t, j in zip(group, combo): trial[t] = j
                v = al_value(P, trial, mu, rho)
                if v < cur - 1e-9: sel, cur, improved = trial, v, True
        if not improved: break
    return cur, tuple(sel)


def rho_c1(z, U):
    """Corollary C1 (integer objective, incumbent U, linear bound z): prune when z > U - 1; otherwise this rho
    makes one joint minimum either prune the node or return a better solution with r = 0."""
    return None if z > U - 1 + 1e-9 else 2 * (U - 1 - z) + 1e-6


# ---------------------------------------------------------------- Part 4: layers and GLB-A
def row_layers(P, allowed=None):
    """one layer per E row with '=' 1 and 0/1 coefficients: 'which subunit serves row r'.
    child (r, k): subunit k keeps only its columns that cover r; every other subunit keeps only columns that do not.
    The restriction is on each N_k (the pricing domain): no row is added to the master."""
    out = []
    base = {k: list(allowed[k] if allowed else P.by_k[k]) for k in P.subunits}
    for t, r in P.R:
        if t != "E": continue
        sense, b = P.rows[r]; i = P.ridx[("E", r)]
        if sense != "=" or b != 1: continue
        covers = lambda j: P.load[j].get(i, 0) > 0
        kids = []
        for k in P.subunits:
            if not any(covers(j) for j in base[k]): continue
            child = {kk: [j for j in base[kk] if (covers(j) if kk == k else not covers(j))] for kk in P.subunits}
            kids.append(((r, k), child))
        if len(kids) >= 2: out.append((r, kids))
    return out


def glb_a(P, layer, bound):
    """GLB-A(layer) = min over children of the child's bound (each child re-priced)."""
    return min(bound(child) for _, child in layer[1])


def tree(P, node_bound="lp", rule="mf", rho_mode="c1", node_limit=10000, time_limit=600):
    """a small branch-and-price tree over the pool with the paper's switches:
    node_bound 'lp' (z_DW only) or 'al' (max of z_DW and one joint minimum at mu*, rho by Corollary C1);
    rule 'mf' (the layer of the most fractional row) or 'layer' (GLB-A over the candidate layers).
    Returns nodes, bound solves, the optimum found. Integer objective assumed for C1."""
    t0 = time.time(); U = INF; best = None; nodes = 0; solves = 0
    stack = [{k: list(P.by_k[k]) for k in P.subunits}]
    def lpb(al):
        nonlocal solves; solves += 1; return dw_lp(P, al)[0]
    while stack and nodes < node_limit and time.time() - t0 < time_limit:
        al = stack.pop(); nodes += 1
        z, lam, mu = dw_lp(P, al); solves += 1
        if z >= U - 1e-9: continue
        if lam and all(abs(x - 1) < 1e-9 for x in lam.values()):
            sel = tuple(sorted(lam, key=lambda j: P.subunits.index(P.cols[j].k)))
            v = P.objective(sel)
            if P.feasible(sel) and v < U: U, best = v, sel
            if not P.Q0: continue
        if node_bound == "al" and U < INF:
            rho = rho_c1(math.ceil(z - 1e-9), U)
            if rho is None: continue
            q, sel, _ = joint_min(P, mu, rho, allowed=al); solves += 1
            if q > U - 1 + 1e-9: continue
            if sel is not None and np.all(np.abs(P.residual(sel, mu, rho)) < 1e-9):
                U, best = P.objective(sel), sel; continue
        lays = row_layers(P, al)
        if not lays:
            v, sel, _ = exact(P, allowed=al); solves += 1
            if sel is not None and v < U: U, best = v, sel
            continue
        if rule == "layer":
            scored = [(glb_a(P, L, lpb), L) for L in lays]
            L = max(scored, key=lambda s: s[0])[1]
        else:
            frac = {}
            for j, x in (lam or {}).items():
                for i, v in P.load[j].items():
                    t, r = P.R[i]
                    if t == "E": frac[(r, P.cols[j].k)] = frac.get((r, P.cols[j].k), 0) + x
            def score(L):
                return max(min(frac.get((r, k), 0), 1 - frac.get((r, k), 0)) for (r, k), _ in L[1])
            L = max(lays, key=score)
        for _, child in L[1]:
            if all(child[k] for k in P.subunits): stack.append(child)
    return dict(nodes=nodes, solves=solves, value=U, sel=best, proven=not stack, secs=time.time() - t0)


# ---------------------------------------------------------------- whole: the report (lambda, M, R)
def report(P, rho, mu=None, grid=(0.25, 0.5, 1, 2, 4, 8, 16, 32, 64)):
    """lambda: the prices (LP duals); M: the blocks, and the cross terms switched on at the joint argmin;
    R: the range of rho on the grid over which the joint argmin stays the same."""
    z, lam, mu_lp = dw_lp(P)
    mu = mu_lp if mu is None else mu
    q, sel, _ = joint_min(P, mu, rho)
    args = {g: joint_min(P, mu, g)[1] for g in grid}
    same = [g for g in grid if args[g] == sel]
    return dict(z_dw=z, mu=mu.tolist() if mu is not None else None, q=q, sel=sel,
                blocks=blocks(P, rho), cross_at_argmin=cross_at(P, sel, rho) if sel else None,
                R=(min(same), max(same)) if same else None)
