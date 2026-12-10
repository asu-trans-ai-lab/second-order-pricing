"""Figure A (v3, 9 Dec 2026: penalty written rho r^2, no 1/2; the lift is at rho = 0, 2, 5, 6)
Figure A (v2) for the derivation doc, Way A: Example 1 along the price.
(a) Price alone: each of the nine paths is a line c_p + mu (t_p - 14); the bound L(mu) is their lower envelope,
    highest at mu = 2 where path a (one minute late) and path b (four minutes early) meet at 7; z_IP = 13.
(b) The gap in two parts (V6, eq. 2.5): for the optimal path c with slack s* = 1, z_IP - L(mu) = mu s* (price of the
    room left) + [c_c + mu (t_c - 14) - L(mu)] (distance from the cheapest path); never below 6, at mu = 2.
(c) Add the penalty at the same price mu = 2: z_AU(rho, 2) = 7, 9, 12, 13 at rho = 0, 4, 10, 12 (integer slack).
v2 (9 Dec 2026): panel (b) added; the old (b) is now (c).
Usage: python3 figA_price_axis_v1.py [out.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import house_style as hs
import matplotlib.pyplot as plt
hs.setup()
PATHS = [("1-2-4-6", 3, 18), ("a", 5, 15), ("c", 13, 13), ("1-2-4-5-6", 14, 14), ("b", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
T, ZIP = 14, 13
mu = np.linspace(0, 4, 401)
L = np.min([c + mu * (t - T) for _, c, t in PATHS], axis=0)
k = int(np.argmax(L)); assert abs(mu[k] - 2) < 1e-9 and abs(L[k] - 7) < 1e-9
def zau(rho, m):   # augmented bound with integer slack s >= 0, penalty rho r^2
    return min(c + m * r + rho * r * r for _, c, t in PATHS for r in range(t - T, t - T + 20))
lift = [(rho, zau(rho, 2)) for rho in (0, 2, 5, 6)]
assert [z for _, z in lift] == [7, 9, 12, 13]
best = {(2, 2): zau(2, 2), (2, 4): zau(2, 4), (5, 2): zau(5, 2), (5, 3): zau(5, 3)}
assert best == {(2, 2): 9, (2, 4): 11, (5, 2): 12, (5, 3): 13}   # with the penalty on, a higher price gives more
fig, (ax1, axg, ax2) = plt.subplots(1, 3, figsize=(hs.WIDTH, 2.6), gridspec_kw=dict(width_ratios=[1, 1, 1]))
axes = (ax1, ax2)
room = mu * 1.0                       # price of the room left: path c has s* = 1
dist = (13 + mu * (13 - T)) - L       # distance of c from the cheapest path at mu
assert np.allclose(room + dist, ZIP - L) and abs((ZIP - L).min() - 6) < 1e-9 and abs(mu[int(np.argmin(ZIP - L))] - 2) < 1e-9
assert [round(float(x), 6) for x in (ZIP - L)[::100]] == [10, 7, 6, 10, 14]
W = dict(fc="white", ec="none", pad=0.6)
for i, ax in enumerate(axes):
    for n, c, t in PATHS:
        if i == 1 and n not in ("a", "b", "c"): continue
        col = hs.BLUE if n == "a" else hs.RUST if n == "c" else hs.INK if n == "b" else hs.LIGHT
        ax.plot(mu, c + mu * (t - T), color=col, lw=0.9 if n in ("a", "b", "c") else 0.6, zorder=2,
                alpha=0.35 if i == 1 else 1)
    ax.axhline(ZIP, color=hs.RUST, lw=0.8, ls="--", zorder=1)
    ax.set_xlim(0, 4); ax.set_ylim(0, 18); ax.set_xticks(range(5)); ax.set_yticks([0, 5, 10, 15]); ax.set_xlabel("price μ")
ax1.plot(mu, L, color=hs.BLUE, lw=2.4, zorder=3)
ax1.plot(2, 7, "o", ms=5, color=hs.BLUE, zorder=4)
ax1.annotate("", xy=(2.08, 7.15), xytext=(2.08, 12.85), arrowprops=dict(arrowstyle="<->", lw=0.8, color=hs.INK))
ax1.text(2.18, 10, "gap 6", fontsize=hs.FS_SMALL, va="center")
ax1.text(2, 5.2, "L(2) = 7", color=hs.BLUE, fontsize=hs.FS_SMALL, ha="center", va="top")
ax1.text(0.55, 3.3, "L(μ)", color=hs.BLUE, fontsize=hs.FS_SMALL, va="top")
ax1.text(3.2, 5 + 3.2 - 0.45, "a", color=hs.BLUE, fontsize=hs.FS, weight="bold", ha="center", va="top")
ax1.text(0.12, 15 - 4 * 0.12 + 0.4, "b", color=hs.INK, fontsize=hs.FS, weight="bold", va="bottom")
ax1.text(3.2, 13 - 3.2 + 0.45, "c", color=hs.RUST, fontsize=hs.FS, weight="bold", ha="center", va="bottom")
ax1.set_ylabel("cost")
ax1.text(3.95, 12.6, "$z_{IP}$ = 13", color=hs.RUST, fontsize=hs.FS_SMALL, ha="right", va="top")
ax2.plot(mu, L, color=hs.BLUE, lw=1.2, alpha=0.45, zorder=3)
for rho, z in lift:
    ax2.plot(2, z, "o", ms=5, color=hs.BLUE, zorder=4)
    dy = {0: -0.9, 2: 0, 5: -0.45, 6: 0.55}[rho]
    ax2.text(2.14, z + dy, f"ρ = {rho}: {z:g}", fontsize=hs.FS_SMALL, va="center", bbox=W, zorder=5)
ax2.annotate("", xy=(1.86, 12.8), xytext=(1.86, 7.2), arrowprops=dict(arrowstyle="->", lw=1.1, color=hs.BLUE))
ax2.text(1.0, 16.6, "same price μ = 2,\nrising penalty ρ", fontsize=hs.FS_SMALL, ha="center", va="center", color=hs.BLUE)
axg.fill_between(mu, 0, room, color=hs.BLUE, alpha=0.22, lw=0)
axg.fill_between(mu, room, room + dist, color=hs.RUST, alpha=0.18, lw=0)
axg.plot(mu, room, color=hs.BLUE, lw=0.9)
axg.plot(mu, room + dist, color=hs.INK, lw=1.2)
axg.plot(2, 6, "o", ms=5, color=hs.INK, zorder=4)
axg.text(2, 5.3, "6", fontsize=hs.FS_SMALL, ha="center", va="top")
axg.text(3.0, 1.1, "room price μ s*", fontsize=hs.FS_TINY, color=hs.BLUE, ha="center", va="center")
axg.text(3.1, 6.3, "distance from\nthe cheapest path", fontsize=hs.FS_TINY, color=hs.RUST, ha="center", va="center")
axg.text(0.15, 15.6, "$z_{IP}$ − L(μ), never below 6", fontsize=hs.FS_SMALL, ha="left", va="center")
axg.set_xlim(0, 4); axg.set_ylim(0, 18); axg.set_xticks(range(5)); axg.set_yticks([0, 5, 10, 15])
axg.set_xlabel("price μ"); axg.set_ylabel("gap")
for ax, l in ((ax1, "a"), (axg, "b"), (ax2, "c")):
    hs.panel(ax, l, x=-0.02)
fig.tight_layout()
out = sys.argv[1] if len(sys.argv) > 1 else "figA_price_axis_v3.png"
fig.savefig(out)
print("L max", L[k], "at mu", mu[k], "lift", lift, "z_AU at (rho, mu):", best, "->", out)
