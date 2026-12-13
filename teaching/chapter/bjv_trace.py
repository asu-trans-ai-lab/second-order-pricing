"""Every number of Chapter 3's running example: three yards and nine paths (Barnhart, Jin and Vance 2000, Appendix B).

Standard library only, exact fractions.  Run:  python3 -I teaching/chapter/bjv_trace.py
Writes bjv_numbers.json beside this file.

Network: yard O sends four car flows, to A (2 cars), B (1), C (3) and D (4).  Seven candidate blocks:
OA, OB, OC, OD, AB, BC, BD.  Yard O can build 2 blocks, A 1, B 1.  A path costs its cars times its number of
blocks (each block is one handling of each car).  No minimum volume, no capacity on reclassification.

Two ways to write the forcing rows "a flow uses a block only if its yard builds it":
  per flow : use_k(a) - built(a) <= 0              one row per flow and block   (14 rows)
  summed   : sum_k use_k(a) - 4 built(a) <= 0      one row per block            (7 rows)
"""
import itertools
import json
import os
from fractions import Fraction as Fr

CARS = {1: 2, 2: 1, 3: 3, 4: 4}
DEST = {1: "A", 2: "B", 3: "C", 4: "D"}
BLOCKS = ["OA", "OB", "OC", "OD", "AB", "BC", "BD"]
CAP = {"O": 2, "A": 1, "B": 1}
OUT = {}


def paths(dest, node="O", seen="O"):
    if node == dest:
        return [seen]
    return [p for b in BLOCKS if b[0] == node and b[1] not in seen for p in paths(dest, b[1], seen + b[1])]


def blocks_of(p):
    return [p[i:i + 2] for i in range(len(p) - 1)]


PATHS = {k: paths(d) for k, d in DEST.items()}
COST = {(k, p): CARS[k] * len(blocks_of(p)) for k in PATHS for p in PATHS[k]}


def yard_sets(cap):
    out = {}
    for y, b in cap.items():
        own = [a for a in BLOCKS if a[0] == y]
        out[y] = [frozenset(S) for r in range(min(b, len(own)) + 1) for S in itertools.combinations(own, r)]
    return out


YARDS = yard_sets(CAP)


def section(t):
    print("\n" + "=" * 8, t)


# ---------------------------------------------------------------- 1. the nine paths and the sixteen yard columns
section("1. Nine paths, sixteen yard columns")
rows = []
for k in PATHS:
    for p in PATHS[k]:
        rows.append(dict(flow=k, cars=CARS[k], path="-".join(p), blocks=" ".join(blocks_of(p)), cost=COST[(k, p)]))
        print(f"flow {k} ({CARS[k]} cars) {'-'.join(p):9s} blocks {' '.join(blocks_of(p)):9s} cost {COST[(k, p)]}")
print("paths:", len(rows), " yard columns:", {y: len(v) for y, v in YARDS.items()}, "=", sum(len(v) for v in YARDS.values()))
OUT["paths"] = rows
OUT["yard_columns"] = {y: ["+".join(sorted(S)) or "none" for S in v] for y, v in YARDS.items()}


# ---------------------------------------------------------------- 2. the best plan, by hand and by enumeration
def plans(cap=CAP):
    Y = yard_sets(cap)
    for ys in itertools.product(*[Y[y] for y in cap]):
        built = frozenset().union(*ys)
        for ps in itertools.product(*[PATHS[k] for k in PATHS]):
            yield dict(zip(cap, ys)), built, dict(zip(PATHS, ps))


def cost(ps):
    return sum(COST[(k, p)] for k, p in ps.items())


def use(ps):
    u = {a: 0 for a in BLOCKS}
    for k, p in ps.items():
        for a in blocks_of(p):
            u[a] += 1
    return u


def feasible(built, ps):
    return all(a in built for p in ps.values() for a in blocks_of(p))


section("2. The best plan")
best = {}
for ys, built, ps in plans():
    if feasible(built, ps):
        second = "+".join(sorted(ys["O"] - {"OA"})) or "none"
        c = cost(ps)
        if "OA" in ys["O"] and (second not in best or c < best[second][0]):
            best[second] = (c, ps, ys)
z_ip = min(v[0] for v in best.values())
for s, (c, ps, ys) in sorted(best.items(), key=lambda t: t[1][0]):
    print(f"O builds OA+{s}: best {c}  paths {', '.join(f'{k}:{p}' for k, p in ps.items())}  A {sorted(ys['A'])} B {sorted(ys['B'])}")
for s in ("OB", "OC", "OD"):
    if s not in best:
        print(f"O builds OA+{s}: no plan; flows 3 and 4 both need a block out of B, which builds one")
print("O without OA: flow 1 has no path; z_IP =", z_ip)
OUT["best_by_second_block"] = {s: v[0] for s, v in best.items()}
OUT["z_ip"] = z_ip
c17, ps17, ys17 = min(best.values(), key=lambda v: v[0])
OUT["plan17"] = {"paths": {str(k): p for k, p in ps17.items()}, "yards": {y: sorted(S) for y, S in ys17.items()}}

# ---------------------------------------------------------------- 3. prices alone, rows summed: z_LP = 10
section("3. Rows summed: the LP plan and its bound")
# the LP plan HiGHS returns: every flow on its direct block; yard O builds OC with weight 1/2, OA+OD 1/4, OB+OD 1/4;
# A builds AB, B builds BD.
lp_yard_O = {frozenset({"OC"}): Fr(1, 2), frozenset({"OA", "OD"}): Fr(1, 4), frozenset({"OB", "OD"}): Fr(1, 4)}
built_frac = {a: sum(w for S, w in lp_yard_O.items() if a in S) for a in ["OA", "OB", "OC", "OD"]}
direct = {k: "O" + DEST[k] for k in PATHS}
u = use(direct)
for a in ["OA", "OB", "OC", "OD"]:
    print(f"block {a}: built {built_frac[a]}, flows using it {u[a]}, row: {u[a]} - 4*{built_frac[a]} = {u[a] - 4 * built_frac[a]}")
assert sum(lp_yard_O.values()) == 1 and all(len(S) <= 2 for S in lp_yard_O) and all(u[a] - 4 * built_frac[a] <= 0 for a in built_frac)
print("blocks built at O:", sum(built_frac.values()), "of the 2 allowed")
z_lp_sum = cost(direct)
print("cost of the LP plan:", z_lp_sum, "(every flow on its direct block; yards cost nothing)")
# the bound side: at mu = 0 the Lagrangian takes each subunit's least cost: 2 + 1 + 3 + 4 = 10
L0 = sum(min(COST[(k, p)] for p in PATHS[k]) for k in PATHS)
print("Lagrangian at mu = 0:", L0, " so z_LP = 10 exactly (a plan of 10 and a bound of 10)")
assert L0 == z_lp_sum == 10
OUT["z_lp_summed"] = 10
OUT["lp_yard_O"] = {"+".join(sorted(S)): str(w) for S, w in lp_yard_O.items()}
OUT["built_frac"] = {a: str(v) for a, v in built_frac.items()}

# a price on a summed row cannot help: mu on block a charges each flow mu but credits the yard 4 mu
section("3b. A price on the summed rows")
for m in (Fr(1, 2), 1, 2):
    tot = 0
    for k in PATHS:
        tot += min(COST[(k, p)] + m * len(blocks_of(p)) for p in PATHS[k])
    for y in CAP:
        tot += min(-4 * m * len(S) for S in YARDS[y])
    print(f"mu = {m} on every summed row: L = {tot}")

# ---------------------------------------------------------------- 4. prices alone, rows per flow: z_LP = 17
section("4. Rows per flow: prices that make every path tie")
mu = {(1, "OA"): 6, (2, "OB"): 1, (3, "OB"): 3, (3, "OC"): 6, (4, "OB"): 2, (4, "OD"): 6}   # the LP duals (HiGHS)
priced = {}
for k in PATHS:
    for p in PATHS[k]:
        pc = COST[(k, p)] + sum(mu.get((k, a), 0) for a in blocks_of(p))
        priced[(k, p)] = pc
        print(f"flow {k} {'-'.join(p):9s} cost {COST[(k, p)]:2d} + price {pc - COST[(k, p)]} = {pc}")
credit = {a: sum(v for (k, b), v in mu.items() if b == a) for a in BLOCKS}
print("credit to the yard per block built:", {a: v for a, v in credit.items() if v})
yard_best = {y: min(-sum(credit[a] for a in S) for S in YARDS[y]) for y in CAP}
L = sum(min(priced[(k, p)] for p in PATHS[k]) for k in PATHS) + sum(yard_best.values())
print("flows:", [min(priced[(k, p)] for p in PATHS[k]) for k in PATHS], "yards:", yard_best, " L(mu) =", L)
assert L == 17
OUT["mu_per_flow"] = {f"{k}:{a}": v for (k, a), v in mu.items()}
OUT["priced_paths"] = {f"{k}:{p}": v for (k, p), v in priced.items()}
OUT["credit"] = {a: v for a, v in credit.items() if v}
OUT["z_lp_per_flow"] = 17
# why the summed LP escapes: OD built 1/2 covers flow 4 whole in the summed row (1 <= 4 * 1/2), but only half of it
# in the per-flow row (1 <= 1/2 fails)
print("summed row OD: 1 - 4*(1/2) =", 1 - 4 * Fr(1, 2), "  per-flow row (4, OD): 1 - 1/2 =", 1 - Fr(1, 2))


# ---------------------------------------------------------------- 5. the square on the summed rows
def residuals(built, ps):
    """the residual of each summed row, the integer slack taken where it helps: r = max(0, use - 4 built)."""
    u = use(ps)
    return {a: max(0, u[a] - 4 * (a in built)) for a in BLOCKS}


section("5. The square on the summed rows, at mu = 0")
envelope = {}      # sum of squared residuals -> least cost of a plan with that sum
example = {}
for ys, built, ps in plans():
    r = residuals(built, ps)
    s2 = sum(v * v for v in r.values())
    c = cost(ps)
    if s2 not in envelope or c < envelope[s2]:
        envelope[s2] = c
        example[s2] = (ys, ps, r)
for s2 in sorted(envelope):
    ys, ps, r = example[s2]
    print(f"sum r^2 = {s2}: least cost {envelope[s2]}  e.g. O {sorted(ys['O'])} A {sorted(ys['A'])} B {sorted(ys['B'])}"
          f" paths {[p for p in ps.values()]} residuals { {a: v for a, v in r.items() if v} }")
OUT["envelope"] = {str(k): v for k, v in sorted(envelope.items())}

zau = {}
for rho in range(0, 9):
    val = min(c + rho * s2 for s2, c in envelope.items())
    arg = min((s2 for s2, c in envelope.items() if c + rho * s2 == val))
    zau[rho] = (val, arg)
    print(f"rho = {rho}: z_AU = {val}  minimizer has sum r^2 = {arg}")
OUT["z_au"] = {str(k): v[0] for k, v in zau.items()}
OUT["z_au_argmin_s2"] = {str(k): v[1] for k, v in zau.items()}
rho_star = (z_ip - 10) // 1
rho_min = min(r for r in range(0, 20) if all(c + r * s2 >= z_ip for s2, c in envelope.items() if s2 > 0))
print("threshold rho* = (17 - 10)/1^2 =", rho_star, "  least rho with a certificate:", rho_min)
OUT["rho_star"] = rho_star
OUT["rho_min"] = rho_min

# the cheapest plan with one unit of residual: what it is and why it costs 11
ys, ps, r = example[1]
OUT["one_step"] = {"yards": {y: sorted(S) for y, S in ys.items()}, "paths": {str(k): p for k, p in ps.items()},
                   "residual": {a: v for a, v in r.items() if v}, "cost": envelope[1]}

# ---------------------------------------------------------------- 6. one subunit at a time: the dynamic program
section("6. The dynamic program, subunit by subunit (rho = 7, rows summed)")
RHO = 7
order = ["O", "A", "B", 1, 2, 3, 4]
states = {(): 0}          # state: (built blocks, uses per block) -> least cost so far


def key(built, u):
    return (tuple(sorted(built)), tuple(u[a] for a in BLOCKS))


states = {key(frozenset(), {a: 0 for a in BLOCKS}): 0}
trace = []
for s in order:
    new = {}
    for (b, uu), v in states.items():
        built = frozenset(b)
        u = dict(zip(BLOCKS, uu))
        cols = YARDS[s] if isinstance(s, str) else PATHS[s]
        for c in cols:
            if isinstance(s, str):
                nb, nu, nv = built | c, u, v
            else:
                nb, nu, nv = built, dict(u), v + COST[(s, c)]
                for a in blocks_of(c):
                    nu[a] += 1
            kk = key(nb, nu)
            if kk not in new or nv < new[kk]:
                new[kk] = nv
    states = new
    trace.append(dict(subunit=str(s), columns=len(YARDS[s]) if isinstance(s, str) else len(PATHS[s]), states=len(states)))
    print(f"after {str(s):2s} ({trace[-1]['columns']} columns): {len(states)} states")
final = {}
for (b, uu), v in states.items():
    u = dict(zip(BLOCKS, uu))
    s2 = sum(max(0, u[a] - 4 * (a in b)) ** 2 for a in BLOCKS)
    final[(b, uu)] = v + RHO * s2
best_state = min(final, key=final.get)
print("least value:", final[best_state], " residual-free:",
      all(max(0, dict(zip(BLOCKS, best_state[1]))[a] - 4 * (a in best_state[0])) == 0 for a in BLOCKS))
assert final[best_state] == 17
OUT["dp_trace"] = trace
OUT["dp_rho"] = RHO

# merging the uses: a summed row only asks whether use exceeds 4 * built; with four flows and one block at most
# 4 flows can use it, so only "unbuilt and used u times" matters.  Keep (built, uses on unbuilt blocks).
section("6b. The same program, states merged to what the square can see")
states = {((), ()): 0}
trace_m = []
for s in order:
    new = {}
    for (b, extra), v in states.items():
        built = frozenset(b)
        ex = dict(extra)
        cols = YARDS[s] if isinstance(s, str) else PATHS[s]
        for c in cols:
            if isinstance(s, str):
                nb, nex, nv = built | c, ex, v
            else:
                nb, nex, nv = built, dict(ex), v + COST[(s, c)]
                for a in blocks_of(c):
                    if a not in nb:
                        nex[a] = nex.get(a, 0) + 1
            kk = (tuple(sorted(nb)), tuple(sorted(nex.items())))
            if kk not in new or nv < new[kk]:
                new[kk] = nv
    states = new
    trace_m.append(dict(subunit=str(s), states=len(states)))
    print(f"after {str(s):2s}: {len(states)} states")
OUT["dp_trace_merged"] = trace_m

# ---------------------------------------------------------------- 7. change one condition: yard O builds 3 blocks
section("7. Change one condition: yard O builds three blocks")
cap3 = dict(CAP, O=3)
best3 = min(cost(ps) for ys, built, ps in plans(cap3) if feasible(built, ps))
print("z_IP with three blocks at O:", best3, " z_LP (rows summed) stays 10, rho* =", best3 - 10)
OUT["z_ip_cap3"] = best3
cap1 = dict(CAP, O=1)
f1 = [cost(ps) for ys, built, ps in plans(cap1) if feasible(built, ps)]
print("with one block at O:", min(f1) if f1 else "no feasible plan")
OUT["z_ip_cap1"] = min(f1) if f1 else None

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bjv_numbers.json"), "w") as f:
    json.dump(OUT, f, indent=1)
print("\nwrote bjv_numbers.json")
