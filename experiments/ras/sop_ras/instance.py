"""Build one rung's instance: block sequences per commodity, candidate blocks, and the rows of the column form.

Option max_hubs = 2 (rungs of tier G) also allows two hubs on one sequence.
A commodity is one demand record (origin yard, destination yard, block type, cars per 70-day cycle times the demand
multiplier).  It is served on one block sequence (C1, C7):
    Merchandise, Coal, Grain   direct, or through one hub (a level 1 or 2 yard of the region allowed to classify that
                               type) whose detour is within the circuity limit (C6, max_circuitous_ratio)
    Intermodal, Automobile     direct only, never classified (problem statement 1.1)
or it is left unserved at the Stress Score price (stress_penalty_M dollars per car-mile of its shortest distance).
A block is (from yard, to yard, block type): one type per block (C8).
Costs: block_fixed_cost per block built; transport_cost_coefficient per car-mile; the hub's handling_cost per car;
interchange_cost per car for each block whose two yards belong to different railroads.
Rows (the paper's column form, over 0-1 variables x_j for sequences and y_b for blocks):
    D  sum of x_j over a commodity's sequences = 1                       (kept in every subproblem)
    T  blocks of Merchandise/Coal/Grain built at a yard <= num_tracks   (C2, kept in every subproblem)
    E  forcing      x_j - y_b <= 0                       for every block b on sequence j
       min volume   m_b y_b - sum_j v_j x_j <= 0          for every block b (C4, by block length)
       handling     sum_{j through hub h} v_j x_j <= cap_h                   (C3)
Link capacity (C5, loose in the release) and train decisions are not modelled.
"""
import math, time
import numpy as np
from . import data as Dt


def build(region="SE", types=("Merchandise",), mult=1.0, layer="l1", hub_levels=(1, 2),
          respect_allowed=True, max_commodities=None, max_hubs=1, two_hub_options=30):
    """max_hubs = 2 adds sequences through two hubs (three blocks, two reclassifications): for each commodity the
    two_hub_options cheapest pairs (by miles plus handling) within the circuity limit."""
    t0 = time.time()
    yards, s, demand = Dt.load_layer(layer)
    name, pred = Dt.REGIONS[region]
    inreg = {y for y, r in yards.items() if pred(r["x"], r["y"])}
    dem = [r for r in demand if r["t"] in types and r["o"] in inreg and r["d"] in inreg]
    if max_commodities:
        dem = dem[:max_commodities]
    hubs = sorted(y for y in inreg if yards[y]["level"] in hub_levels)
    ids, DM = Dt.distances(yards.keys())
    pos = {int(y): i for i, y in enumerate(ids)}
    circ = s.get("max_circuitous_ratio", 1.3)
    tc, ic, stress = s.get("transport_cost_coefficient", 1.0), s.get("interchange_cost", 100.0), s["stress_penalty_M"]
    hub_pos = np.array([pos[h] for h in hubs], dtype=np.int64)
    rr = {y: yards[y]["railroad"] for y in yards}

    seq_k, seq_cost, seq_v, seq_hub, seq_hub2, seq_b1, seq_b2, seq_b3 = [], [], [], [], [], [], [], []
    bidx, blocks = {}, []                                   # block key (a, b, type) -> index; blocks: (a, b, type, miles)
    com = []                                                # commodity records kept
    skipped = 0

    def block(a, b, t):
        key = (a, b, t)
        i = bidx.get(key)
        if i is None:
            i = bidx[key] = len(blocks); blocks.append((a, b, t, float(DM[pos[a], pos[b]])))
        return i

    for r in dem:
        o, d, t = r["o"], r["d"], r["t"]
        sp_ = DM[pos[o], pos[d]]
        if not np.isfinite(sp_) or o == d:
            skipped += 1; continue
        k = len(com); v = r["v"] * mult
        com.append(dict(id=r["id"], o=o, d=d, t=t, v=v, sp=float(sp_)))
        # direct
        seq_k.append(k); seq_v.append(v); seq_hub.append(-1)
        seq_cost.append(v * tc * sp_ + ic * v * (rr[o] != rr[d])); seq_b1.append(block(o, d, t)); seq_b2.append(-1)
        seq_hub2.append(-1); seq_b3.append(-1)
        if t in Dt.CLASSIFIED and len(hub_pos):
            via = DM[pos[o], hub_pos] + DM[hub_pos, pos[d]]
            ok = np.nonzero(via <= circ * sp_ + 1e-9)[0]
            for i in ok:
                h = hubs[i]
                if h in (o, d):
                    continue
                if respect_allowed and t.lower() not in yards[h]["allowed"]:
                    continue
                miles = DM[pos[o], pos[h]] + DM[pos[h], pos[d]]
                cost = v * tc * miles + v * yards[h]["hcost"] + ic * v * ((rr[o] != rr[h]) + (rr[h] != rr[d]))
                seq_k.append(k); seq_v.append(v); seq_hub.append(h); seq_cost.append(cost)
                seq_b1.append(block(o, h, t)); seq_b2.append(block(h, d, t)); seq_hub2.append(-1); seq_b3.append(-1)
            if max_hubs >= 2:
                elig = np.array([h not in (o, d) and (not respect_allowed or t.lower() in yards[h]["allowed"]) for h in hubs])
                A1 = DM[pos[o], hub_pos]; A3 = DM[hub_pos, pos[d]]
                A2 = DM[np.ix_(hub_pos, hub_pos)]
                tot = A1[:, None] + A2 + A3[None, :]
                okm = (tot <= circ * sp_ + 1e-9) & elig[:, None] & elig[None, :]
                np.fill_diagonal(okm, False)
                i1, i2 = np.nonzero(okm)
                if len(i1):
                    hc = np.array([yards[h]["hcost"] for h in hubs])
                    score = tot[i1, i2] + hc[i1] + hc[i2]
                    keep = np.argsort(score, kind="stable")[:two_hub_options]
                    for a_, b_ in zip(i1[keep], i2[keep]):
                        h1, h2 = hubs[a_], hubs[b_]
                        miles = tot[a_, b_]
                        cost = (v * tc * miles + v * (yards[h1]["hcost"] + yards[h2]["hcost"])
                                + ic * v * ((rr[o] != rr[h1]) + (rr[h1] != rr[h2]) + (rr[h2] != rr[d])))
                        seq_k.append(k); seq_v.append(v); seq_hub.append(h1); seq_hub2.append(h2); seq_cost.append(cost)
                        seq_b1.append(block(o, h1, t)); seq_b2.append(block(h1, h2, t)); seq_b3.append(block(h2, d, t))
        # unserved
        seq_k.append(k); seq_v.append(v); seq_hub.append(-2); seq_cost.append(stress * v * sp_)
        seq_b1.append(-1); seq_b2.append(-1); seq_hub2.append(-1); seq_b3.append(-1)

    inst = dict(region=region, region_name=name, types=list(types), mult=mult, layer=layer, yards=yards, setting=s,
                commodities=com, hubs=hubs, blocks=blocks, skipped=skipped,
                seq_k=np.array(seq_k, dtype=np.int64), seq_cost=np.array(seq_cost), seq_v=np.array(seq_v),
                seq_hub=np.array(seq_hub, dtype=np.int64), seq_hub2=np.array(seq_hub2, dtype=np.int64),
                seq_b1=np.array(seq_b1, dtype=np.int64), seq_b2=np.array(seq_b2, dtype=np.int64),
                seq_b3=np.array(seq_b3, dtype=np.int64), max_hubs=max_hubs, build_sec=time.time() - t0)
    return inst


def size(inst):
    v = sum(c["v"] for c in inst["commodities"])
    return dict(commodities=len(inst["commodities"]), cars=v, hubs=len(inst["hubs"]), blocks=len(inst["blocks"]),
                sequences=int(len(inst["seq_k"])), skipped_no_path=inst["skipped"],
                by_type={t: sum(1 for c in inst["commodities"] if c["t"] == t) for t in inst["types"]})
