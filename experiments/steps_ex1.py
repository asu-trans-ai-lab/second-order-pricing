"""Section 2.5, Table 1a: Steps 1 to 3 on Example 1 at the LP price mu = 2 and rho = rho* = 12.
Each path takes its best integer slack s >= 0; r = t + s - 14."""
PATHS = [("1-2-4-6", 3, 18), ("a = 1-2-5-6", 5, 15), ("c = 1-3-2-4-6", 13, 13), ("1-2-4-5-6", 14, 14), ("b = 1-3-2-5-6", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
MU, T, RHO, Z, V = 2, 14, 12, 7, 13
for name, c, t in PATHS:
    best = min(((c + MU * (t + s - T) + RHO / 2 * (t + s - T) ** 2, (t + s - T) ** 2, t + s - T) for s in range(30)))
    worth, rr, r = best; pc = c + MU * r
    print(f"{name:16s} late {t - T:+d}  r={r}  |r|^2={rr}  pc={pc}  worth={worth:g}  step2 pc>=z:{pc >= Z}  step3 (r!=0 -> worth>=v):{r == 0 or worth >= V}")
xa, xb = 0.8, 0.2
print("LP mix 0.8a+0.2b: avg time", xa * 15 + xb * 10, " avg r", xa * 1 + xb * (-4), " cost", xa * 5 + xb * 15)
