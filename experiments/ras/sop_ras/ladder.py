"""Run one rung of the ladder in stages, saving after every stage so a stopped run resumes where it stopped.

Stages:  build -> lp -> lagrangian -> mip -> ladder -> plan
Files:   results/<id>.json        everything reported for the rung (rewritten after each stage)
         results/<id>_state.npz   row prices mu and the best plan found (for resuming)
         logs/<id>.log            the console output;  logs/<id>_highs.log  the solver's own log
"""
import json, math, os, platform, sys, time
import numpy as np
from . import highs as H
from . import instance as I
from .model import Model

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
RES, LOGS = os.path.join(ROOT, "results"), os.path.join(ROOT, "logs")
STAGES = ("build", "lp", "lagrangian", "mip", "ladder", "plan")


class Tee:
    def __init__(self, path):
        self.f = open(path, "a", encoding="utf-8")

    def __call__(self, *a):
        s = " ".join(str(x) for x in a)
        stamp = time.strftime("%H:%M:%S")
        print(f"[{stamp}] {s}", flush=True)
        self.f.write(f"[{stamp}] {s}\n"); self.f.flush()



def certifies(J):
    """Proposition 3(c): the exact joint minimizer is a certificate only if it is feasible and its augmented value
    equals its cost (phi(x) = c'x). Checking positive residuals alone is not enough: on a slack row with mu_i > 0 the
    row term g_i(a_i) is negative, so phi(x) < c'x and the point need not be optimal (found on R07 at 10%)."""
    if not (J.get("exact") and J.get("feasible") and J.get("misses", 1) == 0):
        return False
    phi, cost = J.get("q_plan"), J.get("cost")
    if phi is None or cost is None:
        return False
    return abs(phi - cost) <= 1e-6 * max(1.0, abs(cost))

def load_config(path=None):
    cfg = json.load(open(path or os.path.join(ROOT, "ladder.json"), encoding="utf-8"))
    out = []
    for r in cfg["rungs"]:
        d = dict(cfg["defaults"]); d.update(r); out.append(d)
    return out


def result_path(rid):
    return os.path.join(RES, f"{rid}.json")


def load_result(rid):
    p = result_path(rid)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def status_of(rid):
    r = load_result(rid)
    if r is None:
        return "not started"
    done = r.get("stages_done", [])
    if "plan" in done:
        return "done"
    return "stopped after " + (done[-1] if done else "nothing")


def _save(rec):
    os.makedirs(RES, exist_ok=True)
    tmp = result_path(rec["id"]) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    os.replace(tmp, result_path(rec["id"]))


def _state(rid, **kw):
    p = os.path.join(RES, f"{rid}_state.npz")
    old = dict(np.load(p, allow_pickle=False)) if os.path.exists(p) else {}
    if kw:
        old.update({k: v for k, v in kw.items() if v is not None})
        np.savez_compressed(p, **old)
    return old


def run_rung(rung, time_scale=1.0, threads=None, force=False, only=None, max_gb=None):
    rid = rung["id"]
    os.makedirs(LOGS, exist_ok=True); os.makedirs(RES, exist_ok=True)
    log = Tee(os.path.join(LOGS, f"{rid}.log"))
    H.THREADS = threads
    H.LOG_FILE = os.path.join(LOGS, f"{rid}_highs.log")
    if force:
        for p in (result_path(rid), os.path.join(RES, f"{rid}_state.npz")):
            if os.path.exists(p):
                os.remove(p)
    rec = load_result(rid) or dict(id=rid, rung={k: v for k, v in rung.items()}, stages_done=[], started=time.ctime(),
                                   machine=dict(python=sys.version.split()[0], platform=platform.platform(),
                                                cpus=os.cpu_count(), threads=threads))
    done = set(rec["stages_done"])
    want = set(only) if only else set(STAGES)
    T = lambda key: float(rung[key]) * time_scale
    log(f"=== {rid} {rung.get('tier','')}: region {rung['region']}, types {','.join(rung['types'])}, demand {rung['mult']}x")
    if rung.get("note"):
        log("    " + rung["note"])

    # build (always rebuilt: it is cheap next to the solves, and nothing large is stored)
    t = time.time()
    inst = I.build(rung["region"], tuple(rung["types"]), float(rung["mult"]), layer=rung["layer"],
                   hub_levels=tuple(rung["hub_levels"]), respect_allowed=bool(rung["respect_allowed"]),
                   max_hubs=int(rung["max_hubs"]), two_hub_options=int(rung["two_hub_options"]))
    M = Model(inst)
    sz = dict(I.size(inst), **M.size())
    est_gb = (M.E.nnz + M.D.nnz + M.T.nnz) * 120 / 1e9
    rec["size"] = sz; rec["region_name"] = inst["region_name"]
    rec["build"] = dict(sec=time.time() - t, est_gb=est_gb)
    log(f"build: {sz['commodities']:,} commodities, {sz['cars']:,.0f} cars, {sz['hubs']} hubs, {sz['blocks']:,} blocks, "
        f"{sz['sequences']:,} sequences, {sz['coupling_rows']:,} coupling rows, {sz['nonzeros']:,} nonzeros "
        f"({rec['build']['sec']:.1f} s; memory estimate {est_gb:.2f} GB)")
    if max_gb and est_gb > max_gb:
        log(f"STOP: the memory estimate {est_gb:.2f} GB is above --max-gb {max_gb}"); rec["stopped"] = "memory"; _save(rec)
        return rec
    if "build" not in done:
        rec["stages_done"].append("build"); _save(rec)
    st = _state(rid)

    # lp
    if "lp" in want and "lp" not in done:
        r = M.lp(time_limit=T("lp_time"))
        rec["lp"] = dict(z=r["z"], status=r["status"], sec=r["sec"])
        log(f"lp: z = {r['z']:,.1f} ({r['status']}, {r['sec']:.1f} s)")
        if r["mu"] is None:
            log("STOP: no LP optimum within the time limit"); rec["stopped"] = "lp"; _save(rec); return rec
        _state(rid, mu=r["mu"]); rec["stages_done"].append("lp"); _save(rec); st = _state(rid)
    if "mu" not in st:
        log("STOP: no row prices yet (run the lp stage)"); _save(rec); return rec
    mu = st["mu"]; z = rec["lp"]["z"]

    # lagrangian
    if "lagrangian" in want and "lagrangian" not in done:
        t = time.time(); L, _ = M.lagrangian(mu)
        rec["lagrangian"] = dict(L=L, sec=time.time() - t, L_minus_z=L - z)
        log(f"lagrangian: L(mu) = {L:,.1f} (L - z = {L - z:,.3f}; {time.time() - t:.1f} s)")
        rec["stages_done"].append("lagrangian"); _save(rec)
    L = rec["lagrangian"]["L"]

    # mip: the optimum, or the incumbent and HiGHS's dual bound at the time limit
    if "mip" in want and "mip" not in done:
        r = M.mip(time_limit=T("mip_time"), mip_rel_gap=rung["mip_rel_gap"])
        trivial = float(sum(M.c[j] for j in range(M.nS) if inst["seq_hub"][j] == -2))      # every commodity unserved
        has = r["x"] is not None and np.isfinite(r["v"])
        rec["mip"] = dict(v=r["v"] if has else None, bound=r["bound"], gap=r["gap"], nodes=r["nodes"], status=r["status"],
                          sec=r["sec"], all_unserved=trivial, optimal=(r["status"] == "Optimal"))
        U = r["v"] if has else trivial
        rec["incumbent"] = dict(U=U, source="mip" if has else "all unserved")
        if has:
            _state(rid, x_inc=r["x"])
        log(f"mip: v = {rec['mip']['v'] if has else 'none'}; dual bound {r['bound']}; status {r['status']}; "
            f"{r['nodes']} nodes; {r['sec']:.1f} s")
        rec["stages_done"].append("mip"); _save(rec)
    U = rec["incumbent"]["U"]
    thr = 2 * (U - L)
    rec["threshold"] = thr

    # ladder: the joint minimum at fractions of the threshold, with mu fixed at the LP prices
    if "ladder" in want and "ladder" not in done:
        lad = rec.setdefault("ladder", [])
        have = {round(d["frac"], 6) for d in lad}
        gap = U - z
        mip_bound = rec["mip"]["bound"] if rec.get("mip") else None
        for f in rung["fractions"]:
            if round(f, 6) in have:
                continue
            if rung["stop_when_closed"] and any(d.get("closed") for d in lad):
                lad.append(dict(frac=f, skipped="closed at a smaller fraction")); _save(rec); continue
            rho = f * thr
            if rho <= 0:
                lad.append(dict(frac=f, skipped="no gap")); _save(rec); continue
            mode = rung["jm_mode"]
            if mode == "auto":
                K = max(1, math.ceil(math.sqrt(max(2 * (U - L) / rho, 1.0))))
                mode = "full" if M.m * (K + 1) <= rung["max_full_cuts"] else "lazy"
            xs = _state(rid).get("x_inc")
            J = M.joint_min(mu, rho, U=U, mode=mode, time_limit=T("jm_time"), x_start=xs)
            q = J["q"] if J.get("q") is not None else -math.inf
            closed_pct = 100.0 * (min(q, U) - z) / gap if gap > 1e-9 and np.isfinite(q) else (100.0 if gap <= 1e-9 else None)
            cert = certifies(J)
            d = dict(frac=f, rho=rho, mode=mode, q=q, exact=J.get("exact"), status=J["status"], closed_pct=closed_pct,
                     certificate=cert, plan_cost=J.get("cost"), misses=J.get("misses"), cuts=J["cuts"], rounds=J["rounds"],
                     K=J["K"], sec=J["sec"], warning=J.get("warning"), q_vs_mip_bound=(q - mip_bound) if (mip_bound is not None and np.isfinite(q)) else None,
                     closed=bool(np.isfinite(q) and q >= U - 1e-7 * max(1.0, abs(U))) or cert)
            if cert and J["cost"] < U - 1e-6:
                rec["incumbent"] = dict(U=J["cost"], source=f"joint minimizer at {f:.0%} of the threshold")
                _state(rid, x_inc=J["x"])
            lad.append(d)
            log(f"ladder {f:6.1%}: q = {q:,.1f} ({'exact' if J.get('exact') else J['status']}), closes "
                f"{closed_pct if closed_pct is None else round(closed_pct, 1)}% of the gap, certificate {cert}, "
                f"{J['cuts']:,} cuts, {J['rounds']} round(s), {J['sec']:.1f} s [{mode}]"
                + (f"  WARNING: {J['warning']}" if J.get("warning") else ""))
            _save(rec)
        rec["stages_done"].append("ladder"); _save(rec)

    # plan: what the best plan found looks like
    if "plan" in want and "plan" not in done:
        st = _state(rid)
        if "x_inc" in st:
            rec["plan"] = M.plan_summary(st["x_inc"])
            p = rec["plan"]
            log(f"plan: {p['blocks_built']:,} blocks, {p['commodities_served']:,} of {sz['commodities']:,} commodities served "
                f"({p['via_hub']:,} through a hub), {p['cars_unserved']:,.0f} cars unserved, cost {p['cost']:,.1f}")
        rec["stages_done"].append("plan"); rec["finished"] = time.ctime(); _save(rec)
    check_expect(rec, log)
    return rec


def check_expect(rec, log=print):
    exp = rec["rung"].get("expect")
    if not exp:
        return None
    ok, notes = True, []
    if "z" in exp and rec.get("lp"):
        good = abs(rec["lp"]["z"] - exp["z"]) <= 1.0; ok &= good; notes.append(f"z {'ok' if good else 'DIFFERS'}")
    if "v" in exp and rec.get("mip") and rec["mip"].get("v") is not None:
        good = abs(rec["mip"]["v"] - exp["v"]) <= 1.0; ok &= good; notes.append(f"v {'ok' if good else 'DIFFERS'}")
    for f, want in exp.get("closed_pct", {}).items():
        d = next((d for d in rec.get("ladder", []) if abs(d["frac"] - float(f)) < 1e-9 and d.get("closed_pct") is not None), None)
        if d is None:
            last = [x for x in rec.get("ladder", []) if x.get("closed_pct") is not None and x["frac"] < float(f)]
            if last and last[-1].get("closed"):
                continue                                         # closed earlier: the larger fraction closes too
            continue
        good = abs(d["closed_pct"] - want) <= 0.6
        ok &= good; notes.append(f"{float(f):.0%}: {d['closed_pct']:.1f} vs {want} {'ok' if good else 'DIFFERS'}")
    rec["regression"] = dict(ok=bool(ok), notes=notes)
    _save(rec)
    log(f"regression check: {'PASS' if ok else 'DIFFERS'} ({'; '.join(notes)})")
    return ok
