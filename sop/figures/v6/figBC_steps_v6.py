"""Figures B and C combined (v6, 9 Dec 2026): Example 1 in three steps, two stages.
Columns: Step 1 the gap; Step 2 stage one, the price mu from 0 to 2; Step 3 stage two, the penalty rho from 0 to 6
at mu = 2. Top row: the plane of residual and cost (Way B): each path at its residual r = t_p - 14 and its cost;
an early path may add slack and slide right to r = 0 at the same cost. Bottom row: the same step along the axis that
moves (Ways A and C); bottom left is the whole walk, with the two stages marked.
Every panel has cost on the vertical axis. Penalty rho r^2, no 1/2; integer slack s >= 0.
Usage: python3 figBC_steps_v6.py [out.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import house_style as hs
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, FancyArrowPatch
hs.setup()

PATHS = [("1-2-4-6", 3, 18), ("a", 5, 15), ("c", 13, 13), ("1-2-4-5-6", 14, 14), ("b", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
T, ZLP, ZIP, YMAX = 14, 7, 13, 20
COL = {"a": hs.BLUE, "b": hs.INK, "c": hs.RUST}
MUS, RHOS = (0, 1, 2), (2, 4, 6)
R = {n: t - T for n, c, t in PATHS}                 # residual without slack


def bound(mu, rho):
    return min(c + mu * r + rho * r * r for _, c, t in PATHS for r in range(t - T, t - T + 25))


def support(mu, rho, rr):
    """the support curve at (mu, rho) in the residual-cost plane: z - (least mu r' + rho r'^2 over integer r' >= r)."""
    z = bound(mu, rho)
    return np.array([z - (mu * x + rho * x * x if x > 0 else
                          min(mu * q + rho * q * q for q in range(int(np.ceil(x - 1e-9)), 25))) for x in rr])


walk = lambda x: bound(x, 0) if x <= 2 else bound(2, x - 2)

# ---------- checks ----------
assert (R["a"], R["b"], R["c"]) == (1, -4, -1)
assert [bound(m, 0) for m in MUS] == [3, 6, 7] and [bound(2, r) for r in RHOS] == [9, 11, 13]
ri = np.arange(-6, 5)
for m, r in [(m, 0) for m in MUS] + [(2, r) for r in RHOS]:
    h = support(m, r, ri)
    assert all(c >= h[(t - T) + 6] - 1e-12 for _, c, t in PATHS)                  # under every path
    assert h[6] == bound(m, r)                                                     # crosses r = 0 at the bound
assert support(2, 6, np.array([1.0]))[0] == 5 and support(2, 6, np.array([-1.0]))[0] == 13   # rests on a and c
pts = np.array([(t - T, c) for _, c, t in PATHS], float)


def hull(p):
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
assert (0.8 * R["a"] + 0.2 * R["b"], 0.8 * 5 + 0.2 * 15) == (0, 7)                 # the mixture: r = 0, cost 7

# ---------- figure ----------
fig, axs = plt.subplots(2, 3, figsize=(hs.WIDTH, 5.4), sharey=True,
                        gridspec_kw=dict(wspace=0.12, hspace=0.50))
(t1, t2, t3), (b1, b2, b3) = axs
for ax in axs.flat:
    ax.axhspan(ZLP, ZIP, color=hs.PALE, zorder=0, lw=0)
    for y in (ZLP, ZIP):
        ax.axhline(y, color=hs.GREY, lw=0.5, ls=":", zorder=1)


def plane(ax):
    ax.add_patch(Polygon(H, closed=True, fc="#dce6f2", ec=hs.LIGHT, lw=0.7, zorder=1))
    ax.axvline(0, color=hs.INK, lw=0.7, ls="--", zorder=2)
    for n, c, t in PATHS:
        ax.plot(t - T, c, "o", ms=3.8 if n in COL else 3.0, color=COL.get(n, hs.GREY), zorder=5)
    ax.set_xlim(-6.5, 4.6); ax.set_xticks([-6, -4, -2, 0, 2, 4])
    ax.set_xlabel("residual r (minutes)")


def tags(ax, dy=0.0):
    ax.text(R["a"] + 0.4, 5 + 0.4, "a, +1", color=hs.BLUE, fontsize=hs.FS_SMALL, va="bottom")
    ax.text(R["b"] + 0.25, 15 + 0.4, "b, −4", color=hs.INK, fontsize=hs.FS_SMALL, va="bottom")
    ax.text(R["c"] - 0.2, 13 + 0.45 + dy, "c, −1", color=hs.RUST, fontsize=hs.FS_SMALL, ha="right", va="bottom")


def slide(ax, r0, c, col):
    ax.add_patch(FancyArrowPatch((r0 + 0.15, c), (-0.1, c), arrowstyle="-|>,head_length=0.25,head_width=0.12",
                                 mutation_scale=10, color=col, lw=0.8, ls=(0, (2, 1.5)), zorder=4))


# Step 1, top: the gap in the plane
plane(t1); tags(t1)
slide(t1, R["c"], 13, hs.RUST)
t1.plot(0, ZIP, "s", ms=4.0, color=hs.RUST, zorder=6)
t1.plot(0, ZLP, "o", ms=4.4, mfc="white", mec=hs.BLUE, mew=1.0, zorder=6)
t1.text(2.4, 10.5, "Co(X)", color=hs.BLUE, fontsize=hs.FS_SMALL, ha="center")
t1.set_ylabel("cost")
# Step 1, bottom: the whole walk, two stages
w = np.linspace(0, 8, 801)
b1.axvspan(0, 2, color="#e8eef7", lw=0, zorder=0)
b1.plot(w, [walk(x) for x in w], color=hs.BLUE, lw=2.0, zorder=3)
b1.axvline(2, color=hs.INK, lw=0.6, ls=":", zorder=1)
for x in (0, 1, 2):
    b1.plot(x, walk(x), "o", ms=3.4, color=hs.BLUE, zorder=5)
for x in (4, 6, 8):
    b1.plot(x, walk(x), "o", ms=3.4, color=hs.RUST, zorder=5)
b1.text(1.0, 18.6, "stage 1\nμ", fontsize=hs.FS_SMALL, ha="center", va="top", linespacing=1.0)
b1.text(5.0, 18.6, "stage 2\nρ, at μ = 2", fontsize=hs.FS_SMALL, ha="center", va="top", linespacing=1.0)
b1.set_xlim(0, 8); b1.set_xticks([0, 1, 2, 4, 6, 8]); b1.set_xticklabels(["0", "1", "2|0", "2", "4", "6"])
b1.set_xlabel("μ, then ρ"); b1.set_ylabel("cost")

# Step 2, top: price lines rest on the paths and cross r = 0 at 3, 6, 7
plane(t2); tags(t2)
rr = np.linspace(-6.4, 4.5, 300)
for m, ls in zip(MUS, (":", "--", "-")):
    t2.plot(rr, bound(m, 0) - m * rr, color=hs.INK if m == 2 else hs.GREY, lw=0.9, ls=ls, zorder=3)
    t2.plot(0, bound(m, 0), "o", ms=3.6, color=hs.BLUE, zorder=6)
for m, x in zip(MUS, (-4.5, -4.5, -2.6)):
    hs.label_on(t2, (x, bound(m, 0) - m * x), f"μ = {m}", fs=hs.FS_TINY, color=hs.INK if m == 2 else hs.GREY)
# Step 2, bottom: along mu, each path a line of slope r; the envelope tops out at 7
mu = np.linspace(0, 4, 401)
for n, c, t in PATHS:
    b2.plot(mu, c + mu * (t - T), color=COL.get(n, hs.LIGHT), lw=0.8 if n in COL else 0.5, zorder=2)
b2.plot(mu, [bound(m, 0) for m in mu], color=hs.BLUE, lw=2.0, zorder=3)
for m in MUS:
    b2.plot(m, bound(m, 0), "o", ms=3.6, color=hs.BLUE, zorder=5)
hs.label_on(b2, (3.55, 8.55), "a: +1", fs=hs.FS_TINY, color=hs.BLUE)
hs.label_on(b2, (0.85, 11.6), "b: −4", fs=hs.FS_TINY, color=hs.INK)
hs.label_on(b2, (2.75, 10.25), "c: −1", fs=hs.FS_TINY, color=hs.RUST)
b2.set_xlim(0, 4); b2.set_xticks(range(5)); b2.set_xlabel("price μ  (slope = r)")

# Step 3, top: at mu = 2 the penalty bends the line; curves rest on a, and at rho = 6 on c
plane(t3); tags(t3)
slide(t3, R["c"], 13, hs.RUST)
rr = np.linspace(-6.4, 4.5, 600)
for r_, ls in zip(RHOS, (":", "--", "-")):
    h = support(2, r_, rr)
    t3.plot(rr, h, color=hs.BLUE if r_ == 6 else hs.GREY, lw=1.4 if r_ == 6 else 0.9, ls=ls, zorder=3)
    t3.plot(0, bound(2, r_), "o", ms=3.6, color=hs.RUST, zorder=6)
    t3.text(-6.3, bound(2, r_) + 0.3, f"ρ = {r_}", fontsize=hs.FS_TINY, va="bottom")
# Step 3, bottom: along rho, each path with its slack a line of slope r^2; the hull holds at 7
rho = np.linspace(0, 8, 401)
b3.plot(rho[rho <= 7], ZLP + rho[rho <= 7], color=hs.BLUE, lw=0.8, ls="--", zorder=2)
rb = rho[rho <= 0.8]
b3.plot(rb, ZLP + 16 * rb, color=hs.INK, lw=0.8, zorder=2)
b3.axhline(15, color=hs.INK, lw=0.7, ls=(0, (1, 1.5)), zorder=2)
b3.axhline(ZIP, color=hs.RUST, lw=0.8, ls="--", zorder=2)
b3.plot(rho, np.full_like(rho, ZLP), color=hs.GREY, lw=1.1, ls="-.", zorder=2)
b3.plot(rho, [bound(2, r) for r in rho], color=hs.BLUE, lw=2.0, zorder=3)
for r_ in RHOS:
    b3.plot(r_, bound(2, r_), "o", ms=3.6, color=hs.RUST, zorder=5)
hs.label_on(b3, (3.0, 10.0), "a: r² = 1", fs=hs.FS_TINY, color=hs.BLUE)
b3.text(0.95, 18.6, "b: 16", fontsize=hs.FS_TINY, color=hs.INK, va="center")
b3.text(1.3, 15.3, "b, slack 4: 0", fontsize=hs.FS_TINY, color=hs.INK, ha="left", va="bottom")
b3.text(1.3, ZIP + 0.3, "c, slack 1: 0", fontsize=hs.FS_TINY, color=hs.RUST, ha="left", va="bottom")
b3.text(7.9, ZLP - 0.3, "over Co(X)", fontsize=hs.FS_TINY, color=hs.GREY, ha="right", va="top")
b3.set_xlim(0, 8); b3.set_xticks([0, 2, 4, 6, 8]); b3.set_xlabel("penalty ρ at μ = 2  (slope = r²)")

t1.set_ylim(0, YMAX); t1.set_yticks([0, 5, 10, 15, 20])
for ax, s in ((t1, "Step 1  the gap"), (t2, "Step 2  stage one: the price"), (t3, "Step 3  stage two: the penalty")):
    ax.set_title(s, fontsize=hs.FS, loc="left", pad=6, weight="bold")
out = sys.argv[1] if len(sys.argv) > 1 else "figBC_steps_v6.png"
fig.savefig(out)
print("step 2: 3, 6, 7 at mu = 0, 1, 2; step 3: 9, 11, 13 at rho = 2, 4, 6; residuals a +1, b -4, c -1 ->", out)
