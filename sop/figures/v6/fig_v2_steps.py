"""Version 2 of the teaching pictures (9 Dec 2026): Example 1 in five pictures, easy to hard, one board.
Board: residual r (minutes over the limit) across, cost up. Each path is a dot at r = t_p - 14 and its cost.
 1 dots on a board: an early path may fill its spare minutes as slack and slide right to r = 0 at the same cost;
   the best on-time choice is c, at 13.
 2 a straight ruler from below: its tilt is the price mu; where it crosses r = 0 is the bound: 3, 6, 7 at mu = 0, 1, 2.
 3 why it stops at 7: the ruler at mu = 2 lies along the hull edge from b to a, and the mixture 0.8a + 0.2b sits on
   it at r = 0, cost 7.
 4 bend the ruler: keep mu = 2, bend it down on the late side by rho r^2, flat on the early side; it crosses r = 0 at
   9, 11, 13 for rho = 2, 4, 6; at rho = 6 it rests on a and on c.
 5 the whole climb on one axis: the price from 0 to 2, then the penalty from 0 to 6: 3 -> 7 -> 13.
Penalty rho r^2, no 1/2; integer slack s >= 0.
Usage: python3 fig_v2_steps.py OUTDIR"""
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
OUT = sys.argv[1] if len(sys.argv) > 1 else "."


def bound(mu, rho):
    return min(c + mu * r + rho * r * r for _, c, t in PATHS for r in range(t - T, t - T + 25))


def bent(z, mu, rho, rr):
    """the ruler at (mu, rho) through height z at r = 0: flat on the early side once rho >= mu, bent on the late side."""
    return np.where(rr > 0, z - mu * rr - rho * rr ** 2, z)


# ---------- checks ----------
assert [bound(m, 0) for m in (0, 1, 2)] == [3, 6, 7] and [bound(2, r) for r in (2, 4, 6)] == [9, 11, 13]
for m in (0, 1, 2):
    assert all(c >= bound(m, 0) - m * (t - T) - 1e-12 for _, c, t in PATHS)          # the ruler lies under every dot
for r_ in (2, 4, 6):
    z = bound(2, r_)
    assert all(c >= bent(z, 2, r_, np.array([float(t - T)]))[0] - 1e-12 for _, c, t in PATHS)
    assert bent(z, 2, r_, np.array([1.0]))[0] == 5                                     # rests on a
assert bent(13, 2, 6, np.array([-1.0, 0.0]))[0] == 13                                  # and on c
assert (0.8 * 1 + 0.2 * -4, 0.8 * 5 + 0.2 * 15) == (0, 7)                              # the mixture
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
RR = np.linspace(-6.4, 4.5, 600)


def board(hull_on=False, hull_alpha=1.0):
    fig, ax = plt.subplots(figsize=(4.3, 3.2))
    if hull_on:
        ax.add_patch(Polygon(H, closed=True, fc="#dce6f2", ec=hs.LIGHT, lw=0.7, alpha=hull_alpha, zorder=1))
    ax.axvline(0, color=hs.INK, lw=0.8, ls="--", zorder=2)
    ax.text(0.12, YMAX - 0.4, "deadline", fontsize=hs.FS_SMALL, va="top")
    for n, c, t in PATHS:
        ax.plot(t - T, c, "o", ms=4.6 if n in COL else 3.4, color=COL.get(n, hs.GREY), zorder=5)
    ax.text(1.35, 5.4, "a  (+1)", color=hs.BLUE, fontsize=hs.FS, va="bottom")
    ax.text(-3.75, 15.4, "b  (−4)", color=hs.INK, fontsize=hs.FS, va="bottom")
    ax.text(-1.2, 13.5, "c  (−1)", color=hs.RUST, fontsize=hs.FS, ha="right", va="bottom")
    ax.set_xlim(-6.6, 4.7); ax.set_ylim(0, YMAX)
    ax.set_xticks([-6, -4, -2, 0, 2, 4]); ax.set_yticks([0, 5, 10, 15, 20])
    ax.set_xlabel("minutes over the limit, r"); ax.set_ylabel("cost")
    return fig, ax


def slide(ax, r0, c, col):
    ax.add_patch(FancyArrowPatch((r0 + 0.15, c), (-0.12, c), arrowstyle="-|>,head_length=0.28,head_width=0.14",
                                 mutation_scale=10, color=col, lw=0.9, ls=(0, (2, 1.5)), zorder=4))


def gap(ax, x=-6.4):
    ax.axhspan(ZLP, ZIP, color=hs.PALE, zorder=0, lw=0)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name)); plt.close(fig)


# 1
fig, ax = board()
slide(ax, -1, 13, hs.RUST); slide(ax, -4, 15, hs.INK)
ax.plot(0, ZIP, "s", ms=5, color=hs.RUST, zorder=6)
ax.text(0.25, ZIP - 0.3, "13: best on time", color=hs.RUST, fontsize=hs.FS_SMALL, va="top")
save(fig, "v2_step1.png")
# 2
fig, ax = board(); gap(ax)
for m, ls in zip((0, 1, 2), (":", "--", "-")):
    ax.plot(RR, bound(m, 0) - m * RR, color=hs.INK if m == 2 else hs.GREY, lw=1.1 if m == 2 else 0.9, ls=ls, zorder=3)
    ax.plot(0, bound(m, 0), "o", ms=4.4, color=hs.BLUE, zorder=6)
for m, x in zip((0, 1, 2), (-4.6, -4.6, -2.7)):
    hs.label_on(ax, (x, bound(m, 0) - m * x), f"μ = {m}", fs=hs.FS_SMALL, color=hs.INK if m == 2 else hs.GREY)
ax.text(0.25, 9.8, "gap 6", fontsize=hs.FS_SMALL, va="center")
save(fig, "v2_step2.png")
# 3
fig, ax = board(hull_on=True); gap(ax)
ax.plot(RR, ZLP - 2 * RR, color=hs.INK, lw=1.1, zorder=3)
ax.plot(0, ZLP, "o", ms=5, mfc="white", mec=hs.BLUE, mew=1.2, zorder=6)
ax.text(-0.3, ZLP - 0.6, "0.8a + 0.2b", fontsize=hs.FS_SMALL, ha="right", va="top")
ax.text(2.6, 11.0, "mixtures", color=hs.BLUE, fontsize=hs.FS_SMALL, ha="center")
save(fig, "v2_step3.png")
# 4
fig, ax = board(hull_on=True, hull_alpha=0.45); gap(ax)
ax.plot(RR, ZLP - 2 * RR, color=hs.LIGHT, lw=0.9, zorder=2)
for r_, ls in zip((2, 4, 6), (":", "--", "-")):
    z = bound(2, r_)
    ax.plot(RR, bent(z, 2, r_, RR), color=hs.BLUE if r_ == 6 else hs.GREY, lw=1.6 if r_ == 6 else 1.0, ls=ls, zorder=3)
    ax.plot(0, z, "o", ms=4.4, color=hs.RUST, zorder=6)
    ax.text(-6.4, z + 0.3, f"ρ = {r_}", fontsize=hs.FS_SMALL, va="bottom")
slide(ax, -1, 13, hs.RUST)
save(fig, "v2_step4.png")
# 5
fig, ax = plt.subplots(figsize=(4.3, 3.0))
w = np.linspace(0, 8, 801)
walk = lambda x: bound(x, 0) if x <= 2 else bound(2, x - 2)
ax.axhspan(ZLP, ZIP, color=hs.PALE, zorder=0, lw=0)
ax.axvspan(0, 2, color="#e8eef7", lw=0, zorder=0)
ax.plot(w, [walk(x) for x in w], color=hs.BLUE, lw=2.2, zorder=3)
ax.axvline(2, color=hs.INK, lw=0.6, ls=":")
for x in (0, 1, 2):
    ax.plot(x, walk(x), "o", ms=4.4, color=hs.BLUE, zorder=5)
for x in (4, 6, 8):
    ax.plot(x, walk(x), "o", ms=4.4, color=hs.RUST, zorder=5)
ax.text(1.0, 18.6, "price μ\n(steps 2, 3)", fontsize=hs.FS_SMALL, ha="center", va="top", linespacing=1.0)
ax.text(5.0, 18.6, "penalty ρ at μ = 2\n(step 4)", fontsize=hs.FS_SMALL, ha="center", va="top", linespacing=1.0)
ax.set_xlim(0, 8); ax.set_ylim(0, YMAX); ax.set_yticks([0, 3, 7, 13, 20])
ax.set_xticks([0, 1, 2, 4, 6, 8]); ax.set_xticklabels(["0", "1", "2|0", "2", "4", "6"])
ax.set_xlabel("μ, then ρ"); ax.set_ylabel("bound")
save(fig, "v2_step5.png")
print("v2: 13 best on time; rulers 3, 6, 7; mixture 7; bent rulers 9, 11, 13; climb 3 -> 7 -> 13 ->", OUT)
