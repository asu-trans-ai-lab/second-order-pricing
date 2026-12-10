"""A teaching instance in the format of Boland, Hewitt, Marshall and Savelsbergh (2017), model (1)-(4):
shipments of size q (trailer loads), available and due times; timed arcs with travel time and a fixed cost per trailer;
y = trailers per timed arc (integer), capacity 1 per trailer.  V(S) = least cost to serve the set S of shipments.
Exhaustive: each shipment picks a route and departure times on integer minutes 0..T."""
import itertools, math
T = 12
ARCS = {("A","H"):(2,100), ("B","H"):(2,100), ("H","D"):(3,300), ("A","D"):(4,380), ("B","D"):(4,380)}
SHIP = {"k1":("A","D",0.4,0,10), "k2":("B","D",0.4,0,10), "k3":("B","D",0.5,4,8)}
def routes(o, d):
    yield [(o, d)]
    if (o, "H") in ARCS and ("H", d) in ARCS: yield [(o, "H"), ("H", d)]
def schedules(s):
    o, d, q, a, due = SHIP[s]
    for r in routes(o, d):
        def rec(i, t, acc):
            if i == len(r):
                if t <= due: yield list(acc)
                return
            tt, _ = ARCS[r[i]]
            for dep in range(t, T + 1):
                yield from rec(i + 1, dep + tt, acc + [(r[i], dep)])
        yield from rec(0, a, [])
def V(S):
    S = list(S)
    if not S: return 0
    best = math.inf
    for combo in itertools.product(*[list(schedules(s)) for s in S]):
        load = {}
        for s, sch in zip(S, combo):
            for arc_dep in sch: load[arc_dep] = load.get(arc_dep, 0) + SHIP[s][2]
        cost = sum(ARCS[a][1] * math.ceil(l - 1e-9) for (a, _), l in load.items())
        best = min(best, cost)
    return best
if __name__ == "__main__":
    ks = list(SHIP)
    val = {S: V(S) for r in range(4) for S in itertools.combinations(ks, r)}
    for S, x in val.items(): print(S, x)
    def d2(i, j, ctx=()):
        g = lambda *a: val[tuple(sorted(set(a) | set(ctx), key=ks.index))]
        return g(i, j) - g(i) - g(j) + g()
    for i, j in itertools.combinations(ks, 2):
        rest = [k for k in ks if k not in (i, j)]
        print(f"D2({i},{j}) = {d2(i, j)};  with {rest[0]} also served: {d2(i, j, (rest[0],))}")
