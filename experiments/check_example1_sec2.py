"""Checks every number of Sections 2.2-2.4 (Example 1, nine paths, time limit 14).
Usage: python3 check_example1_sec2.py   -- prints each number and asserts it."""
P = {"1-2-4-6": (3, 18), "a": (5, 15), "c": (13, 13), "1-2-4-5-6": (14, 14), "b": (15, 10),
     "1-3-4-6": (16, 17), "1-3-2-4-5-6": (24, 9), "1-3-5-6": (24, 8), "1-3-4-5-6": (27, 13)}
T = 14
L = lambda mu: min(c + mu * (t - T) for c, t in P.values())
print("L(0..4) =", [L(m) for m in range(5)]); assert [L(m) for m in range(5)] == [3, 6, 7, 3, -1]
ca, ta = P["a"]; cb, tb = P["b"]
assert 0.8 * ta + 0.2 * tb == 14 and abs(0.8 * ca + 0.2 * cb - 7) < 1e-12
assert 0.8 * (ta - T) + 0.2 * (tb - T) == 0
v = 13; cc, tc = P["c"]; s = T - tc
print("gap", v - 7, "share of v %.1f%%" % (100 * (v - 7) / v))
for mu in range(5):   # corrected decomposition: v - L = mu*s* + [c_c + mu(t_c - 14) - L]
    first, second = mu * s, cc + mu * (tc - T) - L(mu)
    assert first + second == v - L(mu) and max(first, second) > 0 and first + second >= 6
    old = mu * s + (cc + mu * (tc + s - T) - L(mu))          # printed version: slack counted twice
    print(f"mu={mu}: v-L={v-L(mu)}  mu*s*={first}  distance={second}  (old formula gives {old})")
def q(rho, mu=2):     # min over paths and integer slack of c + mu r + rho/2 r^2, r = t + s - 14
    return min(c + mu * (t + k - T) + rho / 2 * (t + k - T) ** 2 for c, t in P.values() for k in range(0, 40))
for rho, want in ((0, 7), (4, 9), (10, 12), (12, 13)):
    print(f"q_{rho}(2) = {q(rho)}"); assert q(rho) == want
assert all(abs(q(r) - min(7 + r / 2, 13)) < 1e-9 for r in [x / 4 for x in range(0, 80)])
print("all Section 2.2-2.4 numbers check")
