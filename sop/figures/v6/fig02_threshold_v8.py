"""Figure 2 (v3): the threshold on Example 1, price fixed at 2.
(a) each path at (minutes late r, priced cost c + 2r): no 0-1 path misses by less than 1 (Step 1), none below L = 7 (Step 2);
(b) each path's worth c + 2r + (rho/2) r^2 against rho; the bound is the lower envelope min(7 + rho/2, 13), threshold rho* = 12 (Step 3).
Version 6: house style (house_style.py).
Version 7 (9 Dec 2026): (b) also carries the three gap measures of Section 4.1 at rho = 6, taken over from the
old Figure 8(a): original gap 46.2%, gap closed 50%, gap left 23.1% (checked below).
Usage: python3 fig02_threshold_v7.py [out.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import house_style as hs
import matplotlib.pyplot as plt
hs.setup()
PATHS = [("1-2-4-6", 3, 18), ("a", 5, 15), ("c", 13, 13), ("1-2-4-5-6", 14, 14), ("b", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
MU, T = 2, 14
rows = [(n, max(t - T, 0), c + MU * max(t - T, 0)) for n, c, t in PATHS]
L = min(pc for _, _, pc in rows); v = min(pc for _, r, pc in rows if r == 0); rho_star = 2 * (v - L)
BLUE, ORANGE, GREY = hs.BLUE, hs.RUST, hs.GREY
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(hs.WIDTH, 2.8), gridspec_kw=dict(width_ratios=[1, 1.35]))
ax1.axvspan(0.06, 0.94, color="#ececec", lw=0, zorder=0)
ax1.text(0.5, 19.5, "no 0-1 path\nmisses by\nless than 1", ha="center", va="center", fontsize=8, color=hs.GREY)
ax1.axhline(L, color=BLUE, lw=0.9, ls=":")
ax1.text(4.45, L - 1.3, "L = 7", color=BLUE, ha="right", va="top", fontsize=8)
for n, r, pc in rows:
    col = BLUE if n == "a" else ORANGE if n == "c" else GREY
    ax1.plot(r, pc, "o", ms=5, color=col, zorder=3)
    if n in ("a", "b", "c"):
        ax1.text(r + 0.15, pc, n, color=col, va="center", fontsize=9, fontweight="bold")
ax1.plot(0, 7, "o", ms=6, mfc="white", mec="k", zorder=4)
ax1.annotate("LP: 0.8 a + 0.2 b", xy=(0, 7), xytext=(1.2, 10.5), fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.6))
ax1.set_xlim(-0.4, 4.6); ax1.set_ylim(3, 29); ax1.set_xticks(range(5))
ax1.set_xlabel("minutes late, r"); ax1.set_ylabel("priced cost c + 2r")
rho = np.linspace(0, 20, 401)
q = np.min([pc + rho / 2 * r * r for _, r, pc in rows], axis=0)
assert np.allclose(q, np.minimum(L + rho / 2, v))
for n, r, pc in rows:
    if n not in ("a", "c", "b", "1-2-4-5-6"): continue
    rr = rho[rho <= 18.5] if n == "a" else rho
    ax2.plot(rr, pc + rr / 2 * r * r, color=BLUE if n == "a" else ORANGE if n == "c" else GREY,
             lw=0.9 if n in ("a", "c") else 0.7, ls="--" if n in ("a", "c") else "-")
ax2.plot(rho, q, color=BLUE, lw=2.4, zorder=3)
ax2.axvline(rho_star, color="k", lw=0.7, ls=":")
# the three gap measures at rho = 6 (Section 4.1): q = 10
M = 6.0; qM = min(L + M / 2, v)
assert qM == 10 and round(100 * (v - L) / v, 1) == 46.2 and round(100 * (qM - L) / (v - L)) == 50 and round(100 * (v - qM) / v, 1) == 23.1
ax2.plot([0.5, 0.5], [L, v], color=hs.INK, lw=1.6)
ax2.text(0.9, 12.4, "original gap\n46.2%", va="top", fontsize=8)
ax2.plot([M, M], [L, qM], color=BLUE, lw=1.6); ax2.plot([M, M], [qM, v], color=ORANGE, lw=1.6)
ax2.text(M + 0.4, 7.15, "gap closed 50%", color=BLUE, fontsize=8, va="bottom")
ax2.text(M, v + 0.25, "gap left 23.1%", color=ORANGE, fontsize=8, ha="center", va="bottom")
ax2.text(rho_star + 0.3, 6.0, "threshold\nρ* = 2($z_{IP}$ − L) = 12", fontsize=8, va="bottom")
ax2.text(7.0, 10.1, "a: 7 + (ρ/2)·1²", color=BLUE, fontsize=8, va="top")
ax2.text(19.8, v - 0.25, "c: $z_{IP}$ = 13", color=ORANGE, fontsize=8, ha="right", va="top")
ax2.text(1.3, 15.75, "b and 1-2-4-5-6, on time", color=GREY, fontsize=8, ha="left", va="center")
ax2.set_xlim(0, 20); ax2.set_ylim(5, 16.6)
ax2.set_xlabel("penalty ρ"); ax2.set_ylabel("worth at ρ")
for ax, l, dx in ((ax1, "a", -0.27), (ax2, "b", -0.14)):
    hs.panel(ax, l, x=dx)
fig.tight_layout()
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig02_threshold_v8.png")
print("L =", L, " v =", v, " rho* =", rho_star)
