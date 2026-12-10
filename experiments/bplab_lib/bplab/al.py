"""Example 1 with the quadratic switched on: the augmented Lagrangian node bound (integer slack), next to the linear one.

Switches, each off by default so that the previous tier is reproduced exactly:
  rho = 0      the node bound is the Lagrangian bound = the LP bound (tier 0 / tier 1)
  rho > 0      the node bound is   max_mu  min_p  c_p + phi(t_p - T; mu, rho),
               phi(d) = mu d + rho/2 d^2 for d > 0 (late), and the least of mu w + rho/2 w^2 over integer slack w in [d, 0]
               for d <= 0 (on time). With the integer slack this is a valid lower bound of the integer optimum for every
               mu >= 0 and rho >= 0, and it can exceed the LP bound (VRPLab's finite-rho proposition: it equals the optimum
               from rho_bar on). It is the GLB-A switch of the doc for this one-row example.
Pricing for rho > 0 must see the path's total time (a labeling with time in the state); for rho = 0 a shortest path at mu
is enough. Both are counted: passes and labels."""
import math


def phi(d, mu, rho):
    if d > 0:
        return mu * d + 0.5 * rho * d * d
    if rho == 0:
        return mu * d
    return min(mu * w + 0.5 * rho * w * w for w in range(int(d), 1))


def node_bound(eng, dom, rho, mu_hi=60.0):
    """max over mu >= 0 of the (augmented) Lagrangian, by golden search on the concave function of mu; uses the sink's
    non-dominated (time, cost) points of the node, i.e. one labeling pass with time in the state."""
    pts = eng.sink_report(dom)["front"]
    if not pts:
        return math.inf, None, None
    T = eng.T
    f = lambda mu: min(c + phi(t - T, mu, rho) for t, c in pts)
    lo, hi = 0.0, mu_hi
    for _ in range(120):
        a, b = lo + (hi - lo) * 0.382, lo + (hi - lo) * 0.618
        if f(a) < f(b):
            lo = a
        else:
            hi = b
    mu = (lo + hi) / 2; v = max(f(0.0), f(mu))
    arg = min(pts, key=lambda q: (round(q[1] + phi(q[0] - T, mu, rho), 6), q[0] > T))   # among ties, on time first
    return v, mu, arg


def labels_per_pass(eng, with_time):
    """Labels a forward labeling creates: one per node without time in the state; with time, the non-dominated
    (time, cost) pairs kept at every node."""
    inst = eng.inst; order = sorted(inst.nodes)
    if not with_time:
        return len(order)
    lab = {inst.o: [(0.0, 0.0)]}; total = 1
    for v in order:
        if v == inst.o:
            continue
        cand = sorted({(t + inst.arcs[(u, v)][1], c + inst.arcs[(u, v)][0]) for u in order if (u, v) in inst.arcs for t, c in lab.get(u, [])})
        front, best = [], math.inf
        for t, c in cand:
            if c < best - 1e-12:
                front.append((t, c)); best = c
        lab[v] = front; total += len(front)
    return total


def solve_al(eng, rho, branch="x12_first"):
    """Best-first tree, branching in D on the first fractional arc of the node's minimizing mixture (x12 at the root, as the
    second-order rule chose); node bound = augmented Lagrangian at rho (rho = 0: the LP bound). Integer costs: prune at ceil."""
    T = eng.T; UB, nodes, passes, log = math.inf, 0, 0, []
    heap = [(-math.inf, 0, [], "root")]; cnt = 1; root_bound = None
    while heap:
        heap.sort(key=lambda h: (h[0], h[1])); key, _, dom, tag = heap.pop(0)
        if key > -math.inf and math.ceil(key - 1e-9) >= UB:
            continue
        nodes += 1; passes += 1
        v, mu, arg = node_bound(eng, dom, rho)
        if tag == "root":
            root_bound = v
        if v == math.inf:
            log.append((tag, "infeasible")); continue
        if arg is not None and arg[0] <= T:        # the minimizer of the bound is on time: a feasible solution (certificate
            UB = min(UB, arg[1])                   # when its cost equals the bound); no other search for solutions
        if math.ceil(v - 1e-9) >= UB:
            log.append((tag, "closed", round(v, 3), UB)); continue
        # branch: the LP mixture of the node (rho = 0 view) tells the fractional arcs; take the first in order
        from .master import column_generation, arc_flows
        r = column_generation(eng, dom, T, 1000.0, [])
        x = arc_flows(eng, r["lam"]); frac = sorted(a for a, w in x.items() if 1e-6 < w < 1 - 1e-6)
        if not frac:
            UB = min(UB, r["z"]); log.append((tag, "integer LP", round(v, 3))); continue
        a = frac[0]; log.append((tag, f"branch on x{a[0]}{a[1]}", round(v, 3)))
        heap.append((v, cnt, dom + [("never", frozenset([a]))], f"{tag}/x{a[0]}{a[1]}=0")); cnt += 1
        heap.append((v, cnt, dom + [("must", frozenset([a]))], f"{tag}/x{a[0]}{a[1]}=1")); cnt += 1
    return dict(rho=rho, nodes=nodes, passes=passes, UB=UB, root_bound=root_bound, log=log)
