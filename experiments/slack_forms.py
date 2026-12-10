"""Three charges on the time row of Example 1 (AMO Chapter 16), at a fixed price mu and penalty rho.
u = t_p - 14, the minutes a path is late (u < 0: early, room).
  positive part (Wang et al. 2024, eq. 3):  g_pos(u) = mu u + (rho/2) max(u, 0)^2
  continuous slack (classical, their eq. 6): g_cont(u) = min over real s >= 0 of mu (u+s) + (rho/2)(u+s)^2
  integer slack (this paper, eq. 2.4):       g_int(u) = min over integer s >= 0 of mu (u+s) + (rho/2)(u+s)^2
The bound at (mu, rho) is the least c_p + g(u_p) over the nine paths. Usage: python3 experiments/slack_forms.py"""
ARCS = {(1, 2): (1, 10), (1, 3): (10, 3), (3, 2): (1, 2), (2, 4): (1, 1), (2, 5): (2, 3), (3, 4): (5, 7),
        (3, 5): (12, 3), (4, 5): (10, 1), (4, 6): (1, 7), (5, 6): (2, 2)}
T = 14

def paths():
    out = []
    def walk(p, c, t):
        if p[-1] == 6:
            out.append(("-".join(map(str, p)), c, t)); return
        for (a, b), (dc, dt) in ARCS.items():
            if a == p[-1]: walk(p + [b], c + dc, t + dt)
    walk([1], 0, 0)
    return sorted(out, key=lambda x: (x[1], x[2]))

def g_pos(u, mu, rho): return mu * u + rho / 2 * max(u, 0) ** 2
def g_cont(u, mu, rho):
    if rho == 0: return mu * u                              # s = 0 is best at rho = 0 when mu >= 0
    r = max(u, -mu / rho)                                   # best real residual u + s >= u
    return mu * r + rho / 2 * r * r
def g_int(u, mu, rho): return min(mu * r + rho / 2 * r * r for r in range(min(u, 0), max(u, 0) + 1) if r >= u)

FORMS = {"positive part": g_pos, "continuous slack": g_cont, "integer slack": g_int}
P = paths()
def bound(form, mu, rho): return min(c + FORMS[form](t - T, mu, rho) for _, c, t in P)

assert len(P) == 9
v = min(c for _, c, t in P if t <= T); assert v == 13
for k in range(0, 161):
    rho = k / 4
    assert abs(bound("integer slack", 2, rho) - min(7 + rho / 2, 13)) < 1e-12
    assert abs(bound("positive part", 2, rho) - 7) < 1e-12
    assert bound("continuous slack", 2, rho) < 13 - 1e-12 if rho > 0 else True

if __name__ == "__main__":
    print("path, cost, time, minutes late u")
    for name, c, t in P: print(name, c, t, t - T)
    print("\nworth at mu = 2, rho = 12: positive part, continuous slack, integer slack")
    for name, c, t in P:
        print(name, *[round(c + FORMS[f](t - T, 2, 12), 3) for f in FORMS])
    print("\nbound at mu = 2 against rho")
    for rho in (0, 2, 4, 8, 12, 16, 24, 48, 100):
        print(rho, *[round(bound(f, 2, rho), 4) for f in FORMS])
    # Wang et al. close the gap by maximizing over the price: d(lambda, rho) with the positive-part charge
    print("\npositive part: best price lambda >= 0 and its bound, against rho")
    grid = [k / 100 for k in range(0, 601)]
    for rho in (0, 4, 8, 12, 16, 24):
        vals = [(bound("positive part", lam, rho), lam) for lam in grid]
        best = max(x[0] for x in vals); lams = [lam for b, lam in vals if b > best - 1e-9]
        print(rho, round(best, 4), "at lambda in [%g, %g]" % (min(lams), max(lams)))
    print("\npositive part at rho = 16 against lambda")
    for lam in (0, 0.25, 0.5, 1, 1.5, 2):
        print(lam, round(bound("positive part", lam, 16), 4))
