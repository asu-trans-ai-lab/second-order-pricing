"""Figure C (v2, 9 Dec 2026): penalty written rho r^2, no 1/2; slopes r^2; rho* = gap / delta^2 = 6.
Figure C (v1) for the derivation doc: Figure A read again along rho.
(a) Along the price mu: each path is a line c_p + mu (t_p - 14), slope = its residual, which can be negative;
    path b (four minutes early) falls with slope -4, so the envelope turns down and peaks at 7.
(b) Along the penalty weight rho, at mu = 2: each choice (path, slack) is a line pc + (rho/2) r^2, slope r^2/2 >= 0.
    Path b at zero slack rises with slope 8 = (-4)^2/2; with its four spare minutes as slack it is flat at 15;
    path c with its spare minute is flat at 13; path a rises with slope 1/2. The envelope only rises: min(7 + rho/2, 13).
Usage: python3 figC_two_axes_v1.py [out.png]"""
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
rho = np.linspace(0, 10, 401)
choices = [(n, c + MU * r, r) for n, c, t in PATHS for r in range(t - T, t - T + 20)]   # r = t - 14 + s, s >= 0
Z = np.min([pc + rho * r * r for _, pc, r in choices], axis=0)
assert np.allclose(Z, np.minimum(7 + rho, 13))
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(hs.WIDTH, 2.7))
# (a) along mu: a, b, c only, with their signed slopes
for n, c, t in PATHS:
    if n not in ("a", "b", "c"): continue
    col = hs.BLUE if n == "a" else hs.RUST if n == "c" else hs.INK
    ax1.plot(mu, c + mu * (t - T), color=col, lw=0.9, zorder=2)
ax1.plot(mu, L, color=hs.BLUE, lw=2.4, zorder=3)
ax1.axhline(ZIP, color=hs.RUST, lw=0.8, ls="--", zorder=1)
ax1.plot(2, 7, "o", ms=5, color=hs.BLUE, zorder=4)
ax1.text(3.2, 8.2 - 0.5, "a: slope +1", color=hs.BLUE, fontsize=hs.FS_SMALL, ha="center", va="top")
ax1.text(0.55, 15 - 4 * 0.55 + 0.4, "b: slope −4", color=hs.INK, fontsize=hs.FS_SMALL, ha="left", va="bottom")
ax1.text(3.2, 13 - 3.2 + 0.5, "c: slope −1", color=hs.RUST, fontsize=hs.FS_SMALL, ha="center", va="bottom")
ax1.text(1.25, 4.0, "turns down at 7", color=hs.BLUE, fontsize=hs.FS_SMALL, ha="center", va="top")
ax1.text(3.95, 13.4, "$z_{IP}$ = 13", color=hs.RUST, fontsize=hs.FS_SMALL, ha="right", va="bottom")
ax1.set_xlim(0, 4); ax1.set_ylim(0, 18); ax1.set_xticks(range(5)); ax1.set_yticks([0, 5, 10, 15])
ax1.set_xlabel("price μ"); ax1.set_ylabel("cost")
# (b) along rho at mu = 2
ax2.plot(rho[rho <= 6.75], 7 + rho[rho <= 6.75], color=hs.BLUE, lw=0.9, ls="--", zorder=2)   # a, r = 1
rb = rho[rho <= 0.62]
ax2.plot(rb, 7 + 16 * rb, color=hs.INK, lw=0.9, zorder=2)                             # b, zero slack, r = -4
ax2.axhline(15, color=hs.INK, lw=0.9, ls=":", zorder=2)                              # b, slack 4, r = 0
ax2.axhline(13, color=hs.RUST, lw=0.9, ls="--", zorder=2)                            # c, slack 1, r = 0
ax2.plot(rho, Z, color=hs.BLUE, lw=2.4, zorder=3)
ax2.axvline(6, color=hs.INK, lw=0.6, ls=":", zorder=1)
ax2.text(0.8, 16.9, "b, no slack: slope +16", color=hs.INK, fontsize=hs.FS_SMALL, ha="left", va="center")
ax2.text(9.9, 14.7, "b with slack: flat, 15", color=hs.INK, fontsize=hs.FS_SMALL, ha="right", va="top")
ax2.text(9.9, 12.7, "c with slack: flat, 13", color=hs.RUST, fontsize=hs.FS_SMALL, ha="right", va="top")
ax2.text(2.6, 8.6, "a: slope +1", color=hs.BLUE, fontsize=hs.FS_SMALL, ha="left", va="top")
ax2.text(6.15, 5.6, "ρ* = gap ÷ slope\n= 6 ÷ 1 = 6", fontsize=hs.FS_SMALL, ha="left", va="bottom")
ax2.text(3.0, 11.3, "only rises", color=hs.BLUE, fontsize=hs.FS_SMALL, ha="center", va="bottom", rotation=0)
ax2.set_xlim(0, 10); ax2.set_ylim(5, 17.5); ax2.set_yticks([5, 10, 15])
ax2.set_xlabel("penalty weight ρ  (μ = 2)"); ax2.set_ylabel("augmented cost")
for ax, l in ((ax1, "a"), (ax2, "b")):
    hs.panel(ax, l, x=-0.02)
fig.tight_layout()
out = sys.argv[1] if len(sys.argv) > 1 else "figC_two_axes_v1.png"
fig.savefig(out); print("envelope along rho = min(7 + rho, 13) checked ->", out)
