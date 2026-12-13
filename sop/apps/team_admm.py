"""Team by team (block Gauss-Seidel, the ADMM pattern of Yao et al. 2019 with teams in place of vehicles):
freeze every other team, solve one team exactly by the cumulative-count DP started from the frozen teams' usage,
move to the next team, stop when no team improves. Compared with k-exchange and with the joint minimum.
    python3 -m sop.apps.team_admm"""
import time, numpy as np
from ..core import dw_lp, row_term, joint_min, k_exchange, al_value
from . import blocking4, bjv2000

def team_move(P, mu, rho, sel, team_pos):
    """best joint choice of the subunits at positions team_pos, the others frozen (exact, cumulative DP)."""
    m = len(P.R); others = [t for t in range(len(P.subunits)) if t not in team_pos]
    n0 = np.zeros(m)
    for t in others:
        for i, v in P.load[sel[t]].items(): n0[i] += v
    rows = sorted({i for t in team_pos for j in P.by_k[P.subunits[t]] for i in P.load[j]}); idx = {i: a for a, i in enumerate(rows)}
    states = {tuple(n0[i] for i in rows): (0.0, ())}; count = 1
    for t in team_pos:
        nxt = {}
        for s, (c, path) in states.items():
            for j in P.by_k[P.subunits[t]]:
                s2 = list(s)
                for i, v in P.load[j].items(): s2[idx[i]] += v
                s2 = tuple(s2); c2 = c + P.cols[j].cost
                if s2 not in nxt or c2 < nxt[s2][0]: nxt[s2] = (c2, path + (j,))
        states = nxt; count += len(states)
    best = min(states.items(), key=lambda kv: kv[1][0] + sum(row_term(kv[0][a], P.rhs[i], P.sense[i], mu[i], rho)[0] for a, i in enumerate(rows)))
    new = list(sel)
    for t, j in zip(team_pos, best[1][1]): new[t] = j
    return new, count

def team_gs(P, mu, rho, start, teams, sweeps=50):
    pos = {k: t for t, k in enumerate(P.subunits)}; tp = [[pos[k] for k in T] for T in teams]
    sel = list(start); cur = al_value(P, sel, mu, rho); states = 0
    for _ in range(sweeps):
        improved = False
        for T in tp:
            new, c = team_move(P, mu, rho, sel, T); states += c; v = al_value(P, new, mu, rho)
            if v < cur - 1e-9: sel, cur, improved = new, v, True
        if not improved: break
    return cur, sel, states

def compare(name, P, v, team_sets, starts=40, seed=5):
    z, lam, mu = dw_lp(P); mu = np.array(mu, float); rho = 2 * (v - z) * 1.01
    q = joint_min(P, mu, rho)[0]; rng = np.random.default_rng(seed)
    S = [tuple(int(rng.choice(P.by_k[k])) for k in P.subunits) for _ in range(starts)]
    out = [f"== {name}: q = {q:,.1f} (= v), rho = 1.01 x threshold, {starts} random starts"]
    out.append(f"  {'method':52s} {'reach q':>8s} {'mean above q':>13s} {'s/start':>8s}")
    for k in (1, 2, 3, 4):
        t0 = time.time(); vals = np.array([k_exchange(P, mu, rho, s, k=k)[0] for s in S]); dt = (time.time() - t0) / starts
        out.append(f"  {'k-exchange, k = ' + str(k):52s} {100 * np.mean(vals <= q + 1e-6):7.0f}% {np.mean(vals - q):13,.1f} {dt:8.2f}")
    for label, teams in team_sets:
        t0 = time.time(); vals = np.array([team_gs(P, mu, rho, s, teams)[0] for s in S]); dt = (time.time() - t0) / starts
        out.append(f"  {'team by team: ' + label:52s} {100 * np.mean(vals <= q + 1e-6):7.0f}% {np.mean(vals - q):13,.1f} {dt:8.2f}")
    return out

if __name__ == "__main__":
    D = blocking4.build(1.0); B = bjv2000.build(forcing="aggregate")
    lines = compare("Example D, four-yard line 1.0x", D, 556000.0, [
        ("by yard {a,ab,ac,ad} {b,bc,bd} {c,cd}", [["yard a", "kab", "kac", "kad"], ["yard b", "kbc", "kbd"], ["yard c", "kcd"]]),
        ("{a,ab,ac} + the six of Figure 4", [["yard a", "kab", "kac"], ["kad", "kbc", "kbd", "kcd", "yard b", "yard c"]]),
        ("commodities | yards", [["kab", "kac", "kad", "kbc", "kbd", "kcd"], ["yard a", "yard b", "yard c"]])])
    lines += [""] + compare("Example B, BJV aggregate linking", B, 17.0, [
        ("by yard {O,k1,k4} {A,k2} {B,k3}", [["yard O", "k1", "k4"], ["yard A", "k2"], ["yard B", "k3"]]),
        ("commodities | yards", [["k1", "k2", "k3", "k4"], ["yard O", "yard A", "yard B"]])])
    open("results/team_admm.txt", "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
