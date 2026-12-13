"""Figure C (v4, 9 Dec 2026): Example 1 read as Guignard (2003, TOP 11(2)) reads a Lagrangean relaxation.
Three panels on one cost axis; the levels z_LP = 7 and z_IP = 13 run through all three.
(a) Her Figure 1 (p. 158) for Example 1: the nine paths as points (travel time t, cost c); KEEP = the paths, with
    their convex hull Co(X) shaded; RELAX = the time limit t <= 14. The hull meets the limit at 7 (the mixture
    0.8a + 0.2b), the cheapest path inside it is c at 13. The price line at mu = 2 rests on the hull at 7; the
    penalty at rho = 6 bends it into a curve that rests on the paths a and c at 13 and passes over the hull.
(b) Her Figure 5 (p. 175) for Example 1: each path is a line c_p + mu (t_p - 14); L(mu) is the lower envelope,
    top 7 = v(LR) = v(PR) (her Theorem 5.1).
(c) The same construction along rho at mu = 2: each path with its integer slack is a line pc + rho r^2. Over the
    paths the envelope rises to 13 at rho* = 6; over the hull the mixture, r = 0 at cost 7, holds it at 7 for every
    rho (her Section 9.7: the augmented Lagrangean over Co gives v(PR)). Dots: the DP at rho = 3 and rho = 8.
Penalty rho r^2 without 1/2; Guignard writes (1/2) rho |g|^2, so her rho is twice ours.
Usage: python3 figC_guignard_v4.py [out.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import house_style as hs
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
hs.setup()

PATHS = [("1-2-4-6", 3, 18), ("a", 5, 15), ("c", 13, 13), ("1-2-4-5-6", 14, 14), ("b", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
T, ZLP, ZIP, MU, RHO_STAR = 14, 7, 13, 2, 6
COL = {"a": hs.BLUE, "b": hs.INK, "c": hs.RUST}

# ---------- checks: every number the figure shows ----------
pts = np.array([(t, c) for _, c, t in PATHS], float)


def hull(p):
    """Andrew's monotone chain; counter-clockwise hull vertices."""
    p = sorted(map(tuple, p))
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in p:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(up) >= 2 and cross(up[-2], up[-1], q) <= 0: up.pop()
        up.append(q)
    return np.array(lo[:-1] + up[:-1])


H = hull(pts)
# v(PR): least cost over the hull with t <= 14; the lower hull edge a(15,5)-b(10,15) crosses t = 14 at 7
lower = sorted([tuple(v) for v in H if True])
v_pr = min(c1 + (c2 - c1) * (T - t1) / (t2 - t1) for (t1, c1), (t2, c2) in zip(H, np.roll(H, -1, 0))
           if min(t1, t2) <= T <= max(t1, t2) and t1 != t2)
v_pr = min(v_pr, min(c for t, c in H if t <= T))
assert abs(v_pr - ZLP) < 1e-12
assert min(c for _, c, t in PATHS if t <= T) == ZIP                       # v(P): path c
mu = np.linspace(0, 4, 401)
L = np.min([c + mu * (t - T) for _, c, t in PATHS], axis=0)
assert abs(L.max() - ZLP) < 1e-9 and abs(mu[L.argmax()] - MU) < 1e-9     # v(LR) = 7 at mu = 2
choices = [(n, c + MU * r, r) for n, c, t in PATHS for r in range(t - T, t - T + 20)]   # integer slack s >= 0
dp = lambda rho: min((pc + rho * r * r, n, r) for n, pc, r in choices)
rho = np.linspace(0, 10, 401)
Z = np.array([dp(x)[0] for x in rho])
assert np.allclose(Z, np.minimum(ZLP + rho, ZIP))
assert dp(3)[:2] == (10, "a") and dp(8) == (13, "c", 0)
assert max((ZIP - pc) / r ** 2 for _, pc, r in choices if r and pc < ZIP) == RHO_STAR
# over the hull: the mixture 0.8a + 0.2b has t = 14 (r = 0) and cost 7 at every rho
assert (0.8 * 15 + 0.2 * 10, 0.8 * 5 + 0.2 * 15) == (14, 7)
curve = lambda t: np.where(t <= T, ZIP, ZIP - MU * (t - T) - RHO_STAR * (t - T) ** 2)   # level 13 at rho = 6
assert all(c >= float(curve(np.array(t))) - 1e-12 for _, c, t in PATHS)                # rests on the paths
assert float(curve(np.array(15.0))) == 5 and float(curve(np.array(13.0))) == 13            # on a and on c
assert ZIP > ZLP                                                                       # passes over the hull at t = 14

# ---------- figure ----------
fig, axs = plt.subplots(1, 3, figsize=(hs.WIDTH, 2.75), sharey=True,
                        gridspec_kw=dict(width_ratios=[1.2, 1, 1], wspace=0.12))
ax1, ax2, ax3 = axs
YMAX = 20
for ax in axs:
    ax.axhspan(ZLP, ZIP, color=hs.PALE, zorder=0, lw=0)
    for y in (ZLP, ZIP):
        ax.axhline(y, color=hs.GREY, lw=0.5, ls=":", zorder=1)

# (a) KEEP and RELAX
ax1.add_patch(Polygon(H, closed=True, fc="#dce6f2", ec=hs.LIGHT, lw=0.8, zorder=1))
ax1.text(16.5, 10.5, "Co(X)", fontsize=hs.FS_SMALL, color=hs.BLUE, ha="center", va="center")
ax1.axvline(T, color=hs.INK, lw=0.8, ls="--", zorder=2)
ax1.text(T - 0.15, YMAX - 0.4, "t ≤ 14", fontsize=hs.FS_SMALL, ha="right", va="top")
tt = np.linspace(8.6, 16.8, 300)
ax1.plot(tt, ZLP - MU * (tt - T), color=hs.GREY, lw=0.9, zorder=3)                         # price line, mu = 2
tc = np.linspace(7.6, 15.6, 400)
ax1.plot(tc, curve(tc), color=hs.BLUE, lw=1.6, zorder=3)                                   # curve, rho = 6
for n, c, t in PATHS:
    named = n in COL
    ax1.plot(t, c, "o", ms=4.2 if named else 3.2, color=COL.get(n, hs.GREY), zorder=5)
ax1.text(14.75, 4.6, "a", color=hs.BLUE, fontsize=hs.FS, ha="right", va="top")
ax1.text(10.3, 15.4, "b", color=hs.INK, fontsize=hs.FS, ha="left", va="bottom")
ax1.text(16.9, 1.4, "μ = 2", fontsize=hs.FS_TINY, color=hs.GREY, ha="left", va="center")
ax1.text(7.8, 13.35, "ρ = 6", fontsize=hs.FS_TINY, color=hs.BLUE, ha="left", va="bottom")
ax1.text(12.75, 13.35, "c", color=hs.RUST, fontsize=hs.FS, ha="right", va="bottom")
ax1.plot(T, ZLP, "o", ms=4.6, mfc="white", mec=hs.BLUE, mew=1.1, zorder=6)
ax1.text(T - 0.25, ZLP - 0.5, "0.8a + 0.2b", fontsize=hs.FS_TINY, ha="right", va="top")
ax1.set_xlim(7.5, 18.6); ax1.set_xticks([8, 10, 12, 14, 16, 18])
ax1.set_xlabel("travel time t"); ax1.set_ylabel("cost")

# (b) along mu
for n, c, t in PATHS:
    ax2.plot(mu, c + mu * (t - T), color=COL.get(n, hs.LIGHT), lw=0.9 if n in COL else 0.6, zorder=2)
ax2.plot(mu, L, color=hs.BLUE, lw=2.2, zorder=3)
ax2.plot(MU, ZLP, "o", ms=4.6, color=hs.BLUE, zorder=4)
hs.label_on(ax2, (3.55, 8.55), "a", fs=hs.FS, color=hs.BLUE)
hs.label_on(ax2, (1.0, 11.0), "b", fs=hs.FS, color=hs.INK)
hs.label_on(ax2, (2.6, 10.4), "c", fs=hs.FS, color=hs.RUST)
ax2.set_xlim(0, 4); ax2.set_xticks(range(5)); ax2.set_xlabel("price μ")

# (c) along rho, mu = 2
ra = rho[rho <= 7.2]
ax3.plot(ra, ZLP + ra, color=hs.BLUE, lw=0.9, ls="--", zorder=2)                           # a, r = 1
rb = rho[rho <= 0.75]
ax3.plot(rb, ZLP + 16 * rb, color=hs.INK, lw=0.9, zorder=2)                                 # b, no slack, r = -4
ax3.axhline(15, color=hs.INK, lw=0.8, ls=(0, (1, 1.5)), zorder=2)                           # b, slack 4
ax3.axhline(ZIP, color=hs.RUST, lw=0.9, ls="--", zorder=2)                                 # c, slack 1
ax3.plot(rho, np.full_like(rho, ZLP), color=hs.GREY, lw=1.2, ls="-.", zorder=2)           # the mixture, r = 0
ax3.plot(rho, Z, color=hs.BLUE, lw=2.2, zorder=3)
ax3.plot([RHO_STAR, RHO_STAR], [ZLP, ZIP], color=hs.INK, lw=0.6, ls=":", zorder=1)
ax3.text(RHO_STAR, ZLP - 0.6, "ρ* = 6", fontsize=hs.FS_SMALL, ha="center", va="top")
ax3.plot(3, 10, "o", ms=4.2, color=hs.BLUE, zorder=5)
ax3.plot(8, ZIP, "o", ms=4.2, color=hs.RUST, zorder=5)
ax3.text(9.9, ZLP + 0.4, "over Co(X)", fontsize=hs.FS_TINY, color=hs.GREY, ha="right", va="bottom")
ax3.text(1.25, 17.6, "b", color=hs.INK, fontsize=hs.FS, va="center")
ax3.text(9.9, 15.35, "b", color=hs.INK, fontsize=hs.FS, ha="right", va="bottom")
ax3.text(9.9, ZIP + 0.35, "c", color=hs.RUST, fontsize=hs.FS, ha="right", va="bottom")
ax3.text(4.6, 12.1, "a", color=hs.BLUE, fontsize=hs.FS, ha="center", va="bottom")
ax3.set_xlim(0, 10); ax3.set_xticks([0, 2, 4, 6, 8, 10]); ax3.set_xlabel("penalty weight ρ  (μ = 2)")
for y, s in ((ZLP, "$z_{LP}$ = 7"), (ZIP, "$z_{IP}$ = 13")):
    ax3.text(10.25, y, s, fontsize=hs.FS_SMALL, ha="left", va="center", clip_on=False)

ax1.set_ylim(0, YMAX); ax1.set_yticks([0, 5, 10, 15, 20])
for ax, l in zip(axs, "abc"):
    hs.panel(ax, l, x=-0.02)
out = sys.argv[1] if len(sys.argv) > 1 else "figC_guignard_v4.png"
fig.savefig(out)
print("v(PR) = v(LR) =", ZLP, "; v(P) =", ZIP, "; z_AU = min(7 + rho, 13); rho* = 6; over Co(X): 7 ->", out)
