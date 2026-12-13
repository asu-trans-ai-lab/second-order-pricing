"""Example 1 of Hewitt and Lehuede (SNSP, IJOC, in press): path a-b-c-d, travel time 1, one vehicle costs 1 on each arc,
capacity 1.  k1 a->c q .75 windows a[1,2] b[2,3]; k2 b->d q .55 windows b[4,5] c[5,6]; k3 a->d q .65 windows a[1,4] b[2,5] c[3,6].
Time-expanded writing (their TEN-SNSP): a commodity column = its dispatch times on its arcs; a timed arc (arc, t) has an integer
number of vehicles y; capacity row  sum_k q_k x_k(arc,t) - y(arc,t) <= 0, measured in units of 0.05 vehicle (integers 15, 11, 13, 20).
Computes: LP (price-only) bound, optimum v, and the augmented bound q_rho(mu*) at shares of the threshold 2(v - L)."""
import itertools, math
import numpy as np
from scipy.optimize import linprog
Q = {1: 15, 2: 11, 3: 13}; U = 20                      # units of 0.05 vehicle
WIN = {1: [("ab", 1, 2), ("bc", 2, 3)], 2: [("bc", 4, 5), ("cd", 5, 6)], 3: [("ab", 1, 4), ("bc", 2, 5), ("cd", 3, 6)]}
def schedules(k):
    out = []
    def rec(i, tmin, acc):
        if i == len(WIN[k]): out.append(tuple(acc)); return
        arc, lo, hi = WIN[k][i]
        for t in range(max(lo, tmin), hi + 1): rec(i + 1, t + 1, acc + [(arc, t)])
    rec(0, 0, []); return out
S = {k: schedules(k) for k in Q}
TA = sorted({ta for k in Q for s in S[k] for ta in s})          # timed arcs that some column uses
def loads(sel):
    l = {ta: 0 for ta in TA}
    for k, s in sel.items():
        for ta in s: l[ta] += Q[k]
    return l
def g(a, mu, rho):                                            # best integer slack on a <= row, r = a + s, s >= 0 integer
    if rho == 0: return mu * a
    best = mu * a + 0.5 * rho * a * a
    for t in (math.floor(-mu / rho), math.ceil(-mu / rho), 0):
        if t >= a: best = min(best, mu * t + 0.5 * rho * t * t)
    return best
def joint_min(mu, rho):
    best = None
    for combo in itertools.product(*[S[k] for k in Q]):
        sel = dict(zip(Q, combo)); l = loads(sel); val = 0; r = 0
        for ta in TA:                                          # each row has its own y: minimize vehicles + penalty
            vbest = min((y + g(l[ta] - U * y, mu[ta], rho), y) for y in range(0, 4))
            val += vbest[0]
            r += max(0, l[ta] - U * vbest[1])
        if best is None or val < best[0] - 1e-12: best = (val, sel, r)
    return best
def optimum():
    return min(sum(math.ceil(l / U) for l in loads(dict(zip(Q, c))).values()) for c in itertools.product(*[S[k] for k in Q]))
def lp():
    cols = [(k, s) for k in Q for s in S[k]]; nx, ny = len(cols), len(TA)
    c = np.r_[np.zeros(nx), np.ones(ny)]
    A_eq = np.zeros((len(Q), nx + ny)); 
    for j, (k, s) in enumerate(cols): A_eq[list(Q).index(k), j] = 1
    A_ub = np.zeros((ny, nx + ny))
    for i, ta in enumerate(TA):
        for j, (k, s) in enumerate(cols):
            if ta in s: A_ub[i, j] = Q[k]
        A_ub[i, nx + i] = -U
    res = linprog(c, A_ub=A_ub, b_ub=np.zeros(ny), A_eq=A_eq, b_eq=np.ones(len(Q)), bounds=[(0, None)] * (nx + ny), method="highs")
    mu = {ta: -m for ta, m in zip(TA, res.ineqlin.marginals)}
    return res.fun, mu
if __name__ == "__main__":
    print("columns per commodity", {k: len(S[k]) for k in Q}, "timed arcs", len(TA))
    z, mu = lp(); v = optimum(); L = joint_min(mu, 0.0)[0]
    print(f"LP (price-only) {z:.4f}  L(mu*) {L:.4f}  optimum v {v}")
    thr = 2 * (v - L)
    for f in (0.01, 0.05, 0.1, 0.25, 0.5, 1.0):
        q, sel, r = joint_min(mu, f * thr)
        print(f"  rho = {f:4.2f} x threshold ({f*thr:.3f}): q = {q:.4f}  residual sum {r}  {'certificate' if r == 0 else ''}")
    q, sel, r = joint_min(mu, 0.1)                            # rho_v of Table 7, in twentieths
    print(f"  rho = 0.100 (rho_v, {0.1/thr:.2%} of threshold): q = {q:.4f}  residual sum {r}")
    # Same numbers in vehicle units: unit step delta = 0.05 vehicle, so rho scales by (1/0.05)^2 = 400 (V7.0, Section 5.4)
    s = (1 / 0.05) ** 2
    print(f"vehicle units: delta 0.05, rho* = 2(v - L)/delta^2 = {thr*s:,.0f}, 1% of rho* = {0.01*thr*s:.1f}, rho_v = {0.1*s:.0f}")
