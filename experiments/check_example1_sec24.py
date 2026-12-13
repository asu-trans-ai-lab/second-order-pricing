"""Section 2.4 of the paper (V7.9 draft, 9 Dec 2026): the joint minimum and merged states on Example 1.
Computed with the old convention (rho/2) r^2 at rho = 14; the V7.9 paper writes rho r^2, so the same numbers are
quoted at rho = 7 (above rho* = 6). mu = 2 (the LP price).
One stage (the traveler); state n = travel time; final arc g(n) = min_s mu (n+s-14) + (rho/2)(n+s-14)^2.
Merged states as in Section 3.3 / Lemma 2: price on the column, cbar_p = c_p + mu t_p; a cell is charged
min over its range of omega(n) = g(n) - mu (n - 14); the bound is min [cbar + min omega] - 14 mu.
Also prints the alternative split (cells keep the least c_p and are charged the least g), for the derivation doc.
Run: python experiments/check_example1_sec24.py"""
PATHS = [("1-2-4-6", 3, 18), ("a", 5, 15), ("c", 13, 13), ("1-2-4-5-6", 14, 14), ("b", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
T, MU, RHO = 14, 2, 14


def g(n):
    return min(MU * r + RHO / 2 * r * r for r in range(n - T, n - T + 30))


def omega(n):
    return g(n) - MU * (n - T)


assert [g(n) for n in range(8, 15)] == [0] * 7 and [g(n) for n in (15, 16, 17, 18)] == [9, 32, 69, 120]
menu = {}
for name, c, t in PATHS:                       # the stage's menu: time -> least cost (the time-space network)
    menu[t] = min(menu.get(t, (1e9, "")), (c, name))
z_au, n_best = min((menu[n][0] + g(n), n) for n in menu)
assert (z_au, menu[n_best][1]) == (13, "c")
assert menu[15][0] + g(15) == 14                # path a
print("g(n), n = 15..18:", [g(n) for n in (15, 16, 17, 18)], "| exact: z_AU = 13 at c (n = 13, r = 0); a gives 14")

# Lemma 2 split, one cell for all times
cbar = {name: c + MU * t for name, c, t in PATHS}
best = min(cbar.values())
assert best == 35 and {k for k, v in cbar.items() if v == 35} == {"a", "b"}
lo, hi = min(t for *_, t in PATHS), max(t for *_, t in PATHS)
z_hat = best + min(omega(n) for n in range(lo, hi + 1)) - T * MU
assert z_hat == 7                                # = L(mu) = z_LP
assert omega(10) == 8 and 35 + omega(10) - T * MU == 15     # back-track b: U = 15, Delta = 8
assert omega(15) == 7 and 35 + omega(15) - T * MU == 14     # back-track a: U = 14, Delta = 7
print("one cell (Lemma 2 split): z_hat = 7 = L; back-track b at n = 10: U = 15, Delta = 8 (a: U = 14, Delta = 7)")
print("time kept exact: z_AU = 13, c with r = 0: the certificate")


# the other split, for comparison: cells keep the least c_p and are charged the least g
def cells_g(cells):
    out = []
    for lo, hi in cells:
        inside = [(c, name, t) for name, c, t in PATHS if lo <= t <= hi]
        c, name, t = min(inside)
        out.append((c + min(g(n) for n in range(lo, hi + 1)), name, t, c + g(t)))
    return min(out)


for cells in ([(8, 18)], [(8, 14), (15, 18)], [(8, 14), (15, 15), (16, 18)]):
    v, name, t, U = cells_g(cells)
    print("g-split cells", cells, "-> bound", v, "plan", name, "U", U)
# and the Lemma 2 split on the same two cells
two = min(min(cbar[nm] for nm, c, t in PATHS if lo <= t <= hi) + min(omega(n) for n in range(lo, hi + 1)) - T * MU
          for lo, hi in [(8, 14), (15, 18)])
assert two == 7
print("Lemma 2 split, cells [8,14] and [15,18]: bound", two, "(the feasible cell returns b's price credit)")

# the paper's split needs the feasible side cut too
def lemma2(cells):
    return min(min(c + MU * t for _, c, t in PATHS if lo <= t <= hi) + min(omega(n) for n in range(lo, hi + 1)) - T * MU
               for lo, hi in cells if any(lo <= t <= hi for *_, t in PATHS))


for cells, want in (([(8, 18)], 7), ([(8, 14), (15, 18)], 7), ([(8, 14), (15, 15), (16, 18)], 7),
                    ([(8, 11), (12, 13), (14, 14), (15, 18)], 13)):
    assert lemma2(cells) == want
    print("Lemma 2 split", cells, "->", want)
