"""Figure C in six steps (v5, 9 Dec 2026), and the same object in one 3D view.
Every panel has cost on the vertical axis. Example 1 at the LP price mu = 2 unless stated; penalty rho r^2, no 1/2;
integer slack s >= 0, so a path's residual r is an integer >= t_p - 14.
Steps (2x3 grid):
 1  travel time - cost: the nine paths as points, the hull Co(X), the limit t <= 14; the hull meets it at 7,
    the cheapest path inside it is c at 13: the gap.
 2  travel time - cost: price lines at mu = 0, 1, 2 under the paths; they cross t = 14 at 3, 6, 7.
 3  price - cost: each path a line c_p + mu (t_p - 14); the envelope L(mu); the dots 3, 6, 7 are the crossings of 2.
 4  travel time - cost: at mu = 2 the penalty bends the line; curves at rho = 2, 4, 6 rest on a (and on c at 6);
    they cross t = 14 at 9, 11, 13.
 5  penalty - cost: each path with its slack a line pc + rho r^2; the envelope rises 7 -> 13; dots 9, 11, 13 are the
    crossings of 4; over the hull the mixture 0.8a + 0.2b stays at 7.
 6  the walk: price from 0 to 2, then penalty from 0 to 6 at mu = 2; the bound rises 3 -> 7 -> 13 (3 and 5 end to end).
3D view (second figure): cost up; travel time across; the walk (mu, then rho) into the page. Each support curve of
steps 2 and 4 is a slice; each path is a post at its (t_p, c_p) running along the walk; the slices touch the posts from
below, and their crossing with the plane t = 14 is the ridge of step 6.
Usage: python3 figC_steps_v5.py [steps.png] [view3d.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import house_style as hs
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
hs.setup()

PATHS = [("1-2-4-6", 3, 18), ("a", 5, 15), ("c", 13, 13), ("1-2-4-5-6", 14, 14), ("b", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
T, ZLP, ZIP = 14, 7, 13
COL = {"a": hs.BLUE, "b": hs.INK, "c": hs.RUST}
MUS, RHOS = (0, 1, 2), (2, 4, 6)
YMAX = 20


def bound(mu, rho):
    """z_AU(rho, mu): least c_p + mu r + rho r^2 over the paths and integer r >= t_p - 14 (the DP, by enumeration)."""
    return min(c + mu * r + rho * r * r for _, c, t in PATHS for r in range(t - T, t - T + 25))


def charge(t, mu, rho):
    """least mu r + rho r^2 over integer r >= t - 14 (t integer): what a path at time t pays beyond its cost."""
    return min(mu * r + rho * r * r for r in range(t - T, t - T + 25))


def support(mu, rho, ts=np.arange(8, 19)):
    """the support curve at (mu, rho) in the travel time - cost plane, at the integer times: z - charge(t)."""
    z = bound(mu, rho)
    return ts, np.array([z - charge(int(t), mu, rho) for t in ts], float)


# ---------- checks ----------
assert [bound(m, 0) for m in MUS] == [3, 6, 7]
assert [bound(2, r) for r in RHOS] == [9, 11, 13]
assert max(bound(m / 100, 0) for m in range(0, 401)) == ZLP
for m, r in [(m, 0) for m in MUS] + [(2, r) for r in RHOS]:
    ts, h = support(m, r)
    for _, c, t in PATHS:                                            # every path lies on or above the curve
        assert c >= h[t - 8] - 1e-12, (m, r, t)
    assert any(abs(c - h[t - 8]) < 1e-12 for _, c, t in PATHS)      # and the curve touches one
    assert h[T - 8] == bound(m, r)                                   # its height at t = 14 is the bound
assert support(2, 6)[1][15 - 8] == 5 and support(2, 6)[1][13 - 8] == 13   # at rho = 6 it rests on a and on c
assert (0.8 * 15 + 0.2 * 10, 0.8 * 5 + 0.2 * 15) == (14, 7)             # the mixture: r = 0, cost 7, every rho
pts = np.array([(t, c) for _, c, t in PATHS], float)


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


# ---------- the six steps ----------
def base_t(ax, hull_on=True):
    if hull_on:
        ax.add_patch(Polygon(H, closed=True, fc="#dce6f2", ec=hs.LIGHT, lw=0.7, zorder=1))
    ax.axvline(T, color=hs.INK, lw=0.7, ls="--", zorder=2)
    for n, c, t in PATHS:
        ax.plot(t, c, "o", ms=3.8 if n in COL else 3.0, color=COL.get(n, hs.GREY), zorder=5)
    ax.set_xlim(7.5, 18.6); ax.set_xticks([8, 10, 12, 14, 16, 18])


def gap(ax):
    ax.axhspan(ZLP, ZIP, color=hs.PALE, zorder=0, lw=0)
    for y in (ZLP, ZIP):
        ax.axhline(y, color=hs.GREY, lw=0.5, ls=":", zorder=1)


fig, axs = plt.subplots(2, 3, figsize=(hs.WIDTH, 5.0), sharey=True,
                        gridspec_kw=dict(wspace=0.12, hspace=0.42))
(s1, s2, s3), (s4, s5, s6) = axs
for ax in axs.flat:
    gap(ax)
# 1
base_t(s1)
s1.plot(T, ZLP, "o", ms=4.4, mfc="white", mec=hs.BLUE, mew=1.0, zorder=6)
s1.text(15.25, 4.4, "a", color=hs.BLUE, fontsize=hs.FS_SMALL, va="top")
s1.text(10.3, 15.4, "b", color=hs.INK, fontsize=hs.FS_SMALL, va="bottom")
s1.text(12.75, 13.4, "c", color=hs.RUST, fontsize=hs.FS_SMALL, ha="right", va="bottom")
s1.text(16.5, 10.5, "Co(X)", color=hs.BLUE, fontsize=hs.FS_SMALL, ha="center")
s1.set_xlabel("travel time t"); s1.set_ylabel("cost")
# 2
base_t(s2)
for m, ls in zip(MUS, (":", "--", "-")):
    tt = np.linspace(7.6, 18.5, 200)
    s2.plot(tt, bound(m, 0) - m * (tt - T), color=hs.GREY if m < 2 else hs.INK, lw=0.9, ls=ls, zorder=3)
    s2.plot(T, bound(m, 0), "o", ms=3.6, color=hs.BLUE, zorder=6)
for m, x in zip(MUS, (8.0, 9.2, 8.9)):
    s2.text(x, bound(m, 0) - m * (x - T) + 0.5, f"μ = {m}", fontsize=hs.FS_TINY, ha="left", va="bottom")
s2.set_xlabel("travel time t")
# 3
mu = np.linspace(0, 4, 401)
for n, c, t in PATHS:
    s3.plot(mu, c + mu * (t - T), color=COL.get(n, hs.LIGHT), lw=0.8 if n in COL else 0.5, zorder=2)
s3.plot(mu, [bound(m, 0) for m in mu], color=hs.BLUE, lw=2.0, zorder=3)
for m in MUS:
    s3.plot(m, bound(m, 0), "o", ms=3.6, color=hs.BLUE, zorder=5)
s3.set_xlim(0, 4); s3.set_xticks(range(5)); s3.set_xlabel("price μ")
# 4
base_t(s4)
for r, ls in zip(RHOS, (":", "--", "-")):
    ts, h = support(2, r)
    tt = np.linspace(8, 18, 400)
    hh = np.interp(tt, ts, h)
    s4.plot(tt, hh, color=hs.BLUE if r == 6 else hs.GREY, lw=1.4 if r == 6 else 0.9, ls=ls, zorder=3)
    s4.plot(T, bound(2, r), "o", ms=3.6, color=hs.BLUE, zorder=6)
    s4.text(8.0, bound(2, r) + 0.3, f"ρ = {r}", fontsize=hs.FS_TINY, ha="left", va="bottom")
s4.set_xlabel("travel time t  (μ = 2)"); s4.set_ylabel("cost")
# 5
rho = np.linspace(0, 8, 401)
s5.plot(rho[rho <= 7], ZLP + rho[rho <= 7], color=hs.BLUE, lw=0.8, ls="--", zorder=2)
rb = rho[rho <= 0.8]
s5.plot(rb, ZLP + 16 * rb, color=hs.INK, lw=0.8, zorder=2)
s5.axhline(15, color=hs.INK, lw=0.7, ls=(0, (1, 1.5)), zorder=2)
s5.axhline(ZIP, color=hs.RUST, lw=0.8, ls="--", zorder=2)
s5.plot(rho, np.full_like(rho, ZLP), color=hs.GREY, lw=1.1, ls="-.", zorder=2)
s5.plot(rho, [bound(2, r) for r in rho], color=hs.BLUE, lw=2.0, zorder=3)
for r in RHOS:
    s5.plot(r, bound(2, r), "o", ms=3.6, color=hs.BLUE, zorder=5)
s5.text(7.9, ZLP - 0.3, "over Co(X)", fontsize=hs.FS_TINY, color=hs.GREY, ha="right", va="top")
s5.set_xlim(0, 8); s5.set_xticks([0, 2, 4, 6, 8]); s5.set_xlabel("penalty weight ρ  (μ = 2)")
# 6 the walk: w in [0, 2] is mu (rho = 0); w in [2, 8] is rho + 2 (mu = 2)
w = np.linspace(0, 8, 801)
walk = lambda x: bound(x, 0) if x <= 2 else bound(2, x - 2)
s6.plot(w, [walk(x) for x in w], color=hs.BLUE, lw=2.0, zorder=3)
s6.axvline(2, color=hs.INK, lw=0.6, ls=":", zorder=1)
for x in (0, 1, 2, 4, 6, 8):
    s6.plot(x, walk(x), "o", ms=3.6, color=hs.BLUE, zorder=5)
s6.set_xlim(0, 8); s6.set_xticks([0, 1, 2, 4, 6, 8])
s6.set_xticklabels(["0", "1", "2 | 0", "2", "4", "6"])
s6.set_xlabel("price μ, then penalty ρ")
s6.text(1.0, 15.5, "μ", fontsize=hs.FS_SMALL, ha="center")
s6.text(5.0, 15.5, "ρ  (μ = 2)", fontsize=hs.FS_SMALL, ha="center")
s6.set_ylim(0, YMAX); s6.set_yticks([0, 5, 10, 15, 20])
for ax, k in zip(axs.flat, "123456"):
    ax.text(-0.02, 1.02, k, transform=ax.transAxes, ha="left", va="bottom", fontsize=hs.FS, weight="bold")
out1 = sys.argv[1] if len(sys.argv) > 1 else "figC_steps_v5.png"
fig.savefig(out1); plt.close(fig)

# ---------- the 3D view ----------
fig = plt.figure(figsize=(hs.WIDTH, 4.4))
ax = fig.add_subplot(111, projection="3d")
ts = np.arange(8, 19)
tf = np.linspace(8, 18, 1001)
SL = [(0, 0, 0, "#bdbdbd"), (1, 1, 0, "#8c8c8c"), (2, 2, 0, hs.INK),
      (4, 2, 2, "#9db7dd"), (6, 2, 4, "#5f86c4"), (8, 2, 6, hs.BLUE)]
TOUCH = {0: [("1-2-4-6", 3, 18)], 1: [("a", 5, 15)], 2: [("a", 5, 15), ("b", 15, 10)],
         4: [("a", 5, 15)], 6: [("a", 5, 15)], 8: [("a", 5, 15), ("c", 13, 13)]}
for x, m, r, col in SL:
    _, h = support(m, r)
    hf = np.interp(tf, ts, h)
    ok = (hf >= 0) & (hf <= YMAX)
    ax.plot(tf[ok], np.full(ok.sum(), x), hf[ok], color=col, lw=1.5 if x in (2, 8) else 1.0, zorder=3)
    for n, c, t in TOUCH[x]:
        assert abs(h[t - 8] - c) < 1e-12                               # the slice touches this path
        ax.scatter([t], [x], [c], s=10, color=hs.INK, depthshade=False, zorder=7)
    ax.scatter([T], [x], [walk(x)], s=16, color=hs.BLUE, depthshade=False, zorder=8)
for n, c, t in PATHS:                                                  # posts: each path along the walk
    if c > YMAX: continue
    named = n in COL or n == "1-2-4-6"
    ax.plot([t, t], [0, 8], [c, c], color=COL.get(n, hs.GREY if named else hs.LIGHT),
            lw=1.4 if named else 0.7, zorder=4)
ax.plot(np.full_like(w, T), w, [walk(x) for x in w], color=hs.BLUE, lw=2.6, zorder=6)   # the ridge, t = 14
yy, zz = np.meshgrid([0, 8], [0, YMAX])
ax.plot_surface(np.full_like(yy, T, dtype=float), yy, zz, color="#dce6f2", alpha=0.25, lw=0, zorder=0)
ax.set_xlim(8, 18); ax.set_ylim(0, 8); ax.set_zlim(0, YMAX)
ax.set_xticks([8, 10, 12, 14, 16, 18]); ax.set_yticks([0, 1, 2, 4, 6, 8])
ax.set_yticklabels(["0", "1", "2 | 0", "2", "4", "6"]); ax.set_zticks([0, 5, 10, 15, 20])
ax.set_xlabel("travel time t", labelpad=3); ax.set_ylabel("price μ, then penalty ρ", labelpad=7)
ax.set_zlabel("cost", labelpad=1)
ax.tick_params(labelsize=hs.FS_SMALL, pad=0)
for a in (ax.xaxis, ax.yaxis, ax.zaxis):
    a.pane.set_facecolor("white"); a.pane.set_edgecolor(hs.LIGHT)
    a._axinfo["grid"]["color"] = "#ececec"
ax.view_init(elev=20, azim=-62)
for n, c, t, dz in (("a", 5, 15, -1.6), ("b", 15, 10, 0.6), ("c", 13, 13, 0.6)):
    ax.text(t, 8.25, c + dz, n, color=COL[n], fontsize=hs.FS)
ax.text(T, 8.3, YMAX - 0.5, "t = 14", fontsize=hs.FS_SMALL, color=hs.BLUE)
out2 = sys.argv[2] if len(sys.argv) > 2 else "figC_view3d_v5.png"
fig.savefig(out2)
print("steps: L(0,1,2) = 3, 6, 7; z_AU(2; rho = 2, 4, 6) = 9, 11, 13; ridge 3 -> 7 -> 13 ->", out1, out2)
