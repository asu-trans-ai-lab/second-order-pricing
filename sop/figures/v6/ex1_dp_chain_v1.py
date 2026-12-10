"""Example 1, one chain (9 Dec 2026): threshold, exact cumulative-time DP, merged cells, certificate.
Starting form: choose one path p from 1 to 6, minimize c_p subject to t_p <= 14.
With an integer slack s >= 0, r = t_p + s - 14; penalty rho r^2 (no 1/2); price mu = 2 (the LP price).
State of the DP: cumulative time n at node 6. Terminal charge omega(n) = min_{s >= 0} [mu r + rho r^2], r = n + s - 14.
Merged cells at node 6: a cell [l, u] keeps its cheapest path and is charged min_{n in [l, u]} omega(n).
Usage: python3 ex1_dp_chain_v1.py"""
PATHS = [("1-2-4-6", 3, 18), ("a", 5, 15), ("c", 13, 13), ("1-2-4-5-6", 14, 14), ("b", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
T, MU = 14, 2


def omega(n, rho, mu=MU):
    """Terminal charge at cumulative time n, with the best integer slack; returns (charge, residual)."""
    return min((mu * r + rho * r * r, r) for r in range(n - T, n - T + 30))


z_ip = min(c for _, c, t in PATHS if t <= T)
z_lp = min(c + MU * (t - T) for _, c, t in PATHS)          # L(2), the LP bound
assert (z_ip, z_lp) == (13, 7)
rho_star = (z_ip - z_lp) / 1 ** 2                           # Feizollahi, Ahmed and Sun (2017), Thm 3, delta = 1
assert rho_star == 6

RHO = 7                                                     # just above rho*, so the minimizer is unique
om = {n: omega(n, RHO)[0] for n in range(8, 19)}
assert [om[n] for n in range(8, 15)] == [0] * 7 and [om[n] for n in (15, 16, 17, 18)] == [9, 32, 69, 120]
# exact DP = each path with its terminal charge
exact = sorted((c + om[t], n, t) for n, c, t in PATHS)
assert exact[0] == (13, "c", 13) and exact[1] == (14, "1-2-4-5-6", 14) or exact[1][0] == 14
print("rho* =", rho_star, "| rho =", RHO, "| omega(n), n = 15..18:", [om[n] for n in (15, 16, 17, 18)])
print("exact DP at rho = 7:", exact[:3], "-> z_AU = 13, minimizer c, r = 0")


def merged(cells):
    """Each cell keeps its cheapest path; charged the least omega in the cell. Returns bound, plan, U, Delta."""
    vals = []
    for lo, hi in cells:
        inside = [(c, n, t) for n, c, t in PATHS if lo <= t <= hi]
        if not inside: continue
        c, n, t = min(inside)
        vals.append((c + min(om[k] for k in range(lo, hi + 1)), n, t, c + om[t]))
    b, n, t, U = min(vals)
    return b, n, t, U, U - b


coarse = merged([(8, 14), (15, 18)])
fine = merged([(8, 14), (15, 15), (16, 18)])
assert coarse == (12, "1-2-4-6", 18, 123, 111)
assert fine == (13, "c", 13, 13, 0)
print("coarse cells {<=14}, [15,18]: bound 12, plan 1-2-4-6 (n = 18), U = 123, Delta = 111")
print("split [15,18] -> {15}, [16,18]: bound 13, plan c (n = 13, r = 0), U = 13, Delta = 0: certificate")
