"""Two independent checks of the augmented bound (Propositions 1-2, Steps 1-3 of the paper), used by Lesson 2c.
Check 1: Example 1 (Ahuja, Magnanti and Orlin 1993, Fig. 16.1), every path and whole slack 0..40,
         prices 0..6 by 0.5, penalties 0..30 by 0.25.
Check 2: 400 random pure integer programs (2-3 subunits, 2-3 columns each, 0-2 E rows, 1-2 G rows, integer data),
         brute force over every choice and every slack 0..12, 3 random prices each (free on E rows, >= 0 on G rows).
Usage: python teaching/labs/proof_checks.py [OUT.json]
The two checks share no code with sop/ or experiments/: each enumerates its own choices and slacks."""
import sys, json, itertools
import numpy as np

# ---------- Check 1 ----------
PATHS = [("1-2-4-6", 3, 18), ("a", 5, 15), ("c", 13, 13), ("1-2-4-5-6", 14, 14), ("b", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
T, SMAX = 14, 40


def worth(c, t, s, mu, rho):
    r = t + s - T
    return c + mu * r + rho / 2 * r * r, r


def q_arg(mu, rho):
    best, arg = np.inf, []
    for n, c, t in PATHS:
        for s in range(SMAX + 1):
            w, r = worth(c, t, s, mu, rho)
            if w < best - 1e-12: best, arg = w, [(n, s, r)]
            elif abs(w - best) <= 1e-12: arg.append((n, s, r))
    return best, arg


def check1():
    L = lambda mu: min(c + mu * (t - T) for _, c, t in PATHS)
    v = min(c for _, c, t in PATHS if t <= T)
    cost = {n: c for n, c, _ in PATHS}
    checks, bad = 0, []
    for mu in np.arange(0, 6.01, 0.5):
        Lm = L(mu); rstar = 2 * (v - Lm); prev = -np.inf
        for rho in np.arange(0, 30.01, 0.25):
            q, arg = q_arg(mu, rho); checks += 3
            if q > v + 1e-9: bad.append("P1a")
            if q < prev - 1e-9: bad.append("P1b")
            if q < Lm - 1e-9: bad.append("P1c")
            prev = q
            for n, c, t in PATHS:
                for s in range(SMAX + 1):
                    w, r = worth(c, t, s, mu, rho)
                    if r != 0:
                        checks += 3
                        if r * r < 1: bad.append("S1")
                        if w < Lm + rho / 2 - 1e-9: bad.append("S2")
                        if rho >= rstar and w < v - 1e-9: bad.append("S3")
            if rho >= rstar:
                checks += 1
                if abs(q - v) > 1e-9: bad.append("P2a")
            if rho > rstar:
                checks += 1
                if any(r != 0 for _, _, r in arg): bad.append("P2b")
            for n, s, r in arg:
                if r == 0:
                    checks += 1
                    if abs(cost[n] - v) > 1e-9: bad.append("P2c")
    qs = {rho: q_arg(2, rho)[0] for rho in (0, 4, 10, 11.99, 12, 14)}
    return dict(L=L(2), v=v, rho_star=2 * (v - L(2)), q_at_price_2=qs, checks=checks, violations=len(bad),
                node_rule_t14=q_arg(2, 2 * (14 - 7)))


# ---------- Check 2 ----------
def choices(cols):
    off = np.cumsum([0] + cols[:-1])
    for pick in itertools.product(*[range(k) for k in cols]):
        x = np.zeros(sum(cols), int); x[[o + p for o, p in zip(off, pick)]] = 1
        yield x


def check2(n_inst=400, seed=20261208):
    rng = np.random.default_rng(seed)
    done, checks, bad = 0, 0, []
    while done < n_inst:
        k = rng.integers(2, 4); cols = [int(rng.integers(2, 4)) for _ in range(k)]; n = sum(cols)
        mE, mG = int(rng.integers(0, 3)), int(rng.integers(1, 3))
        AE, bE = rng.integers(0, 2, (mE, n)), rng.integers(0, 3, mE)
        AG, bG = rng.integers(0, 4, (mG, n)), rng.integers(1, 7, mG)
        cost = rng.integers(0, 15, n).astype(float)
        X = list(choices(cols))
        feas = [cost @ x for x in X if np.all(AE @ x == bE) and np.all(AG @ x <= bG)]
        if not feas: continue
        v = min(feas); done += 1
        for _ in range(3):
            mu = np.concatenate([rng.uniform(-4, 4, mE), rng.uniform(0, 4, mG)])
            Lm = min(cost @ x + mu @ np.concatenate([AE @ x - bE, AG @ x - bG]) for x in X)
            rstar = 2 * (v - Lm); prev = -np.inf
            rhos = sorted(set([0, 0.5, 1, 2, 5, rstar, rstar + 0.5, rstar + 3]) | set(rng.uniform(0, rstar + 5, 3)))
            for rho in rhos:
                best, argr = np.inf, []
                for x in X:
                    c = cost @ x
                    for s in itertools.product(range(13), repeat=mG):
                        r = np.concatenate([AE @ x - bE, AG @ x - bG + np.array(s)])
                        w = c + mu @ r + rho / 2 * (r @ r)
                        if np.any(r != 0):
                            checks += 2
                            if r @ r < 1: bad.append("S1")
                            if w < Lm + rho / 2 - 1e-7: bad.append("S2")
                        if w < best - 1e-9: best, argr = w, [r]
                        elif abs(w - best) <= 1e-9: argr.append(r)
                checks += 3
                if best > v + 1e-7: bad.append("P1a")
                if best < prev - 1e-7: bad.append("P1b")
                if best < Lm - 1e-7: bad.append("P1c")
                prev = best
                if rho >= rstar - 1e-12:
                    checks += 1
                    if abs(best - v) > 1e-7: bad.append("P2a")
                if rho > rstar + 1e-9:
                    checks += 1
                    if any(np.any(r != 0) for r in argr): bad.append("P2b")
    return dict(instances=done, checks=checks, violations=len(bad))


if __name__ == "__main__":
    out = dict(example1=check1(), random_integer_programs=check2(),
               continuous_counterpart=dict(mix_worth_any_rho=0.8 * 5 + 0.2 * 15,
                                           rho_if_smallest_miss_1e_minus_4=2 * 6 / (1e-4) ** 2))
    json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "proof_checks.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
