"""Version 2, round 4 of the teaching pictures (9 Dec 2026). Paths L (late), E (early), O (optimal).
Round 4: the Lagrangian bound is z_LR(mu). Picture 2 marks the mixture 0.8L + 0.2E and its zero slope 0.8(+1) + 0.2(-4) = 0.
Picture 4 (b) names every path line with its residual and its cost c_p + 2r + rho r^2, marks the two ties (L = E at
rho = 0, L = O at rho* = 6) and adds L′ (path 1-2-4-6, 4 late), which never reaches the table; (a) marks delta = 1.
Picture 1 adds a top axis, the travel time t = r + 14, and every board names L′ (very late).
Picture 5 marks where 7 comes from (0.8L + 0.2E) and the tie at 13 (L = O, 7 + 6 x 1^2).
Board: residual r (minutes over the limit) across, cost up. Each path is a dot at r = t_p - 14 and its cost.
 1 dots on a board: an early path may fill its spare minutes as slack and slide right to r = 0 at the same cost;
   the best on-time choice is O, at 13.
 2 a straight ruler from below: its tilt is the price mu; where it crosses r = 0 is the bound: 3, 6, 7 at mu = 0, 1, 2.
 3 why it stops at 7: the ruler at mu = 2 lies along the hull edge from E to L, and the mixture 0.8L + 0.2E sits on
   it at r = 0, cost 7.
 4 bend the ruler: keep mu = 2, bend it down on the late side by rho r^2, flat on the early side; it crosses r = 0 at
   9, 11, 13 for rho = 2, 4, 6; at rho = 6 it rests on L and on O.
 5 the whole climb on one axis: the price from 0 to 2, then the penalty from 0 to 6: 3 -> 7 -> 13.
Penalty rho r^2, no 1/2; integer slack s >= 0.
Usage: python3 fig_v2_steps_r4.py OUTDIR"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import house_style as hs
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, FancyArrowPatch
hs.setup()

PATHS = [("L′", 3, 18), ("L", 5, 15), ("O", 13, 13), ("1-2-4-5-6", 14, 14), ("E", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
T, ZLP, ZIP, YMAX = 14, 7, 13, 20
COL = {"L": hs.BLUE, "E": hs.INK, "O": hs.RUST, "L′": hs.PURPLE}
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
    assert bent(z, 2, r_, np.array([1.0]))[0] == 5                                     # rests on L
assert bent(13, 2, 6, np.array([-1.0, 0.0]))[0] == 13                                  # and on O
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
    ax.text(1.35, 5.4, "L  (+1)", color=hs.BLUE, fontsize=hs.FS, va="bottom")
    ax.text(-3.75, 15.4, "E  (−4)", color=hs.INK, fontsize=hs.FS, va="bottom")
    ax.text(-1.2, 13.5, "O  (−1)", color=hs.RUST, fontsize=hs.FS, ha="right", va="bottom")
    ax.text(4.0, 2.45, "L′  (+4)", color=hs.PURPLE, fontsize=hs.FS, ha="center", va="top")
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


def levels(ax, x, ha="left"):
    ax.text(x, ZIP + 0.25, "$z_{IP}$ = 13", fontsize=hs.FS_SMALL, color=hs.RUST, ha=ha, va="bottom")
    ax.text(x, ZLP - 0.25, "$z_{LP}$ = 7", fontsize=hs.FS_SMALL, color=hs.GREY, ha=ha, va="top")
    for y in (ZLP, ZIP):
        ax.axhline(y, color=hs.GREY, lw=0.5, ls=":", zorder=1)


def board2(ax, hull_on=False, hull_alpha=1.0, lp=(4.0, 2.45, "top")):
    if hull_on:
        ax.add_patch(Polygon(H, closed=True, fc="#dce6f2", ec=hs.LIGHT, lw=0.7, alpha=hull_alpha, zorder=1))
    ax.axvline(0, color=hs.INK, lw=0.8, ls="--", zorder=2)
    ax.text(0.12, YMAX - 0.4, "deadline", fontsize=hs.FS_SMALL, va="top")
    for n, c, t in PATHS:
        ax.plot(t - T, c, "o", ms=4.6 if n in COL else 3.4, color=COL.get(n, hs.GREY), zorder=5)
    ax.text(1.35, 5.4, "L  (+1)", color=hs.BLUE, fontsize=hs.FS, va="bottom")
    ax.text(-3.75, 15.4, "E  (−4)", color=hs.INK, fontsize=hs.FS, va="bottom")
    ax.text(-1.2, 13.5, "O  (−1)", color=hs.RUST, fontsize=hs.FS, ha="right", va="bottom")
    ax.text(lp[0], lp[1], "L′  (+4)", color=hs.PURPLE, fontsize=hs.FS, ha="center", va=lp[2])
    ax.set_xlim(-6.6, 4.7); ax.set_ylim(0, YMAX)
    ax.set_xticks([-6, -4, -2, 0, 2, 4]); ax.set_yticks([0, 5, 10, 15, 20])
    ax.set_xlabel("minutes over the limit, r"); ax.set_ylabel("cost")


# 1
fig, ax = board()
slide(ax, -1, 13, hs.RUST); slide(ax, -4, 15, hs.INK)
ax.plot(0, ZIP, "s", ms=5, color=hs.RUST, zorder=6)
ax.text(0.25, ZIP - 0.3, "$z_{IP}$ = 13: best on time", color=hs.RUST, fontsize=hs.FS_SMALL, va="top")
sec = ax.secondary_xaxis("top", functions=(lambda r: r + T, lambda t: t - T))
sec.set_xticks([8, 10, 12, 14, 16, 18]); sec.set_xlabel("travel time t (minutes)")
save(fig, "v2r5_step1.png")
# 2: the board with rulers | the bound along mu, with slopes (subgradients) and the upper bound z_IP
fig, (ax, bx) = plt.subplots(1, 2, figsize=(hs.WIDTH, 3.1), sharey=True, gridspec_kw=dict(wspace=0.14))
board2(ax, lp=(4.0, 3.6, "bottom")); gap(ax)
for m, ls in zip((0, 1, 2), (":", "--", "-")):
    ax.plot(RR, bound(m, 0) - m * RR, color=hs.INK if m == 2 else hs.GREY, lw=1.1 if m == 2 else 0.9, ls=ls, zorder=3)
    ax.plot(0, bound(m, 0), "o", ms=4.4, color=hs.GREY, zorder=6)
for m, x in zip((0, 1, 2), (-4.6, -4.6, -2.7)):
    hs.label_on(ax, (x, bound(m, 0) - m * x), f"μ = {m}", fs=hs.FS_SMALL, color=hs.INK if m == 2 else hs.GREY)
levels(ax, -6.4)
ax.plot(0, ZLP, "o", ms=8.5, mfc="none", mec=hs.GREY, mew=1.0, zorder=6)
ax.text(0.2, ZLP + 0.35, "0.8L + 0.2E", fontsize=hs.FS_SMALL, color=hs.GREY, ha="left", va="bottom")
mu = np.linspace(0, 4, 401)
bx.axhspan(ZLP, ZIP, color=hs.PALE, zorder=0, lw=0)
for n, c, t in PATHS:
    bx.plot(mu, c + mu * (t - T), color=COL.get(n, hs.LIGHT), lw=0.8 if n in COL else 0.5, zorder=2)
bx.plot(mu, [bound(m, 0) for m in mu], color=hs.GREY, lw=2.2, ls=(0, (6, 2, 1, 2)), zorder=3)
for m in (0, 1, 2):
    bx.plot(m, bound(m, 0), "o", ms=4.4, color=hs.GREY, zorder=5)
bx.axhline(ZIP, color=hs.RUST, lw=1.0, ls="--", zorder=2)
bx.text(3.95, ZIP + 0.3, "$z_{IP}$ = 13, upper", fontsize=hs.FS_SMALL, color=hs.RUST, ha="right", va="bottom")
hs.label_on(bx, (1.75, 8.95), "top: $z_{LP}$ = 7\n0.8(+1) + 0.2(−4) = 0", fs=hs.FS_SMALL, color=hs.GREY)
bx.text(1.25, 4.6, "$z_{LR}$(μ), lower", fontsize=hs.FS_SMALL, color=hs.GREY, ha="left", va="top")
bx.text(0.45, 2.3, "L′: slope +4", fontsize=hs.FS_TINY, color=hs.PURPLE, va="center")
hs.label_on(bx, (3.45, 8.45), "L: slope +1", fs=hs.FS_TINY, color=hs.BLUE)
hs.label_on(bx, (2.95, 15 - 4 * 2.95 - 0.2), "E: slope −4", fs=hs.FS_TINY, color=hs.INK)
bx.set_xlim(0, 4); bx.set_xticks(range(5)); bx.set_xlabel("price μ")
for a_, l in ((ax, "a"), (bx, "b")):
    hs.panel(a_, l)
save(fig, "v2r5_step2.png")
# 3
fig, ax = board(hull_on=True); gap(ax)
ax.plot(RR, ZLP - 2 * RR, color=hs.INK, lw=1.1, zorder=3)
ax.plot(0, ZLP, "o", ms=5, mfc="white", mec=hs.GREY, mew=1.2, zorder=6)
ax.plot(0, ZIP, "s", ms=5, color=hs.RUST, zorder=6)
slide(ax, -1, 13, hs.RUST)
ax.text(-0.3, ZLP - 0.6, "0.8L + 0.2E", fontsize=hs.FS_SMALL, ha="right", va="top")
ax.text(2.6, 16.5, "mixtures", color=hs.BLUE, fontsize=hs.FS_SMALL, ha="center")
levels(ax, -6.4)
ax.annotate("", xy=(3.6, ZIP), xytext=(3.6, ZLP), arrowprops=dict(arrowstyle="<->", color=hs.INK, lw=0.8))
ax.text(3.75, 10.0, "gap 6", fontsize=hs.FS_SMALL, va="center")
save(fig, "v2r5_step3.png")
# 4: the bent rulers | z_AU along rho
def line_in_rho(c, t, s, rho, mu=2):
    """one path with slack s at price mu, as a line in rho: c + mu r + rho r^2, r = t + s - 14; its slope is r^2."""
    r = t + s - T
    return c + mu * r + rho * r * r


# the four lines of panel (b), and the two ties that end the stages
assert line_in_rho(5, 15, 0, 0) == 7 and line_in_rho(5, 15, 0, 1) - line_in_rho(5, 15, 0, 0) == 1     # L: 7 + rho
assert line_in_rho(13, 13, 1, 5) == 13                                                                   # O, slack 1: 13
assert line_in_rho(15, 10, 4, 5) == 15                                                                   # E, slack 4: 15
assert line_in_rho(15, 10, 0, 0) == 7 and line_in_rho(15, 10, 0, 1) - line_in_rho(15, 10, 0, 0) == 16  # E: 7 + 16 rho
assert line_in_rho(5, 15, 0, 6) == line_in_rho(13, 13, 1, 6) == bound(2, 6) == 13                       # L = O at rho* = 6
assert line_in_rho(5, 15, 0, 0) == line_in_rho(15, 10, 0, 0) == bound(2, 0) == 7                        # L = E at rho = 0
assert line_in_rho(3, 18, 0, 0) == 11 and line_in_rho(3, 18, 0, 6) == 107                                # L′: 11 + 16 rho
assert min(c + 2 * (t - T) for _, c, t in PATHS) == ZLP and ZLP + 6 * 2 ** 2 == 31                     # 2 late: >= 31 at rho*
assert (ZIP - ZLP) / 1 ** 2 == 6                                                                         # rho* = gap / delta^2

fig, (ax, bx) = plt.subplots(1, 2, figsize=(hs.WIDTH, 3.2), gridspec_kw=dict(wspace=0.30))
board2(ax, hull_on=True, hull_alpha=0.45); gap(ax)
ax.plot(RR, ZLP - 2 * RR, color=hs.LIGHT, lw=0.9, zorder=2)
for r_, ls in zip((2, 4, 6), (":", "--", "-")):
    z = bound(2, r_)
    ax.plot(RR, bent(z, 2, r_, RR), color=hs.BLUE if r_ == 6 else hs.GREY, lw=1.6 if r_ == 6 else 1.0, ls=ls, zorder=3)
    ax.plot(0, z, "o", ms=4.4, color=hs.RUST, zorder=6)
    ax.text(-6.4, z + 0.3, f"ρ = {r_}", fontsize=hs.FS_SMALL, va="bottom")
slide(ax, -1, 13, hs.RUST)
ax.annotate("", xy=(1.0, 4.35), xytext=(0.0, 4.35), arrowprops=dict(arrowstyle="<->", color=hs.INK, lw=0.8,
                                                                    shrinkA=0, shrinkB=0), zorder=4)
ax.text(-0.2, 4.35, "δ = 1", fontsize=hs.FS_SMALL, ha="right", va="center")
ax.set_xlim(-6.6, 4.7); ax.set_ylim(0, YMAX)
ax.set_xticks([-6, -4, -2, 0, 2, 4]); ax.set_yticks([0, 5, 10, 15, 20])
ax.set_xlabel("minutes over the limit, r"); ax.set_ylabel("cost")
rho = np.linspace(0, 8, 401)
bx.axhspan(ZLP, ZIP, color=hs.PALE, zorder=0, lw=0)
bx.plot(rho, line_in_rho(5, 15, 0, rho), color=hs.BLUE, lw=0.8, ls="--", zorder=2)                      # L
rb = rho[rho <= 0.8]
bx.plot(rb, line_in_rho(15, 10, 0, rb), color=hs.INK, lw=0.8, zorder=2)                                  # E, no slack
rv = rho[rho <= 0.6]
bx.plot(rv, line_in_rho(3, 18, 0, rv), color=hs.PURPLE, lw=0.9, ls="--", zorder=2)                      # L′, 4 late
bx.axhline(15, color=hs.INK, lw=0.7, ls=(0, (1, 1.5)), zorder=2)                                         # E, slack
bx.axhline(ZIP, color=hs.RUST, lw=1.0, ls="--", zorder=2)                                                # O, slack
bx.plot(rho, np.full_like(rho, ZLP), color=hs.GREY, lw=1.1, ls="-.", zorder=2)                           # mixtures
bx.plot(rho, [bound(2, r) for r in rho], color=hs.BLUE, lw=2.2, zorder=3)                                # z_AU
for r_ in (2, 4):
    bx.plot(r_, bound(2, r_), "o", ms=4.4, color=hs.RUST, zorder=5)
bx.plot(0, ZLP, "o", ms=5, color=hs.INK, zorder=6)
bx.plot(6, ZIP, "o", ms=5, color=hs.RUST, zorder=6)
bx.plot([6, 6], [ZLP, ZIP], color=hs.INK, lw=0.6, ls=":", zorder=1)
bx.text(6, ZLP - 0.5, "ρ* = 6", fontsize=hs.FS_SMALL, ha="center", va="top")
bx.text(0.95, 19.3, "L′ (+4): 11 + 16ρ, 107 at ρ = 6", fontsize=hs.FS_SMALL, color=hs.PURPLE, va="center")
bx.text(0.95, 17.5, "E (−4): 7 + 16ρ", fontsize=hs.FS_SMALL, color=hs.INK, va="center")
bx.text(7.9, 15.3, "E (0, slack 4): 15", fontsize=hs.FS_SMALL, color=hs.INK, ha="right", va="bottom")
bx.text(0.6, ZIP - 0.3, "O (0, slack 1): 13", fontsize=hs.FS_SMALL, color=hs.RUST, ha="left", va="top")
hs.label_on(bx, (3.0, 10.0), "L (+1): 7 + ρ", fs=hs.FS_SMALL, color=hs.BLUE)
bx.text(5.85, ZIP + 0.35, "L = O", fontsize=hs.FS_SMALL, color=hs.RUST, ha="right", va="bottom")
bx.text(0.2, ZLP - 0.45, "L = E", fontsize=hs.FS_SMALL, color=hs.INK, ha="left", va="top")
bx.text(7.9, ZIP - 0.3, "$z_{AU}$(ρ, 2)", fontsize=hs.FS_SMALL, color=hs.BLUE, ha="right", va="top")
bx.text(7.9, ZLP - 1.9, "$z_{LP}$ = 7: mixtures, every ρ", fontsize=hs.FS_SMALL, color=hs.GREY, ha="right", va="top")
bx.set_ylim(0, YMAX); bx.set_yticks([0, 7, 13, 15, 20])
bx.set_ylabel("$c_p + 2r + ρr^2$")
bx.set_xlim(0, 8); bx.set_xticks([0, 2, 4, 6, 8]); bx.set_xlabel("penalty ρ at μ = 2")
for a_, l in ((ax, "a"), (bx, "b")):
    hs.panel(a_, l)
save(fig, "v2r5_step4.png")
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
ax.text(1.0, 18.6, "$z_{LR}$(μ)\nprice μ", fontsize=hs.FS_SMALL, ha="center", va="top", linespacing=1.0)
ax.text(5.0, 18.6, "$z_{AU}$(ρ, 2)\npenalty ρ at μ = 2", fontsize=hs.FS_SMALL, ha="center", va="top", linespacing=1.0)
ax.text(7.9, ZIP + 0.3, "$z_{IP}$ = 13: L = O", fontsize=hs.FS_SMALL, color=hs.RUST, ha="right", va="bottom")
ax.text(2.15, ZLP - 0.4, "$z_{LP}$ = 7: 0.8L + 0.2E", fontsize=hs.FS_SMALL, color=hs.BLUE, ha="left", va="top")
hs.label_on(ax, (5.0, 10.0), "L: 7 + ρ·1²", fs=hs.FS_SMALL, color=hs.BLUE)
ax.set_xlim(0, 8); ax.set_ylim(0, YMAX); ax.set_yticks([0, 3, 7, 13, 20])
ax.set_xticks([0, 1, 2, 4, 6, 8]); ax.set_xticklabels(["0", "1", "2|0", "2", "4", "6"])
ax.set_xlabel("μ, then ρ"); ax.set_ylabel("bound")
save(fig, "v2r5_step5.png")
print("v2 round 4: Picture 4 names each path line and the two ties ->", OUT)
