"""Chapter 3's figures of the running example (three yards, nine paths), from bjv_numbers.json.

ch3_three_plans.png  the network three times: the LP plan with rows summed, the cheapest plan with one unit of
                     residual, the best plan
ch3_lines.png        the augmented bound as the penalty grows: one line per sum of squared residuals
Run after bjv_trace.py:  python3 -I teaching/chapter/fig_chapter3.py
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "sop", "figures"))
import house_style as hs   # noqa: E402

N = json.load(open(os.path.join(HERE, "bjv_numbers.json")))
OUT = os.path.join(HERE, "figs")
os.makedirs(OUT, exist_ok=True)
DASH_IP, DASH_LR = (0, (5, 2)), (0, (6, 2, 1, 2))
BLOCKS = ["OA", "OB", "OC", "OD", "AB", "BC", "BD"]
POS = {"O": (0, 0), "A": (1.5, 0.75), "B": (1.5, -0.75), "C": (3.0, 0.75), "D": (3.0, -0.75)}
RAD = {"OC": -0.55, "OD": 0.55}                           # O-C passes over A, O-D under B
LAB = {"OA": (0.8, 0.4), "OB": (0.8, -0.4), "OC": (1.5, 1.55), "OD": (1.5, -1.55), "AB": (1.5, 0.0),
       "BC": (2.25, 0.18), "BD": (2.25, -0.75)}
CARS = {"A": 2, "B": 1, "C": 3, "D": 4}


def riders(paths):
    """block -> the flows riding it, for a dict flow -> path string such as 'OAB'."""
    out = {a: [] for a in BLOCKS}
    for k, p in paths.items():
        for i in range(len(p) - 1):
            out[p[i:i + 2]].append(str(k))
    return out


def draw(ax, built, paths, title, frac=None):
    """built: blocks built; frac: block -> fraction built; a block used but not built is drawn dotted black."""
    ax.set_xlim(-0.4, 3.75)
    ax.set_ylim(-2.0, 2.0)
    ax.set_aspect("equal")
    ax.axis("off")
    ride = riders(paths)
    r = 0.24
    for a in BLOCKS:
        p, q = POS[a[0]], POS[a[1]]
        f = (frac or {}).get(a)
        on, used = a in built, bool(ride[a])
        if on:
            hs.arc(ax, p, q, color=hs.BLUE, lw=2.2 if f in (None, "1") else 1.2, rad=RAD.get(a, 0), r=r)
        elif used:
            hs.arc(ax, p, q, color=hs.INK, lw=1.6, ls=(0, (1, 1.2)), rad=RAD.get(a, 0), r=r)
        else:
            hs.arc(ax, p, q, color=hs.GREY, lw=0.7, ls="--", rad=RAD.get(a, 0), r=r)
        lab = (",".join(ride[a]) if used else "") + (" r=1" if used and not on else "")
        if f not in (None, "1"):
            lab = (lab + ", " if lab else "") + f.replace("1/2", "½").replace("1/4", "¼") + " built"
        if lab:
            hs.label_on(ax, LAB[a], lab, fs=hs.FS_TINY)
    for k, xy in POS.items():
        hs.node(ax, xy, k, kind="end" if k == "O" else "plain", r=r, fs=hs.FS_TINY)
    ax.set_title(title, fontsize=hs.FS_SMALL)


def three_plans():
    fig, axs = plt.subplots(1, 3, figsize=(hs.WIDTH, 2.3))
    fig.subplots_adjust(left=0.01, right=0.99, wspace=0.04)
    frac = {a: v for a, v in N["built_frac"].items()}
    frac.update({"AB": "1", "BD": "1"})
    direct = {1: "OA", 2: "OB", 3: "OC", 4: "OD"}
    draw(axs[0], set(frac), direct, "(a) LP, rows summed: 10", frac=frac)
    one = N["one_step"]
    built1 = {b for v in one["yards"].values() for b in v}
    draw(axs[1], built1, {int(k): v for k, v in one["paths"].items()}, f"(b) one residual: {one['cost']} + " + r"$\rho$")
    p17 = N["plan17"]
    built17 = {b for v in p17["yards"].values() for b in v}
    draw(axs[2], built17, {int(k): v for k, v in p17["paths"].items()}, f"(c) best plan: {N['z_ip']}")
    fig.savefig(os.path.join(OUT, "ch3_three_plans.png"))
    plt.close(fig)


def lines():
    fig, ax = plt.subplots(figsize=(4.9, 3.2))
    env = {int(k): v for k, v in N["envelope"].items()}
    rhos = [i / 50 for i in range(0, 451)]
    for s2 in (1, 2, 3, 4):
        ax.plot(rhos, [env[s2] + r * s2 for r in rhos], color=hs.LIGHT, lw=1.0, zorder=1)
    for s2, (x, t) in {1: (8.4, r"$11+\rho$"), 2: (5.55, r"$10+2\rho$"), 3: (3.7, r"$10+3\rho$"),
                       4: (2.75, r"$10+4\rho$")}.items():
        y = env[s2] + x * s2 + 0.15
        ax.text(x, min(y, 21.4), t, fontsize=hs.FS_SMALL, color=hs.INK, ha="right", va="bottom")
    zau = [min(c + r * s2 for s2, c in env.items()) for r in rhos]
    ax.plot(rhos, zau, color=hs.BLUE, lw=2.6, zorder=4)
    ax.axhline(N["z_ip"], color=hs.RUST, lw=1.3, ls=DASH_IP, zorder=3)
    ax.axhline(N["z_lp_summed"], color=hs.GREY, lw=1.6, ls=DASH_LR, zorder=3)
    box = dict(boxstyle="square,pad=0.08", fc="white", ec="none")
    ax.text(8.9, N["z_ip"] - 0.35, r"$z_{IP}=17$, best plan", color=hs.RUST, fontsize=hs.FS_SMALL, ha="right",
            va="top", bbox=box)
    ax.text(8.9, N["z_lp_summed"] - 0.35, r"$z_{LP}=10$, rows summed", color=hs.GREY, fontsize=hs.FS_SMALL,
            ha="right", va="top", bbox=box)
    ax.text(3.3, 13.0, r"$z_{AU}(\rho)$", color=hs.BLUE, fontsize=hs.FS, ha="left", va="top")
    for r, t in ((N["rho_min"], r"$\rho_{\min}=6$"), (N["rho_star"], r"$\rho^*=7$")):
        ax.plot([r, r], [10, N["z_ip"]], color=hs.INK, lw=0.7, ls=(0, (1, 2)), zorder=2)
        ax.text(r, 10.3, t, fontsize=hs.FS_SMALL, ha="center", va="bottom", bbox=box)
    ax.plot([1], [12], "o", ms=4.5, mfc="white", mec=hs.INK, zorder=5)
    ax.text(1.12, 11.6, "(1, 12)", fontsize=hs.FS_TINY, va="top")
    ax.set_xlim(0, 9)
    ax.set_ylim(8, 22)
    ax.set_xlabel(r"penalty $\rho$ on each squared residual")
    ax.set_ylabel("value")
    fig.savefig(os.path.join(OUT, "ch3_lines.png"))
    plt.close(fig)


if __name__ == "__main__":
    hs.setup()
    three_plans()
    lines()
    print("wrote figs/ch3_three_plans.png and figs/ch3_lines.png")
