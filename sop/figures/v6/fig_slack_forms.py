"""Working figure (not in the paper): Example 1 at the LP price 2 under three charges of the time row.
(a) the charge against minutes late u at rho = 12; (b) the bound against rho, with the positive-part bound also
maximized over the price. Values from experiments/slack_forms.py. Usage: python3 fig_slack_forms.py [out.png]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, "experiments"))
import numpy as np, matplotlib.pyplot as plt
import house_style as hs, slack_forms as S
hs.setup()
MU, RHO = 2, 12
fig, (a, b) = plt.subplots(1, 2, figsize=(hs.WIDTH, 2.6), gridspec_kw={"width_ratios": [1, 1.25]})
us = list(range(-6, 3))
for name, col, mk, ls in (("positive part", hs.RUST, "s", "-"), ("continuous slack", hs.GREY, "^", "--"),
                          ("integer slack", hs.BLUE, "o", "-")):
    a.plot(us, [S.FORMS[name](u, MU, RHO) for u in us], ls=ls, marker=mk, color=col, ms=4, lw=1.1, label=name)
a.axhline(0, color=hs.INK, lw=0.5); a.axvline(0, color=hs.INK, lw=0.5)
a.set_ylim(-13, 22); a.set_xlabel("minutes late, u"); a.set_ylabel("charge on the time row")
a.text(-5.9, -1.9, "room earns μ per minute", color=hs.RUST, fontsize=7.5, va="center")
a.text(-5.9, 2.2, "room earns nothing", color=hs.BLUE, fontsize=7.5)
a.set_title("(a) μ = 2, ρ = 12", loc="left")
a.legend(loc="upper left", fontsize=7, handlelength=2.2)
rr = np.linspace(0, 24, 241)
lam = np.linspace(0, 6, 6001)
best = [max(S.bound("positive part", l, r) for l in lam[::10]) for r in rr]
b.plot(rr, [S.bound("positive part", MU, r) for r in rr], color=hs.RUST, lw=1.4, label="positive part, μ = 2")
b.plot(rr, [S.bound("continuous slack", MU, r) for r in rr], color=hs.GREY, lw=1.2, ls="--", label="continuous slack, μ = 2")
b.plot(rr, [S.bound("integer slack", MU, r) for r in rr], color=hs.BLUE, lw=1.8, label="integer slack, μ = 2")
b.plot(rr, best, color=hs.RUST, lw=1.0, ls=":", label="positive part, best μ")
b.axhline(13, color=hs.INK, lw=0.6); b.axhline(7, color=hs.INK, lw=0.6, ls=":")
b.text(24, 13.15, "v = 13", ha="right", va="bottom", fontsize=7.5); b.text(24, 6.85, "z = 7", ha="right", va="top", fontsize=7.5)
for x, lab in ((12, "12"), (16, "16")):
    b.axvline(x, color=hs.LIGHT, lw=0.6, zorder=0)
b.set_xticks([0, 4, 8, 12, 16, 20, 24]); b.set_ylim(6, 14.2); b.set_xlabel("penalty ρ"); b.set_ylabel("bound")
b.set_title("(b) the bound against ρ", loc="left")
b.legend(loc="center right", fontsize=7, handlelength=2.2, bbox_to_anchor=(1.0, 0.42))
assert abs(best[120] - 11.8) < 0.02 and abs(best[160] - 13) < 1e-9 and abs(best[159] - 13) > 1e-3
fig.tight_layout(w_pad=1.5)
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig_slack_forms.png")
print("positive part, best mu: rho 12 ->", round(best[120], 3), "; first rho with 13:", rr[next(i for i, x in enumerate(best) if x > 13 - 1e-9)])
