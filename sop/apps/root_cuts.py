"""The root bound of a MIP solver with its cuts, next to the bounds of the paper (review item 3).

HiGHS (highspy) is run on the column form of each example with mip_max_nodes = 1, so it stops after the root:
presolve, the root LP, and its cutting-plane rounds.  The dual bound it reports then is "LP plus the solver's
root cuts".  Run:  python3 -m sop.apps.root_cuts
"""
import numpy as np
import scipy.sparse as sp
import highspy
from .. import core
from . import gap, blocking4, bjv2000, ras_region, ras_medium


def root_bound(c, A, lo, hi):
    h = highspy.Highs(); h.setOptionValue("output_flag", False)
    h.setOptionValue("mip_max_nodes", 1); h.setOptionValue("mip_rel_gap", 1e-9)
    n = len(c); A = sp.csc_matrix(A)
    lp = highspy.HighsLp(); lp.num_col_ = n; lp.num_row_ = A.shape[0]
    lp.col_cost_ = np.asarray(c, float); lp.col_lower_ = np.zeros(n); lp.col_upper_ = np.ones(n)
    lp.row_lower_ = np.asarray(lo, float); lp.row_upper_ = np.asarray(hi, float)
    lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_ = A.indptr; lp.a_matrix_.index_ = A.indices; lp.a_matrix_.value_ = A.data
    lp.integrality_ = [highspy.HighsVarType.kInteger] * n
    h.passModel(lp); h.run()
    info = h.getInfo()
    return info.mip_dual_bound, info.objective_function_value, info.mip_node_count


def problem_matrices(P):
    n = len(P.cols); kid = P.k_index(); m = len(P.R)
    rows, lo, hi = [], [], []
    D = sp.lil_matrix((len(kid), n)); E = sp.lil_matrix((m, n))
    for j, col in enumerate(P.cols):
        D[kid[col.k], j] = 1
        for i, a in P.load[j].items(): E[i, j] = a
    lo = np.r_[[P.rhs[i] if P.sense[i] == "=" else -np.inf for i in range(m)], np.ones(len(kid))]
    hi = np.r_[P.rhs, np.ones(len(kid))]
    return [c.cost for c in P.cols], sp.vstack([E, D]), lo, hi


def rows():
    out = []
    for name, P in [("GAP 2x7 (c0207)", gap.build()), ("Four-yard line, 1.0x", blocking4.build(1.0)),
                    ("Four-yard line, 2.0x", blocking4.build(2.0)), ("BJV App. B, aggregate (2')", bjv2000.build(forcing="aggregate"))]:
        c, A, lo, hi = problem_matrices(P)
        out.append((name, core.dw_lp(P)[0]) + root_bound(c, A, lo, hi))
    for mult in (0.5, 1.0, 2.0):
        M = ras_medium.Model(ras_region.build_mip(mult))
        A = sp.vstack([M.E, M.T, M.D]).tocsr()
        lo = np.r_[np.full(M.m + len(M.tb), -np.inf), np.ones(len(M.ks))]
        hi = np.r_[M.b, M.tb, np.ones(len(M.ks))]
        z = M.lp(None, None)[0] if M.lp.__code__.co_argcount > 1 else M.lp()[0]
        out.append((f"RAS Southeast, {mult:g}x", z) + root_bound(M.c, A, lo, hi))
    return out


if __name__ == "__main__":
    print(f"{'example':30s} {'LP / z_DW':>14s} {'root bound':>14s} {'incumbent':>14s} nodes")
    for name, z, bd, inc, nodes in rows():
        print(f"{name:30s} {z:14,.2f} {bd:14,.2f} {inc:14,.2f} {nodes}")
