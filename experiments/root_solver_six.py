"""Root bound of a general MIP solver (HiGHS: presolve, root LP, root cuts; mip_max_nodes = 1) on the column form of
each of the six examples, next to the LP bound z, the augmented bound and the optimum v."""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE)
_RAS = _os.environ.get("RAS_LADDER") or _os.path.join(_HERE, "ras")
import sys
import numpy as np, scipy.sparse as sp, highspy
sys.path.insert(0, _ROOT); sys.path.insert(0, _HERE)
from sop.apps import amo, gap, bjv2000, blocking4, snsp_ex1
from sop.apps.root_cuts import problem_matrices
from sop import core
import transition as TV

def solve(c, A, lo, hi, lb, ub, integ, nodes=1):
    h = highspy.Highs(); h.setOptionValue("output_flag", False)
    if nodes is not None: h.setOptionValue("mip_max_nodes", nodes)
    h.setOptionValue("mip_rel_gap", 1e-9)
    A = sp.csc_matrix(A); n = len(c)
    lp = highspy.HighsLp(); lp.num_col_ = n; lp.num_row_ = A.shape[0]
    lp.col_cost_ = np.asarray(c, float); lp.col_lower_ = np.asarray(lb, float); lp.col_upper_ = np.asarray(ub, float)
    lp.row_lower_ = np.asarray(lo, float); lp.row_upper_ = np.asarray(hi, float)
    lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_ = A.indptr; lp.a_matrix_.index_ = A.indices; lp.a_matrix_.value_ = A.data
    lp.integrality_ = [highspy.HighsVarType.kInteger if b else highspy.HighsVarType.kContinuous for b in integ]
    h.passModel(lp); h.run(); info = h.getInfo()
    return info.mip_dual_bound, info.objective_function_value, info.mip_node_count

def core_example(P):
    c, A, lo, hi = problem_matrices(P); n = len(c)
    return solve(c, A, lo, hi, np.zeros(n), np.ones(n), [True] * n)

def example2():
    n = TV.n; N = 2 * n + 1
    c = [TV.C[j]["c"] for _ in range(2) for j in range(n)] + [1.0]
    R, lo, hi = [], [], []
    for k in range(2):
        r = np.zeros(N); r[k*n:(k+1)*n] = 1; R.append(r); lo.append(1); hi.append(1)
    r = np.zeros(N)
    for k in range(2):
        for j in range(n):
            if "P" in TV.C[j]["S"]: r[k*n+j] = 1
    R.append(r); lo.append(1); hi.append(1)
    for k in range(2):
        r = np.zeros(N); r[k*n:(k+1)*n] = [TV.C[j]["t"] for j in range(n)]; R.append(r); lo.append(-np.inf); hi.append(14)
    r = np.zeros(N)
    for k in range(2):
        for j in range(n):
            if TV.LINK in TV.C[j]["arcs"]: r[k*n+j] = TV.W
    r[-1] = -1; R.append(r); lo.append(-np.inf); hi.append(TV.W)
    return solve(c, np.array(R), lo, hi, np.zeros(N), np.r_[np.ones(2*n), np.inf], [True] * (2*n) + [False])

def example6():
    Q, U, S, TA = snsp_ex1.Q, snsp_ex1.U, snsp_ex1.S, snsp_ex1.TA
    cols = [(k, s) for k in Q for s in S[k]]; nx, ny = len(cols), len(TA); N = nx + ny
    c = np.r_[np.zeros(nx), np.ones(ny)]
    R, lo, hi = [], [], []
    for k in Q:
        r = np.zeros(N)
        for j, (kk, s) in enumerate(cols):
            if kk == k: r[j] = 1
        R.append(r); lo.append(1); hi.append(1)
    for i, ta in enumerate(TA):
        r = np.zeros(N)
        for j, (k, s) in enumerate(cols):
            if ta in s: r[j] = Q[k]
        r[nx + i] = -U; R.append(r); lo.append(-np.inf); hi.append(0)
    return solve(c, np.array(R), lo, hi, np.zeros(N), np.r_[np.ones(nx), np.full(ny, 3)], [True] * N)

if __name__ == "__main__":
    rows = [("1", core_example(amo.build())), ("2", example2()), ("3", core_example(gap.build())),
            ("4", core_example(bjv2000.build(forcing="aggregate"))), ("5 1.0x", core_example(blocking4.build(1.0))),
            ("5 2.0x", core_example(blocking4.build(2.0))), ("6", example6())]
    for name, (bd, inc, nodes) in rows:
        print(f"Example {name:7s} root bound {bd:14,.4f}  incumbent {inc:14,.4f}  nodes {nodes}")
