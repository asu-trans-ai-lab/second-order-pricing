"""Figure 9 (v6): the derivation of this paper, step by step. Grey edge: the step the exact-penalty line supplies
(Boland and Eberhard 2015; Gu et al. 2020). Blue edge: the five places, A to E, where this paper goes further.
Usage: python3 fig09_derivation_v6.py [out.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import house_style as hs
hs.setup()
STEPS = [  # (tag, title, body, ours)
    ("A", "Start at the master's LP prices", r"$L(\mu^*) = z$, the root bound of branch-and-price (Proposition 2)", True),
    ("", "Add the square of the miss on the linking rows",
     r"$q_\rho(\mu) = \min\ c'x + \mu'r + (\rho/2)\|r\|^2$; a large enough $\rho$ closes the gap of a pure integer program" "\n" "(Boland and Eberhard 2015; Gu et al. 2020)", False),
    ("B", "On 0-1 columns x² = x: column costs plus a pair matrix K",
     "the joint minimum is a quadratic semi-assignment over the subunits,\ncomputed exactly on the cumulative service state, with no mixed-integer solver", True),
    ("C", "A minimizer with r = 0 is optimal", "a certificate at the root, and a test to prune or certify at a node (Section 2.5)", True),
    ("D", "The threshold and the smallest penalty",
     r"every miss has $\|r\|^2 \geq 1$, so $\rho^* = 2(v - z)$ suffices; $\rho_v = \max\ 2(v - pc)/\|r\|^2$ is the smallest" "\n" "that closes the gap (Lemma 1)", True),
    ("E", "Below the threshold, a floor", r"$q_\rho$ is concave in $\rho$, so a penalty $\rho$ closes at least $\rho/\rho^*$ of the gap (Lemma 2)", True),
]
H, GAP = 0.98, 0.28
n = len(STEPS); top = n * (H + GAP)
fig, ax = plt.subplots(figsize=(hs.WIDTH, 4.9)); ax.set_xlim(0, 10); ax.set_ylim(0, top); ax.axis("off")
y = top - H / 2 - 0.05
for i, (tag, title, body, ours) in enumerate(STEPS):
    ax.add_patch(FancyBboxPatch((0.7, y - H / 2), 9.25, H, boxstyle="round,pad=0.0,rounding_size=0.06",
                                ec=hs.BLUE if ours else hs.GREY, fc="white", lw=1.2 if ours else 0.8))
    ax.text(0.9, y + H / 2 - 0.1, title, fontsize=hs.FS, weight="bold", va="top")
    ax.text(0.9, y + H / 2 - 0.40, body, fontsize=hs.FS_SMALL, va="top", linespacing=1.15)
    if tag:
        ax.text(0.35, y, tag, ha="center", va="center", fontsize=hs.FS + 1, weight="bold", color=hs.BLUE)
    if i < n - 1:
        hs.down(ax, (5.3, y - H / 2), (5.3, y - H / 2 - GAP), color=hs.GREY)
    y -= H + GAP
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig09_derivation_v6.png")
print("Figure 9 drawn")
