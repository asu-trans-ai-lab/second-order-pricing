"""Figure C (v3, 9 Dec 2026): Bertsekas reading of Way C, tied to the DP.
(a) Along the price mu: each path is a line c_p + mu (t_p - 14); slope = its residual, which can be negative;
    the envelope L(mu) peaks at z_LP = 7 at mu = 2 (a and b tie).
(b) Along the penalty weight rho, at mu = 2: each choice (path, slack) is a line pc + rho r^2, slope r^2 >= 0.
    The envelope z_AU = min(7 + rho, 13). The gap 6 is marked at rho = 0; a's slope is 1, so rho* = 6.
    Two DP probes: at rho = 3 the minimizer is a (r^2 = 1, the slope of the bound there), bound 10, half the gap;
    at rho = 8 it is c (r = 0, slope 0): the certificate.
Penalty written rho r^2, no 1/2, as in Boland and Eberhard (2015), Feizollahi, Ahmed and Sun (2017), Gu, Ahmed and Dey (2020).
Usage: python3 figC_two_axes_v3.py [out.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import house_style as hs
import matplotlib.pyplot as plt
hs.setup()
PATHS = [("1-2-4-6", 3, 18), ("a", 5, 15), ("c", 13, 13), ("1-2-4-5-6", 14, 14), ("b", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
T, ZIP, MU = 14, 13, 2
mu = np.linspace(0, 4, 401)
L = np.min([c + mu * (t - T) for _, c, t in PATHS], axis=0)
assert abs(L.max() - 7) < 1e-9
# choices: path with integer slack s >= 0 (the time limit is an inequality t <= 14), residual r = t - 14 + s
choices = [(n, c + MU * r, r) for n, c, t in PATHS for r in range(t - T, t - T + 20)]


def dp(rho):
    """The minimization that the DP solves, here by enumeration: value and minimizer (name, r)."""
    v, n, r = min((pc + rho * r * r, n, r) for n, pc, r in choices)
    return v, n, r


rho = np.linspace(0, 10, 401)
Z = np.array([dp(x)[0] for x in rho])
assert np.allclose(Z, np.minimum(7 + rho, 13))
assert dp(0)[0] == 7
v3, n3, r3 = dp(3); assert (v3, n3, r3 * r3) == (10, "a", 1)          # slope 1 at rho = 3, half the gap
v8, n8, r8 = dp(8); assert (v8, n8, r8) == (13, "c", 0)                # slope 0 at rho = 8: certificate
rho_min = max((ZIP - pc) / (r * r) for _, pc, r in choices if r != 0 and pc < ZIP)
assert rho_min == 6 and (ZIP - 7) / 1 ** 2 == 6                         # rho_min = rho* = gap / delta^2

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(hs.WIDTH, 2.7))
# (a) along mu
for n, c, t in PATHS:
    if n not in ("a", "b", "c"): continue
    col = hs.BLUE if n == "a" else hs.RUST if n == "c" else hs.INK
    ax1.plot(mu, c + mu * (t - T), color=col, lw=0.9, zorder=2)
ax1.plot(mu, L, color=hs.BLUE, lw=2.4, zorder=3)
ax1.axhline(ZIP, color=hs.RUST, lw=0.8, ls="--", zorder=1)
ax1.plot(2, 7, "o", ms=5, color=hs.BLUE, zorder=4)
ax1.text(3.2, 7.7, "a: slope +1", color=hs.BLUE, fontsize=hs.FS_SMALL, ha="center", va="top")
ax1.text(0.55, 15 - 4 * 0.55 + 0.4, "b: slope −4", color=hs.INK, fontsize=hs.FS_SMALL, ha="left", va="bottom")
ax1.text(3.2, 13 - 3.2 + 0.5, "c: slope −1", color=hs.RUST, fontsize=hs.FS_SMALL, ha="center", va="bottom")
ax1.text(1.95, 5.6, "$z_{LP}$ = 7", color=hs.BLUE, fontsize=hs.FS_SMALL, ha="right", va="top")
ax1.text(3.95, 13.4, "$z_{IP}$ = 13", color=hs.RUST, fontsize=hs.FS_SMALL, ha="right", va="bottom")
ax1.set_xlim(0, 4); ax1.set_ylim(0, 18); ax1.set_xticks(range(5)); ax1.set_yticks([0, 5, 10, 15])
ax1.set_xlabel("price μ"); ax1.set_ylabel("cost")
# (b) along rho at mu = 2
ax2.plot(rho[rho <= 6.5], 7 + rho[rho <= 6.5], color=hs.BLUE, lw=0.9, ls="--", zorder=2)   # a, r = 1
rb = rho[rho <= 0.62]
ax2.plot(rb, 7 + 16 * rb, color=hs.INK, lw=0.9, zorder=2)                                     # b, zero slack, r = -4
ax2.axhline(15, color=hs.INK, lw=0.9, ls=":", zorder=2)                                      # b, slack 4, r = 0
ax2.axhline(13, color=hs.RUST, lw=0.9, ls="--", zorder=2)                                    # c, slack 1, r = 0
ax2.plot(rho, Z, color=hs.BLUE, lw=2.4, zorder=3)
# slope triangle: run rho* = 6 along the base 7, rise = the gap 6 at rho* (a's slope is 1)
ax2.plot([0, 6], [7, 7], color=hs.INK, lw=0.6, ls=":", zorder=1)
ax2.plot([6, 6], [7, 13], color=hs.INK, lw=0.6, ls=":", zorder=1)
ax2.text(3.0, 6.85, "ρ* = 6", fontsize=hs.FS_SMALL, ha="center", va="top")
ax2.text(6.12, 10.0, "gap 6", fontsize=hs.FS_SMALL, ha="left", va="center")
# two DP probes
ax2.plot(3, v3, "o", ms=5, color=hs.BLUE, zorder=5)
ax2.plot(8, v8, "o", ms=5, color=hs.RUST, zorder=5)
ax2.text(2.8, 10.45, "DP at ρ = 3:\na, slope 1", color=hs.BLUE, fontsize=hs.FS_SMALL, ha="right", va="bottom",
         linespacing=1.1)
ax2.text(8.1, 12.55, "DP at ρ = 8:\nc, slope 0", color=hs.RUST, fontsize=hs.FS_SMALL, ha="left", va="top",
         linespacing=1.1)
ax2.text(1.0, 13.3, "c with slack: 13", color=hs.RUST, fontsize=hs.FS_SMALL, ha="left", va="bottom")
ax2.text(9.9, 15.3, "b with slack: 15", color=hs.INK, fontsize=hs.FS_SMALL, ha="right", va="bottom")
ax2.text(0.75, 16.9, "b, no slack: slope +16", color=hs.INK, fontsize=hs.FS_SMALL, ha="left", va="center")
ax2.set_xlim(0, 10); ax2.set_ylim(5, 17.5); ax2.set_yticks([5, 10, 15])
ax2.set_xlabel("penalty weight ρ  (μ = 2)"); ax2.set_ylabel("augmented cost")
for ax, l in ((ax1, "a"), (ax2, "b")):
    hs.panel(ax, l, x=-0.02)
fig.tight_layout()
out = sys.argv[1] if len(sys.argv) > 1 else "figC_two_axes_v3.png"
fig.savefig(out); print("z_AU = min(7 + rho, 13); DP at rho=3 -> a, 10; at rho=8 -> c, 13; rho* = rho_min = 6 ->", out)
