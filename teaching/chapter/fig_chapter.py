"""The three figures drawn for the teaching chapter (the others are the paper's own figures of Example 1).

  figs/ch_lines.png      the Lagrangian function of the TCSPP, nine lines in mu = -pi7 (book Figures 6.9 and 6.10)
  figs/ch_threshold.png  the threshold rho*(mu) of Proposition 2 and the least penalty that reaches z_IP
  figs/ch_tree.png       the book's branch-and-bound tree of Example 7.1 beside the root with the augmented bound

Bound colours as in the paper: z_IP rust dashed, z_LP and z_LR(mu) grey dash-dot, z_AU blue solid.
Data: tcspp_numbers.json and the paths of tcspp.py.   Run: python3 -I fig_chapter.py
"""
import json
import os
import sys
from fractions import Fraction as F

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "sop", "figures"))
sys.path.insert(0, HERE)
import house_style as hs   # noqa: E402
import tcspp               # noqa: E402

D = json.load(open(os.path.join(HERE, "tcspp_numbers.json")))
OUT = os.path.join(HERE, "figs")
os.makedirs(OUT, exist_ok=True)
DASH_IP, DASH_LR = (0, (5, 2)), (0, (6, 2, 1, 2))


NUDGE = {"1246": 1.0, "13456": -1.0, "13256": 0.9, "1356": -0.9}   # label offsets where two lines end close


def lines():
    fig, ax = plt.subplots(figsize=(4.9, 3.4))
    mus = [i / 100 for i in range(0, 501)]
    for p, (c, t) in tcspp.P.items():
        ys = [c + m * (t - 14) for m in mus]
        ax.plot(mus, ys, color=hs.LIGHT, lw=0.9, zorder=1)
        yend = c + 5 * (t - 14) + NUDGE.get(p, 0)
        name = p + (f" ({tcspp.NICK[p]})" if p in tcspp.NICK else "")
        if -12 <= yend <= 31:
            ax.text(5.06, yend, name, fontsize=hs.FS_TINY, va="center", color=hs.INK)
    env = [min(c + m * (t - 14) for c, t in tcspp.P.values()) for m in mus]
    ax.plot(mus, env, color=hs.GREY, lw=2.0, ls=DASH_LR, zorder=3)
    ax.axhline(13, color=hs.RUST, lw=1.2, ls=DASH_IP, zorder=2)
    ax.axhline(15, color=hs.INK, lw=0.8, ls=(0, (1, 2)), zorder=2)
    box = dict(boxstyle="square,pad=0.08", fc="white", ec="none")
    ax.text(0.05, 12.4, r"$z_{IP}=13$ (13246)", color=hs.RUST, fontsize=hs.FS_SMALL, va="top", bbox=box, zorder=6)
    ax.text(0.05, 15.6, r"incumbent $UB=15$ (13256)", color=hs.INK, fontsize=hs.FS_SMALL, va="bottom", bbox=box,
            zorder=6)
    for m, v, lab, dx, dy in [(F(2, 3), F(17, 3), r"$(2/3,\,17/3)$", -0.15, -2.6), (2, 7, r"$(2,\,7)$", 0.12, -2.9),
                              (4.5, -3, r"$(4.5,\,-3)$", -0.9, -3.0)]:
        ax.plot([float(m)], [float(v)], "o", ms=5, mfc="white" if m == 2 else hs.INK, mec=hs.INK, zorder=5)
        ax.text(float(m) + dx, float(v) + dy, lab, fontsize=hs.FS_SMALL)
    ax.text(1.32, 3.9, r"$z_{LR}(\mu)$", color=hs.GREY, fontsize=hs.FS)
    ax.set_xlim(0, 5)
    ax.set_ylim(-12, 31)
    ax.set_xlabel(r"price $\mu=-\pi_7$ on a time unit over the limit")
    ax.set_ylabel(r"$c_p+\mu\,(t_p-14)$")
    fig.savefig(os.path.join(OUT, "ch_lines.png"))
    plt.close(fig)


def limits():
    """LP bound z_LP(T) (lower convex hull of the paths' (time, cost)) and integer optimum z_IP(T) against the limit T."""
    pts = list(tcspp.P.values())
    def lp(T):
        best = min((c for c, t in pts if t <= T), default=None)
        for ca, ta in pts:
            for cb, tb in pts:
                if ta < T < tb:
                    w = (tb - T) / (tb - ta)
                    v = w * ca + (1 - w) * cb
                    best = v if best is None else min(best, v)
        return best
    ip = lambda T: min(c for c, t in pts if t <= T)
    Ts = [8 + i / 100 for i in range(0, 1101)]
    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    for p, (c, t) in tcspp.P.items():
        ax.plot([t], [c], "o", ms=4.5, color=hs.LIGHT if p not in tcspp.NICK else hs.GREY, zorder=3)
        dx, dy, ha = {"13456": (0.15, 0.6, "left"), "12456": (0.15, 0.4, "left"), "132456": (0.05, 1.0, "left"),
                      "1356": (-0.35, 1.0, "left"), "13246": (-0.15, -1.6, "right")}.get(p, (0.18, 0.5, "left"))
        ax.text(t + dx, c + dy, p, fontsize=hs.FS_TINY, color=hs.GREY, ha=ha)
    ax.step(Ts, [ip(T) for T in Ts], where="post", color=hs.RUST, lw=1.3, ls=DASH_IP, zorder=2)
    ax.plot(Ts, [lp(T) for T in Ts], color=hs.GREY, lw=2.0, ls=DASH_LR, zorder=2)
    for T in (10, 14):
        ax.axvline(T, color=hs.INK, lw=0.7, ls=(0, (1, 2)), zorder=1)
        ax.text(T + 0.12, 30.6, f"limit {T}", ha="left", va="top", fontsize=hs.FS_SMALL)
    ax.plot([10], [15], "o", ms=7, mfc="none", mec=hs.BLUE, mew=1.6, zorder=5)
    ax.annotate("", xy=(14, 13), xytext=(14, 7.4), arrowprops=dict(arrowstyle="<->", color=hs.INK, lw=0.8))
    ax.text(14.2, 10, "gap 6", fontsize=hs.FS_SMALL, va="center")
    ax.text(16.2, 6.6, r"$z_{LP}(T)$", color=hs.GREY, fontsize=hs.FS)
    ax.text(16.2, 13.0, r"$z_{IP}(T)$", color=hs.RUST, fontsize=hs.FS)
    ax.set_xlim(7.6, 19.2)
    ax.set_ylim(0, 31)
    ax.set_xlabel(r"time $t_p$ of a path; limit $T$")
    ax.set_ylabel("cost")
    fig.savefig(os.path.join(OUT, "ch_limits.png"))
    plt.close(fig)


def threshold():
    th = D["threshold"]
    fig, ax = plt.subplots(figsize=(4.4, 2.9))
    mu = [x["mu"] for x in th]
    ax.plot(mu, [x["rho_star"] for x in th], color=hs.INK, lw=1.2, ls=(0, (4, 2)), marker="s", ms=4, mfc="white",
            label=r"$\rho^*(\mu)=(z_{IP}-z_{LR}(\mu))/\delta^2$")
    ax.plot(mu, [x["rho_exact"] for x in th], color=hs.BLUE, lw=2.0, marker="o", ms=4,
            label=r"least $\rho$ with $z_{AU}(\rho,\mu)=13$")
    ax.axvline(2, color=hs.GREY, lw=0.8, ls=(0, (1, 2)))
    ax.text(2.06, 13.2, "LP price", color=hs.GREY, fontsize=hs.FS_SMALL)
    ax.set_xlabel(r"price $\mu$")
    ax.set_ylabel(r"penalty $\rho$")
    ax.set_ylim(0, 15)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=1)
    fig.savefig(os.path.join(OUT, "ch_threshold.png"))
    plt.close(fig)


def tree():
    fig, axs = plt.subplots(1, 2, figsize=(6.5, 2.5), gridspec_kw={"width_ratios": [1.65, 1]})

    def node(ax, x, y, title, body, emph=False, w=1.75, h=0.62):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.05",
                                    fc="white", ec=hs.BLUE if emph else hs.INK, lw=1.8 if emph else 0.8, zorder=3))
        ax.text(x, y + 0.11, title, ha="center", va="center", fontsize=hs.FS, weight="bold", zorder=4)
        ax.text(x, y - 0.14, body, ha="center", va="center", fontsize=hs.FS_SMALL, zorder=4)

    def edge(ax, a, b, lab, side):
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=hs.INK, lw=0.8), zorder=2)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        ax.text(mx + (-0.14 if side == "l" else 0.2), my, lab, ha="right" if side == "l" else "left",
                va="center", fontsize=hs.FS_TINY)

    ax = axs[0]
    P0, P1, P2, P3, P4 = (2.2, 2.6), (0.9, 1.45), (3.5, 1.45), (2.4, 0.3), (4.6, 0.3)
    node(ax, *P0, "BB0", r"$z_{LP}=7$")
    node(ax, *P1, "BB1", "integer, cost 14")
    node(ax, *P2, "BB2", r"$z_{LP}=9$")
    node(ax, *P3, "BB3", "integer, cost 13")
    node(ax, *P4, "BB4", "infeasible")
    edge(ax, (P0[0] - 0.3, P0[1] - 0.31), (P1[0] + 0.2, P1[1] + 0.31), r"$x_{13}+x_{32}=0$", "l")
    edge(ax, (P0[0] + 0.3, P0[1] - 0.31), (P2[0] - 0.2, P2[1] + 0.31), r"$x_{13}+x_{32}\geq 1$", "r")
    edge(ax, (P2[0] - 0.3, P2[1] - 0.31), (P3[0] + 0.2, P3[1] + 0.31), r"$x_{12}=0$", "l")
    edge(ax, (P2[0] + 0.3, P2[1] - 0.31), (P4[0] - 0.2, P4[1] + 0.31), r"$x_{12}=1$", "r")
    ax.set_xlim(-0.1, 5.5); ax.set_ylim(-0.2, 3.1); ax.axis("off")
    hs.panel(ax, "a", x=0.0, y=0.97)

    ax = axs[1]
    node(ax, 1.5, 1.9, "BB0", r"$z_{LP}=7$", w=2.3)
    node(ax, 1.5, 0.75, r"BB0, $\rho=8.08$", r"$z_{AU}=13$: 13246, $r=0$", emph=True, w=2.3)
    ax.annotate("", xy=(1.5, 1.07), xytext=(1.5, 1.58), arrowprops=dict(arrowstyle="-|>", color=hs.BLUE, lw=1.0))
    ax.text(1.62, 1.33, r"same node, $\mu=2$", fontsize=hs.FS_TINY, va="center")
    ax.set_xlim(0, 3.0); ax.set_ylim(-0.2, 3.1); ax.axis("off")
    hs.panel(ax, "b", x=0.0, y=0.97)
    fig.savefig(os.path.join(OUT, "ch_tree.png"))
    plt.close(fig)


if __name__ == "__main__":
    hs.setup()
    lines()
    limits()
    threshold()
    tree()
    print("wrote", ", ".join(sorted(f for f in os.listdir(OUT) if f.startswith("ch_"))))
