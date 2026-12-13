"""Section 4: the seven ways to close the gap, run side by side on the six examples (Table 8 shows three of them; the full ablation is printed here).
Each example is taken in its column form (c, A, row bounds, variable bounds, integrality, D rows).
  1 better prices     the LP of the column form = the master LP z = the Lagrangian bound at the LP prices
  2 stronger form     Example 1: arc LP on the time-expanded network; Example 4: per-commodity forcing rows
  3 solver root cuts  HiGHS, presolve + root LP + root cuts, mip_max_nodes = 1
  4 Lagrangian decomposition (Guignard and Kim 1987): copy x, keep the D rows in one part and every other row, with
                      integrality, in the other; with the D part integral this is min c x over {D x = 1} and conv(X2),
                      computed by column generation over X2 (pricing = a MIP on X2)
  5 RLT level 1       Sherali and Adams (1990) level 1 on the column form: every row times every bound factor,
                      every pair of bound factors, products linearized
  6 branching         a plain LP-based branch-and-bound, best bound first, most fractional variable, no cuts: nodes
  7 augmented bound   at the LP prices and rho_v (gap_measures.py)
Prints the bound of each way and the gap to v after it, (v - B)/v, with the gap closed (B - z)/(v - z)."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys, heapq, itertools
import numpy as np, scipy.sparse as sp, highspy
sys.path.insert(0, _ROOT); sys.path.insert(0, _HERE); sys.path.insert(0, _HERE)
import root_solver_six as R
from sop import core
from sop.apps import amo, gap, bjv2000, blocking4
from sop.apps.root_cuts import problem_matrices
import transition as TV

def highs(c, A, lo, hi, lb, ub, integ=None, nodes=None):
    h = highspy.Highs(); h.setOptionValue("output_flag", False)
    A = sp.csc_matrix(A); n = len(c)
    lp = highspy.HighsLp(); lp.num_col_ = n; lp.num_row_ = A.shape[0]
    lp.col_cost_ = np.asarray(c, float); lp.col_lower_ = np.asarray(lb, float); lp.col_upper_ = np.asarray(ub, float)
    lp.row_lower_ = np.asarray(lo, float); lp.row_upper_ = np.asarray(hi, float)
    lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_ = A.indptr; lp.a_matrix_.index_ = A.indices; lp.a_matrix_.value_ = A.data
    if integ is not None:
        lp.integrality_ = [highspy.HighsVarType.kInteger if b else highspy.HighsVarType.kContinuous for b in integ]
        h.setOptionValue("mip_rel_gap", 1e-9)
        if nodes: h.setOptionValue("mip_max_nodes", nodes)
    h.passModel(lp); h.run()
    st = h.getModelStatus()
    if st != highspy.HighsModelStatus.kOptimal and integ is None: return None, None, None
    sol = h.getSolution(); info = h.getInfo()
    if integ is None: return info.objective_function_value, np.array(sol.col_value), np.array(sol.row_dual)
    return info.objective_function_value, np.array(sol.col_value), info.mip_dual_bound

# ---------------------------------------------------------------- the six examples in column form
def core_form(P):
    c, A, lo, hi = problem_matrices(P); k = len(P.k_index()); m = A.shape[0]
    n = len(c); return dict(c=np.array(c, float), A=sp.csr_matrix(A), lo=lo, hi=hi, lb=np.zeros(n), ub=np.ones(n),
                            integ=[True] * n, D=list(range(m - k, m)))
def captured(fn, D, ubfix=None):
    box = {}
    def grab(c, A, lo, hi, lb, ub, integ, nodes=1):
        box.update(c=np.array(c, float), A=sp.csr_matrix(A), lo=np.array(lo, float), hi=np.array(hi, float),
                   lb=np.array(lb, float), ub=np.array(ub, float), integ=list(integ)); return 0, 0, 0
    R.solve = grab; fn(); box["D"] = D
    if ubfix: box["ub"] = np.where(np.isinf(box["ub"]), ubfix, box["ub"])   # f <= W: valid, f = W max(0, h - 1) <= W
    return box
EX = [("1", core_form(amo.build())), ("2", captured(R.example2, [0, 1], ubfix=TV.W)), ("3", core_form(gap.build())),
      ("4", core_form(bjv2000.build(forcing="aggregate"))), ("5, normal demand", core_form(blocking4.build(1.0))),
      ("5, double demand", core_form(blocking4.build(2.0))), ("6", captured(R.example6, [0, 1, 2]))]

# ---------------------------------------------------------------- 4: Lagrangian decomposition
def lagr_decomp(F, xstar):
    A = F["A"].tocsr(); m = A.shape[0]; D = F["D"]; other = [i for i in range(m) if i not in D]
    A2 = A[other]; lo2, hi2 = F["lo"][other], F["hi"][other]; AD = A[D].toarray()
    cols = [xstar.copy()]
    for it in range(500):
        Y = np.array(cols).T                                    # n x J
        cost = F["c"] @ Y
        Aeq = np.vstack([AD @ Y, np.ones(Y.shape[1])])
        val, lam, dual = highs(cost, sp.csr_matrix(Aeq), np.r_[np.ones(len(D)), 1.0], np.r_[np.ones(len(D)), 1.0],
                               np.zeros(Y.shape[1]), np.full(Y.shape[1], np.inf))
        pi, sigma = dual[:len(D)], dual[-1]
        red = F["c"] - AD.T @ pi
        pv, y, _ = highs(red, A2, lo2, hi2, F["lb"], F["ub"], F["integ"])
        if pv - sigma >= -1e-7: return val, it + 1
        cols.append(np.round(y, 9))
    return val, 500

# ---------------------------------------------------------------- 5: RLT level 1
def rlt1(F):
    A = F["A"].toarray(); m, n = A.shape; lb, ub = F["lb"], F["ub"]
    binary = [F["integ"][j] and lb[j] == 0 and ub[j] == 1 for j in range(n)]
    pairs = {}
    for i in range(n):
        for j in range(i, n):
            if i == j and binary[i]: continue
            pairs[(i, j)] = n + len(pairs)
    N = n + len(pairs)
    def w(i, j):                                                 # index (or the x itself) of the product x_i x_j
        i, j = min(i, j), max(i, j)
        return ("x", i) if (i == j and binary[i]) else ("w", pairs[(i, j)])
    rows, rlo, rhi = [], [], []
    def add(coef, l, h):
        rows.append(coef); rlo.append(l); rhi.append(h)
    for r in range(m):                                           # the row itself
        add({j: A[r, j] for j in range(n) if A[r, j]}, F["lo"][r], F["hi"][r])
    for r in range(m):
        nz = [j for j in range(n) if A[r, j]]
        for k in range(n):
            # row times (x_k - lb_k):  lo (x_k - lb_k) <= sum_j a_j (x_j x_k - lb_k x_j) <= hi (x_k - lb_k)
            # row times (ub_k - x_k):  lo (ub_k - x_k) <= sum_j a_j (ub_k x_j - x_j x_k) <= hi (ub_k - x_k)
            for sgn, bnd in ((1, lb[k]), (-1, ub[k])):
                coef = {}
                for j in nz:
                    t, idx = w(j, k); key = idx if t == "w" else idx
                    coef[key] = coef.get(key, 0) + sgn * A[r, j]
                    coef[j] = coef.get(j, 0) - sgn * bnd * A[r, j]
                # both sides: lo <= expr - sgn lo x_k ... written as expr - sgn val x_k against -sgn val bnd
                lo_v, hi_v = F["lo"][r], F["hi"][r]
                cc = dict(coef)
                if not np.isinf(lo_v):
                    c1 = dict(cc); c1[k] = c1.get(k, 0) - sgn * lo_v
                    add(c1, -sgn * lo_v * bnd, np.inf)
                if not np.isinf(hi_v):
                    c2 = dict(cc); c2[k] = c2.get(k, 0) - sgn * hi_v
                    add(c2, -np.inf, -sgn * hi_v * bnd)
    for (i, j), idx in pairs.items():                            # bound-factor products
        # (x_i - lb_i)(x_j - lb_j) >= 0 ; (ub_i - x_i)(ub_j - x_j) >= 0 ; (x_i - lb_i)(ub_j - x_j) >= 0 ; (ub_i - x_i)(x_j - lb_j) >= 0
        for a, b in ((("l", i), ("l", j)), (("u", i), ("u", j)), (("l", i), ("u", j)), (("u", i), ("l", j))):
            coef = {idx: 0.0}; const = 0.0
            si = 1 if a[0] == "l" else -1; bi = lb[i] if a[0] == "l" else ub[i]
            sj = 1 if b[0] == "l" else -1; bj = lb[j] if b[0] == "l" else ub[j]
            # (si x_i - si bi)(sj x_j - sj bj) = si sj w - si sj bj x_i - si sj bi x_j + si sj bi bj >= 0
            coef[idx] += si * sj
            coef[i] = coef.get(i, 0) - si * sj * bj
            coef[j] = coef.get(j, 0) - si * sj * bi
            add(coef, -si * sj * bi * bj, np.inf)
    M = sp.lil_matrix((len(rows), N))
    for r, coef in enumerate(rows):
        for j, v in coef.items():
            if v: M[r, j] = v
    lbw = np.r_[lb, np.full(len(pairs), -np.inf)]; ubw = np.r_[ub, np.full(len(pairs), np.inf)]
    cw = np.r_[F["c"], np.zeros(len(pairs))]
    val, _, _ = highs(cw, M.tocsr(), np.array(rlo), np.array(rhi), lbw, ubw)
    return val, N, len(rows)

# ---------------------------------------------------------------- 6: plain branch-and-bound
def bnb(F, limit=200000):
    nodes, U = 0, np.inf; cnt = itertools.count()
    heap = [(-np.inf, next(cnt), F["lb"].copy(), F["ub"].copy())]
    while heap:
        bd, _, lb, ub = heapq.heappop(heap)
        if bd >= U - 1e-7: break
        val, x, _ = highs(F["c"], F["A"], F["lo"], F["hi"], lb, ub); nodes += 1
        if val is None or val >= U - 1e-7: continue
        frac = [(abs(x[j] - np.floor(x[j]) - 0.5), j) for j in range(len(x)) if F["integ"][j] and abs(x[j] - round(x[j])) > 1e-7]
        if not frac: U = val; continue
        j = min(frac)[1]
        l2, u2 = lb.copy(), ub.copy(); u2[j] = np.floor(x[j]); heapq.heappush(heap, (val, next(cnt), lb.copy(), u2))
        l3 = lb.copy(); l3[j] = np.ceil(x[j]); heapq.heappush(heap, (val, next(cnt), l3, ub.copy()))
        if nodes >= limit: break
    return U, nodes

if __name__ == "__main__":
    strong = {"1": amo.formulations()["z_lp_time_expanded_arc"], "4": core.dw_lp(bjv2000.build())[0]}
    out = []
    for name, F in EX:
        z, xlp, _ = highs(F["c"], F["A"], F["lo"], F["hi"], F["lb"], F["ub"])
        v, xstar, _ = highs(F["c"], F["A"], F["lo"], F["hi"], F["lb"], F["ub"], F["integ"])
        root = highs(F["c"], F["A"], F["lo"], F["hi"], F["lb"], F["ub"], F["integ"], nodes=1)[2]
        ld, it = lagr_decomp(F, xstar); rl, N, M = rlt1(F); U, nodes = bnb(F)
        g = lambda B: (100 * (v - B) / v, 100 * (B - z) / (v - z))
        row = dict(example=name, n=len(F["c"]), v=v, z=z, G0=100 * (v - z) / v, strong=strong.get(name), root=root, ld=ld,
                   ld_iters=it, rlt=rl, rlt_size=(N, M), bnb_value=U, bnb_nodes=nodes)
        out.append(row)
        s = f"{strong[name]:.4f}" if name in strong else "   -   "
        print(f"Ex {name:17s} n={len(F['c']):3d} v={v:12.4f} z={z:12.4f} G0={row['G0']:5.1f}% | strong {s} | root {root:12.4f}"
              f" | LD {ld:12.4f} ({it} it) | RLT1 {rl:12.4f} ({N} vars, {M} rows) | B&B {U:.4f} in {nodes} nodes")
        for key in ("strong", "root", "ld", "rlt"):
            B = row[key]
            if B is not None: print(f"      {key:6s} gap to v after {g(B)[0]:6.2f}%   gap closed {g(B)[1]:6.1f}%")
