"""Reference engine: every path of the (small) network is listed once, and a pricing call scans the paths that the
node allows. This is exact and only for small cases; it is the yardstick a labeling engine must reproduce later.

A node of the tree restricts the pricing domain D by arc sets:
  must  : the path uses at least one arc of the set   (x_S >= 1 in D; for one arc, "x_a = 1")
  never : the path uses no arc of the set              (x_S = 0 in D)
and may add rows to the master A:  sum over arcs of S of x >= r  (the book's way for x13 + x32 >= 1).
One pricing call = one scan; self.calls counts them."""
import math


def path_name(p):
    return "-".join(str(a[0]) for a in p["arcs"]) + "-" + str(p["arcs"][-1][1])


class Engine:
    def __init__(self, inst):
        self.inst, self.T = inst, inst.T
        out = {}
        for (i, j) in inst.arcs:
            out.setdefault(i, []).append(j)
        self.paths = []

        def dfs(u, pa, seen):
            if u == inst.d:
                p = dict(arcs=tuple(pa)); p["name"] = path_name(p); p["set"] = frozenset(pa)
                p["c"] = sum(inst.arcs[a][0] for a in pa); p["t"] = sum(inst.arcs[a][1] for a in pa)
                self.paths.append(p); return
            for v in sorted(out.get(u, [])):
                if v not in seen:
                    pa.append((u, v)); dfs(v, pa, seen | {v}); pa.pop()
        dfs(inst.o, [], {inst.o})
        self.calls = 0

    @staticmethod
    def allowed(p, dom):
        for kind, S in dom:
            hit = len(p["set"] & S) > 0
            if (kind == "must" and not hit) or (kind == "never" and hit):
                return False
        return True

    def domain(self, dom):
        return [p for p in self.paths if self.allowed(p, dom)]

    @staticmethod
    def row_coef(p, S):
        return len(p["set"] & S)

    def price(self, dom, mu, pi0=0.0, rows=(), nus=()):
        """One pricing call: least reduced cost c_p + mu t_p - pi0 - sum nu_k a_k(p) over the allowed paths."""
        self.calls += 1
        best, arg = math.inf, None
        for p in self.domain(dom):
            v = p["c"] + mu * p["t"] - pi0 - sum(nu * self.row_coef(p, S) for (S, r), nu in zip(rows, nus))
            if v < best - 1e-12:
                best, arg = v, p
        return best, arg

    def lagrangian(self, dom, mu, rows=(), nus=()):
        """L(mu, nu) = min_p c_p + mu (t_p - T) + sum nu_k (r_k - a_k(p)): a valid lower bound of the node for mu, nu >= 0."""
        v, p = self.price(dom, mu, 0.0, rows, nus)
        if p is None:
            return math.inf, None
        return v - mu * self.T + sum(nu * r for (S, r), nu in zip(rows, nus)), p

    def sink_report(self, dom):
        """What one labeling pass leaves at the sink when all non-dominated (time, cost) labels are kept:
        the breakpoints of Q(beta) = least cost with time <= beta. Its lower convex envelope at T is the LP bound
        (one resource), its slope there is the multiplier. One pricing call."""
        self.calls += 1
        pts = sorted({(p["t"], p["c"]) for p in self.domain(dom)})
        front, best = [], math.inf
        for t, c in pts:
            if c < best - 1e-12:
                front.append((t, c)); best = c
        hull = []
        for q in front:
            while len(hull) >= 2 and (hull[-1][0] - hull[-2][0]) * (q[1] - hull[-2][1]) - (hull[-1][1] - hull[-2][1]) * (q[0] - hull[-2][0]) <= 0:
                hull.pop()
            hull.append(q)
        T = self.T
        if not front or front[0][0] > T:
            return dict(front=front, hull=hull, bound=math.inf, mu=None)
        for a, b in zip(hull, hull[1:]):
            if a[0] <= T <= b[0]:
                s = (b[1] - a[1]) / (b[0] - a[0])
                return dict(front=front, hull=hull, bound=a[1] + s * (T - a[0]), mu=-s)
        return dict(front=front, hull=hull, bound=hull[-1][1], mu=0.0)
