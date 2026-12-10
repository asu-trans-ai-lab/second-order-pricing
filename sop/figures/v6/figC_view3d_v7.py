"""Figure C in one 3D view (v7, 9 Dec 2026; v6 with the residual across and the stages and steps marked), drawn as Fig. 3(b) of Cheng, Liu, Lin and Zhou (2021, S3) and Fig. 5 of
Zhou, Tong, Chen, Tang and Zhou (2017, space-time-speed grid): one curve in a box, and its shadows on three walls.
Axes: travel time t across, the walk (price mu from 0 to 2 at rho = 0, then penalty rho from 0 to 8 at mu = 2) into
the page, cost up. Each path p is a line through the box: it starts at its own (t_p, c_p) and, along the walk, carries
its priced cost c_p + mu r, then its augmented cost c_p + 2 r + rho r^2 with its best integer slack.
The bound (thick) is the lowest path at each point of the walk: path 1-2-4-6 up to mu = 2/3, then a, then c from
rho = 6 on. Its three shadows:
  on the wall t = 8:   the bound against the walk, 3 -> 7 -> 13 (Steps 3 and 5 end to end);
  on the floor:        which path attains it, t* = 18 -> 15 -> 13;
  on the back wall:    the bound against the travel time of its path: it climbs at t = 18, then at t = 15 (a), and
                       ends at t = 13 (c).
Right: the three shadows as plane figures. Penalty rho r^2, no 1/2.
Usage: python3 figC_view3d_v6.py [out.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import house_style as hs
import matplotlib.pyplot as plt
hs.setup()

PATHS = [("1-2-4-6", 3, 18), ("a", 5, 15), ("c", 13, 13), ("1-2-4-5-6", 14, 14), ("b", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
T, MU, WMAX, ZMAX = 14, 2, 10, 20
COL = {"a": hs.BLUE, "b": hs.INK, "c": hs.RUST, "1-2-4-6": hs.GREY}


def cost(c, t, w):
    """a path's cost at the point w of the walk: priced (w <= 2, mu = w) or augmented (w > 2, rho = w - 2, mu = 2)."""
    mu, rho = (w, 0.0) if w <= 2 else (MU, w - 2)
    return min(c + mu * r + rho * r * r for r in range(t - T, t - T + 25))


W = np.linspace(0, WMAX, 1001)
Cp = {n: np.array([cost(c, t, w) for w in W]) for n, c, t in PATHS}
Z = np.min(np.vstack(list(Cp.values())), axis=0)
ARG = [min(PATHS, key=lambda p: (cost(p[1], p[2], w), -p[2]))[0] for w in W]   # ties: the later time first
TSTAR = np.array([dict((n, t) for n, c, t in PATHS)[a] for a in ARG])

# ---------- checks ----------
at = lambda w: int(round(w * 100))
assert abs(Z[at(0)] - 3) < 1e-9 and abs(Z[at(2)] - 7) < 1e-9 and abs(Z[at(8)] - 13) < 1e-9 and abs(Z[-1] - 13) < 1e-9
assert abs(Z[at(1)] - 6) < 1e-9 and abs(Z[at(5)] - 10) < 1e-9                 # mu = 1: 6;  rho = 3: 10
assert abs(cost(3, 18, 2 / 3) - cost(5, 15, 2 / 3)) < 1e-9                     # 1-2-4-6 and a tie at mu = 2/3
assert ARG[at(0.3)] == "1-2-4-6" and ARG[at(1.5)] == "a" and ARG[at(5)] == "a" and ARG[at(9)] == "c"
assert set(TSTAR) == {18, 15, 13}

# ---------- 3D ----------
fig = plt.figure(figsize=(hs.WIDTH, 3.9))
ax = fig.add_axes([-0.02, 0.02, 0.66, 0.96], projection="3d")
for n, c, t in PATHS:
    z = Cp[n]; ok = z <= ZMAX
    named = n in COL
    ax.plot(np.full(ok.sum(), t - T), W[ok], z[ok], color=COL.get(n, hs.LIGHT), lw=0.9 if named else 0.6, zorder=3)
    if c <= ZMAX:
        ax.scatter([t - T], [0], [c], s=9, color=COL.get(n, hs.GREY), depthshade=False, zorder=4)
# the bound, piece by piece on the path that attains it, with dotted jumps between paths
pieces = []
start = 0
for i in range(1, len(W) + 1):
    if i == len(W) or TSTAR[i] != TSTAR[start]:
        pieces.append((start, i)); start = i
for k, (i0, i1) in enumerate(pieces):
    ax.plot(TSTAR[i0:i1] - T, W[i0:i1], Z[i0:i1], color=hs.RUST, lw=2.6, zorder=6)
    if k:
        j = i0
        ax.plot([TSTAR[j - 1] - T, TSTAR[j] - T], [W[j], W[j]], [Z[j], Z[j]], color=hs.RUST, lw=1.0, ls=":", zorder=6)
# shadows on three walls
ax.plot(np.full_like(W, -6.0), W, Z, color=hs.BLUE, lw=1.3, ls="--", zorder=2)                # wall t = 8
ax.plot(TSTAR - T, W, np.zeros_like(W), color=hs.INK, lw=1.3, ls="-.", zorder=2)                # floor
ax.plot(TSTAR - T, np.full_like(W, WMAX), Z, color=hs.PURPLE, lw=1.3, ls=":", zorder=2)         # back wall
ax.set_xlim(-6, 4); ax.set_ylim(0, WMAX); ax.set_zlim(0, ZMAX)
ax.set_xticks([-6, -4, -2, 0, 2, 4]); ax.set_yticks([0, 1, 2, 4, 6, 8, 10])
ax.set_yticklabels(["0", "1", "2|0", "2", "4", "6", "8"]); ax.set_zticks([0, 5, 10, 15, 20])
ax.set_xlabel("residual r (minutes)", labelpad=2); ax.set_ylabel("price μ, then penalty ρ", labelpad=5)
ax.set_zlabel("")
ax.text2D(0.80, 0.86, "cost", transform=ax.transAxes, fontsize=hs.FS)
ax.tick_params(labelsize=hs.FS_TINY, pad=0)
for a in (ax.xaxis, ax.yaxis, ax.zaxis):
    a.pane.set_facecolor("#fbfbfb"); a.pane.set_edgecolor(hs.LIGHT)
    a._axinfo["grid"]["color"] = "#e6e6e6"
ax.view_init(elev=22, azim=-52)
for n, c, t, dz in (("a, +1", 5, 15, -1.9), ("b, −4", 15, 10, 0.7), ("c, −1", 13, 13, 0.7)):
    ax.text(t - T, 0, c + dz, n, color=COL[n[0]], fontsize=hs.FS_SMALL)
# stages on the floor, steps on the ridge
ax.text(-3.5, 0.2, 0.3, "stage 1: μ", fontsize=hs.FS_SMALL, color=hs.INK, zdir="y")
ax.text(-3.5, 4.0, 0.3, "stage 2: ρ", fontsize=hs.FS_SMALL, color=hs.INK, zdir="y")
ax.plot([-6, 4], [2, 2], [0, 0], color=hs.GREY, lw=0.6, ls=":")
for x, lab, dx in ((0, "μ = 0", 0.3), (2, "μ = 2", -2.4), (8, "ρ = 6", 0.3)):
    ax.scatter([TSTAR[at(x)] - T], [x], [Z[at(x)]], s=18, color=hs.RUST, depthshade=False, zorder=9)
    ax.text(TSTAR[at(x)] - T + dx, x, Z[at(x)] + 1.0, lab, fontsize=hs.FS_SMALL, color=hs.INK)

# ---------- the three shadows as plane figures ----------
r1 = fig.add_axes([0.73, 0.70, 0.25, 0.25])
r2 = fig.add_axes([0.73, 0.385, 0.25, 0.25])
r3 = fig.add_axes([0.73, 0.07, 0.25, 0.25])
for n, c, t in PATHS:
    r1.plot(W, Cp[n], color=COL.get(n, hs.LIGHT), lw=0.6 if n in COL else 0.4, zorder=1)
r1.plot(W, Z, color=hs.BLUE, lw=1.4, ls="--", zorder=3)
r1.axvline(2, color=hs.GREY, lw=0.5, ls=":")
r1.set_xlim(0, WMAX); r1.set_ylim(0, ZMAX); r1.set_xticks([0, 2, 6, 10]); r1.set_xticklabels(["0", "2|0", "4", "8"])
r1.set_ylabel("cost", fontsize=hs.FS_TINY, labelpad=1); r1.set_xlabel("μ, then ρ", fontsize=hs.FS_TINY, labelpad=1)
for n, c, t in PATHS:
    r2.plot(t - T, c, "o", ms=2.6, color=COL.get(n, hs.LIGHT), zorder=3)
r2.plot(TSTAR - T, Z, color=hs.PURPLE, lw=1.4, ls=":", zorder=2)
r2.axvline(0, color=hs.INK, lw=0.5, ls="--")
r2.set_xlim(-6.5, 4.6); r2.set_ylim(0, ZMAX); r2.set_xticks([-6, -1, 0, 1, 4])
r2.set_ylabel("cost", fontsize=hs.FS_TINY, labelpad=1); r2.set_xlabel("residual r", fontsize=hs.FS_TINY, labelpad=1)
r3.plot(W, TSTAR - T, color=hs.INK, lw=1.4, ls="-.")
r3.axvline(2, color=hs.GREY, lw=0.5, ls=":")
r3.set_xlim(0, WMAX); r3.set_ylim(-2, 5); r3.set_yticks([-1, 1, 4])
r3.set_xticks([0, 2, 6, 10]); r3.set_xticklabels(["0", "2|0", "4", "8"])
r3.set_ylabel("r of the path", fontsize=hs.FS_TINY, labelpad=1); r3.set_xlabel("μ, then ρ", fontsize=hs.FS_TINY, labelpad=1)
for r in (r1, r2, r3):
    r.tick_params(labelsize=hs.FS_TINY, pad=1)
out = sys.argv[1] if len(sys.argv) > 1 else "figC_view3d_v7.png"
fig.savefig(out)
print("bound 3 -> 7 -> 13 along the walk; attained by 1-2-4-6 (t=18), a (t=15), c (t=13) ->", out)
