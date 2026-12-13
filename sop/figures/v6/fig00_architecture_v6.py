"""Figure 1 (v6): architecture of branch and second-order pricing, in the layout of the architecture figure
of the compressed traffic assignment paper: numbered boxes, at most two lines each, arrows down, one colour.
Usage: python3 fig00_architecture_v6.py [out.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
import house_style as hs

STEPS = [
    ("1.  Original Problem", False, [
        r"$\mathrm{min}\ \ \Sigma_p\, c_p x_p+f(h)\quad \mathrm{s.t.}\quad Dx=\mathbf{1},\ \ Ex=b_E,\ \ Gx\leq b_G,\ \ h=Hx,\ \ x\in\{0,1\}$",
        "Each subunit chooses one column; integer rows link the subunits"]),
    ("2.  Master LP by Column Generation", False, [
        r"Prices $\mu$ on the linking rows; first-order bound $z$"]),
    ("3.  Step-Size Unit", False, [
        r"$r=Ax+s-b$ is integer:  $r\neq 0\ \Rightarrow\ \|r\|^2\geq 1$"]),
    ("4.  Second-Order Pricing", True, [
        r"$q_\rho(\mu)=\mathrm{min}\ \ c^{\top}x+\mu^{\top}r+\frac{\rho}{2}\,\|r\|^2$  over 0-1 $x$",
        r"$z\leq q_\rho\leq v;\qquad \rho\geq 2(v-z)\ \Rightarrow\ q_\rho=v$"]),
    ("5.  Smart Merge Dynamic Programming", True, [
        "Stage: a subunit;  state: cumulative use of the linking rows",
        "Merged states still bound from below"]),
    ("6.  Incumbent and Certificate", True, [
        r"Penalty $\rho=2(t-z)$, from the incumbent $t$",
        r"A minimizer with $r=0$ is optimal, with a certificate"]),
]

hs.setup()
W = hs.WIDTH
X0, X1 = 0.55, 5.95                 # boxes
TITLE_H, LINE_H, PAD, GAP = 0.23, 0.185, 0.10, 0.30
heights = [PAD * 2 + TITLE_H + LINE_H * len(lines) for _, _, lines in STEPS]
H = sum(heights) + GAP * (len(STEPS) - 1) + 0.36
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
ax.add_patch(Rectangle((0.30, 0.08), W - 0.60, H - 0.16, fill=False, ec=hs.GREY, lw=0.7))

y = H - 0.18
xm = (X0 + X1) / 2
for k, ((title, new, lines), h) in enumerate(zip(STEPS, heights)):
    top, bot = y, y - h
    ax.add_patch(FancyBboxPatch((X0, bot), X1 - X0, h, boxstyle="round,pad=0,rounding_size=0.05",
                                fc="#f0f0f0", ec=hs.INK, lw=0.8, zorder=2))
    col = hs.INK                      # one colour for every box
    ax.text(xm, top - PAD - TITLE_H / 2, title, ha="center", va="center", fontsize=hs.FS, weight="bold",
            color=col, zorder=3)
    for j, s in enumerate(lines):
        ax.text(xm, top - PAD - TITLE_H - LINE_H * (j + 0.5), s, ha="center", va="center", fontsize=hs.FS_SMALL,
                color=col, zorder=3)
    if k < len(STEPS) - 1:
        ax.add_patch(FancyArrowPatch((xm, bot), (xm, bot - GAP), arrowstyle="-|>,head_length=0.3,head_width=0.14",
                                     color=hs.GREY, lw=0.8, mutation_scale=10, shrinkA=0, shrinkB=0, zorder=1))
    y = bot - GAP

out = sys.argv[1] if len(sys.argv) > 1 else "fig00_architecture_v6.png"
fig.savefig(out)
