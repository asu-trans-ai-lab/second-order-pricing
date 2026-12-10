"""A thin wrapper around HiGHS (highspy) for LPs and 0-1 programs given as sparse rows.

solve(c, A, row_lo, row_hi, col_lo, col_hi, integer_mask, ...) returns a dict with
    status       HiGHS model status as text ("Optimal", "Time limit reached", "Infeasible", ...)
    obj          objective of the best solution found (math.inf if none)
    bound        the dual (lower) bound proven (for a MIP: mip_dual_bound; for an LP: obj)
    gap          relative gap (MIP)
    nodes        branch-and-bound nodes (MIP)
    x            column values (None if no solution)
    row_dual     row duals (LP only)
    sec          wall-clock seconds
Falls back to scipy.optimize when highspy is missing (no row duals for MIPs, no node counts).
"""
import math, time
import numpy as np
import scipy.sparse as sp

try:
    import highspy
except ImportError:                      # pragma: no cover
    highspy = None

THREADS = None                           # set by the runner from ladder.json / the command line
LOG_FILE = None


def solve(c, A, row_lo, row_hi, col_lo, col_hi, integer=None, time_limit=600.0, mip_rel_gap=1e-9,
          objective_bound=None, verbose=False, start=None):
    A = sp.csc_matrix(A)
    n, m = A.shape[1], A.shape[0]
    t0 = time.time()
    if highspy is None:
        return _scipy(c, A, row_lo, row_hi, col_lo, col_hi, integer, time_limit, mip_rel_gap, t0)
    h = highspy.Highs()
    h.setOptionValue("output_flag", bool(verbose or LOG_FILE))
    if LOG_FILE:
        h.setOptionValue("log_file", LOG_FILE)
        h.setOptionValue("log_to_console", bool(verbose))
    h.setOptionValue("time_limit", float(time_limit))
    if THREADS:
        h.setOptionValue("threads", int(THREADS))
    if integer is not None and np.any(integer):
        h.setOptionValue("mip_rel_gap", float(mip_rel_gap))
    if objective_bound is not None and integer is not None and np.any(integer):
        h.setOptionValue("objective_bound", float(objective_bound))
    lp = highspy.HighsLp()
    lp.num_col_, lp.num_row_ = n, m
    lp.col_cost_ = np.asarray(c, dtype=np.float64)
    lp.col_lower_ = np.asarray(col_lo, dtype=np.float64); lp.col_upper_ = np.asarray(col_hi, dtype=np.float64)
    lp.row_lower_ = np.asarray(row_lo, dtype=np.float64); lp.row_upper_ = np.asarray(row_hi, dtype=np.float64)
    lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_ = A.indptr.astype(np.int32); lp.a_matrix_.index_ = A.indices.astype(np.int32)
    lp.a_matrix_.value_ = A.data.astype(np.float64)
    lp.a_matrix_.num_col_, lp.a_matrix_.num_row_ = n, m
    mip = integer is not None and bool(np.any(integer))
    if mip:
        lp.integrality_ = [highspy.HighsVarType.kInteger if b else highspy.HighsVarType.kContinuous for b in integer]
    h.passModel(lp)
    if start is not None and mip:
        sol0 = highspy.HighsSolution()
        sol0.col_value = list(np.asarray(start, dtype=np.float64)); sol0.value_valid = True
        h.setSolution(sol0)
    h.run()
    st = h.getModelStatus(); status = h.modelStatusToString(st)
    info = h.getInfo(); sol = h.getSolution()
    has = info.primal_solution_status >= 2 if hasattr(info, "primal_solution_status") else True
    x = np.array(sol.col_value) if has and len(sol.col_value) == n else None
    obj = info.objective_function_value if x is not None else math.inf
    out = dict(status=status, obj=obj, x=x, sec=time.time() - t0)
    if mip:
        out.update(bound=info.mip_dual_bound, gap=info.mip_gap, nodes=info.mip_node_count)
    else:
        out.update(bound=obj, gap=0.0, nodes=0, row_dual=np.array(sol.row_dual) if x is not None else None,
                   optimal=(status == "Optimal"))
    return out


def _scipy(c, A, row_lo, row_hi, col_lo, col_hi, integer, time_limit, gap, t0):   # pragma: no cover
    from scipy.optimize import milp, LinearConstraint, Bounds
    integ = np.zeros(len(c)) if integer is None else np.asarray(integer, dtype=float)
    res = milp(c, constraints=LinearConstraint(A, row_lo, row_hi), bounds=Bounds(col_lo, col_hi), integrality=integ,
               options={"time_limit": time_limit, "mip_rel_gap": gap})
    x = res.x
    out = dict(status=str(res.message), obj=res.fun if x is not None else math.inf, x=x, sec=time.time() - t0,
               bound=getattr(res, "mip_dual_bound", None), gap=getattr(res, "mip_gap", None), nodes=getattr(res, "mip_node_count", None))
    if not np.any(integ):
        out["row_dual"] = None
        out["optimal"] = res.status == 0
    return out
