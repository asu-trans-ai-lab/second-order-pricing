"""Ways to raise the root bound of example 1 without branching, from the primer (Desrosiers and Lubbecke 2005, sections 2.3
and 3.3) and the book's chapter 4, next to GLB-A. Every bound here is a valid lower bound of the integer optimum.

  fixing     reduced-cost fixing of arcs: an arc whose reduced cost exceeds UB - LB cannot be in a better solution.
             Two reduced costs: (a) arc reduced cost from node potentials sigma (the primer's Table 1.3);
             (b) path reduced cost through the arc, forward label + arc + backward label (Irnich et al. 2010), never smaller.
  cuts       rows added to the master on arc sums (the primer's section 3.3), solved to LP optimality over all paths.
  in_D       the time limit moved into the pricing domain (only paths with time <= T are columns): the book's Table 4.6, D9."""
import math

from scipy.optimize import linprog


def path_reduced_costs(eng, mu):
    """delta_a = F(i) + c_a + mu t_a + B(j) - F(dest): least extra Lagrangian cost of a path forced through arc a."""
    best = min(p["c"] + mu * p["t"] for p in eng.paths)
    out = {}
    for a in eng.inst.arcs:
        through = [p["c"] + mu * p["t"] for p in eng.paths if a in p["set"]]
        out[a] = (min(through) - best) if through else math.inf
    return out


def potential_reduced_costs(eng, mu, sigma):
    """arc reduced cost c_a + mu t_a - sigma_i + sigma_j with given node potentials (the primer's Table 1.3)."""
    return {(i, j): c + mu * t - sigma[i] + sigma[j] for (i, j), (c, t) in eng.inst.arcs.items()}


def lp_with_rows(eng, rows, paths=None):
    """min sum c lam  s.t. sum t lam <= T, sum lam = 1, sum_p a_S(p) lam <= r for each (S, r); over the given paths."""
    P = paths if paths is not None else eng.paths
    c = [p["c"] for p in P]
    Aub = [[p["t"] for p in P]] + [[float(len(p["set"] & S)) for p in P] for S, r in rows]
    bub = [eng.T] + [float(r) for S, r in rows]
    res = linprog(c, A_ub=Aub, b_ub=bub, A_eq=[[1.0] * len(P)], b_eq=[1.0], bounds=[(0, None)] * len(P), method="highs")
    if res.status != 0:
        return math.inf, None
    return res.fun, -res.ineqlin.marginals[0]


def lp_with_cuts_in_D(eng, cuts):
    """The primer's section 3.3: each cut sum_{a in S} x_a <= r is imposed in the pricing domain, so a path that breaks it
    is no longer a column. Returns (LP bound, mu, the paths each cut removes)."""
    P = [p for p in eng.paths if all(len(p["set"] & S) <= r for S, r in cuts)]
    removed = [[p["name"] for p in eng.paths if len(p["set"] & S) > r] for S, r in cuts]
    v, mu = lp_with_rows(eng, [], P)
    return v, mu, removed


def time_in_pricing(eng):
    feas = [p for p in eng.paths if p["t"] <= eng.T]
    return min(p["c"] for p in feas)
