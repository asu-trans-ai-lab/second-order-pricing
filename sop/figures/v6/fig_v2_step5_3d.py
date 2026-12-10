"""Two 3D candidates for Picture 5 of "Example 1 in Five Pictures" (9 Dec 2026). Paths L (late), L' (very late),
E (early), O (optimal). Penalty rho r^2, no 1/2; integer slack s >= 0.
 A  the bent ruler as a bowl: residual r across, penalty rho into the page (at mu = 2), cost up. Each path is a post
    along rho at its (r, cost); the ruler at rho = 0, 2, 4, 6 is drawn in its own slice; its height on the deadline
    climbs 7, 9, 11, 13.
 B  the bound as a landscape: price mu across, penalty rho into the page, bound up. The walk goes along mu at rho = 0
    (3, 6, 7), then along rho at mu = 2 (9, 11, 13); the plateau at 13 is z_IP. Arrows show the direction of each stage.
Usage: python3 fig_v2_step5_3d.py OUTDIR"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import house_style as hs
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from mpl_toolkits.mplot3d import proj3d


class Arrow3D(FancyArrowPatch):
    """an arrow between two 3D points, drawn as a 2D arrow after projection"""
    def __init__(self, xs, ys, zs, *args, **kwargs):
        super().__init__((0, 0), (0, 0), *args, **kwargs)
        self._verts3d = xs, ys, zs

    def do_3d_projection(self, renderer=None):
        xs, ys, zs = proj3d.proj_transform(*self._verts3d, self.axes.M)
        self.set_positions((xs[0], ys[0]), (xs[1], ys[1]))
        return np.min(zs)


hs.setup()

PATHS = [("L′", 3, 18), ("L", 5, 15), ("O", 13, 13), ("1-2-4-5-6", 14, 14), ("E", 15, 10),
         ("1-3-4-6", 16, 17), ("1-3-2-4-5-6", 24, 9), ("1-3-5-6", 24, 8), ("1-3-4-5-6", 27, 13)]
T, ZLP, ZIP = 14, 7, 13
COL = {"L": hs.BLUE, "E": hs.INK, "O": hs.RUST, "L′": hs.PURPLE}
OUT = sys.argv[1] if len(sys.argv) > 1 else "."


def bound(mu, rho):
    return min(c + mu * r + rho * r * r for _, c, t in PATHS for r in range(t - T, t - T + 25))


# checks: the walk, the plateau, and the bent rulers
assert [bound(m, 0) for m in (0, 1, 2)] == [3, 6, 7] and [bound(2, r) for r in (2, 4, 6, 8)] == [9, 11, 13, 13]
assert max(bound(m, r) for m in np.linspace(0, 3, 31) for r in np.linspace(0, 8, 33)) == ZIP
for rho in (2, 4, 6):
    z = bound(2, rho)
    for _, c, t in PATHS:                               # every dot lies on or above the bent ruler
        r = t - T
        assert c >= (z - 2 * r - rho * r * r if r > 0 else z) - 1e-9


def floor_box(ax, xs, ys, zmax):
    ax.set_xlim(*xs); ax.set_ylim(*ys); ax.set_zlim(0, zmax)
    for a in (ax.xaxis, ax.yaxis, ax.zaxis):
        a.pane.set_facecolor((1, 1, 1, 0)); a.pane.set_edgecolor(hs.LIGHT)
        a._axinfo["grid"].update(color="#e6e6e6", linewidth=0.5)
    ax.tick_params(labelsize=hs.FS_SMALL, pad=0)


# ---------- A: the bent ruler as a bowl ----------
fig = plt.figure(figsize=(5.4, 4.4))
ax = fig.add_subplot(projection="3d", computed_zorder=False)
RMIN, RMAX, PMAX, ZMAX = -6, 4.5, 8, 20
floor_box(ax, (RMIN, RMAX), (0, PMAX), ZMAX)
rr = np.linspace(RMIN, RMAX, 400)
for rho, col, lw, ls in ((0, hs.GREY, 1.0, "-"), (2, hs.GREY, 0.9, ":"), (4, hs.GREY, 0.9, "--"), (6, hs.BLUE, 1.8, "-")):
    z = bound(2, rho)
    zz = z - 2 * rr if rho == 0 else np.where(rr > 0, z - 2 * rr - rho * rr ** 2, z)
    ok = (zz >= 0) & (zz <= ZMAX)
    ax.plot(rr[ok], np.full(ok.sum(), rho), zz[ok], color=col, lw=lw, ls=ls, zorder=4)
for n, c, t in PATHS:                                     # each path is a post along rho
    if n in COL:
        ax.plot([t - T] * 2, [0, PMAX], [c, c], color=COL[n], lw=0.9, zorder=3)
        ax.scatter([t - T], [0], [c], color=COL[n], s=14, depthshade=False, zorder=5)
ax.plot([0, 0], [0, PMAX], [ZIP, ZIP], color=hs.RUST, lw=0.9, ls="--", zorder=3)   # O on its slack
rho = np.linspace(0, PMAX, 161)
climb = np.array([bound(2, x) for x in rho])
ax.plot(np.zeros_like(rho), rho, climb, color=hs.RUST, lw=2.2, zorder=6)            # the bound on the deadline
for x in (2, 4, 6):
    ax.scatter([0], [x], [bound(2, x)], color=hs.RUST, s=16, depthshade=False, zorder=7)
ax.plot([0, 0], [0, PMAX], [0, 0], color=hs.INK, lw=0.7, ls="--")                     # deadline on the floor
ax.text(1.2, 0, 4.0, "L (+1)", color=hs.BLUE, fontsize=hs.FS_SMALL)
ax.text(4.0, 0, 1.2, "L′ (+4)", color=hs.PURPLE, fontsize=hs.FS_SMALL, ha="center")
ax.text(-4.0, 0, 16.2, "E (−4)", color=hs.INK, fontsize=hs.FS_SMALL, ha="center")
ax.text(-1.0, 0, 14.0, "O (−1)", color=hs.RUST, fontsize=hs.FS_SMALL, ha="center")
for rho, z in ((0, 19.6), (6, 13.4)):
    ax.text(RMIN, rho, z, f"ρ = {rho}", color=hs.BLUE if rho == 6 else hs.GREY, fontsize=hs.FS_SMALL, va="bottom")
ax.text(0.3, 0, 6.0, "7: L = E", color=hs.RUST, fontsize=hs.FS_SMALL)
ax.text(1.0, 6.5, 15.2, "13: L = O", color=hs.RUST, fontsize=hs.FS_SMALL)
ax.set_xlabel("minutes over the limit, r", labelpad=0)
ax.set_ylabel("penalty ρ at μ = 2", labelpad=0)
ax.set_zlabel("cost", labelpad=-2)
ax.set_xticks([-6, -4, -2, 0, 2, 4]); ax.set_yticks([0, 2, 4, 6, 8]); ax.set_zticks([0, 7, 13, 20])
ax.view_init(elev=18, azim=-62)
fig.savefig(os.path.join(OUT, "v2r4_step5_3dA.png")); plt.close(fig)

# ---------- B: the bound as a landscape ----------
fig = plt.figure(figsize=(5.4, 4.4))
ax = fig.add_subplot(projection="3d", computed_zorder=False)
MMAX, PMAX, ZMAX = 3, 8, 14
floor_box(ax, (0, MMAX), (0, PMAX), ZMAX)
M, P = np.meshgrid(np.linspace(0, MMAX, 31), np.linspace(0, PMAX, 41))
Z = np.vectorize(bound)(M, P)
ax.plot_surface(M, P, Z, color="#dce6f2", edgecolor="#9fb3cf", linewidth=0.3, alpha=0.75, shade=False, zorder=1)
mu = np.linspace(0, 2, 81)
ax.plot(mu, np.zeros_like(mu), [bound(m, 0) for m in mu], color=hs.BLUE, lw=2.4, zorder=6)          # stage 1
rho = np.linspace(0, PMAX, 161)
ax.plot(np.full_like(rho, 2), rho, [bound(2, x) for x in rho], color=hs.RUST, lw=2.4, zorder=6)      # stage 2
for m in (0, 1, 2):
    ax.scatter([m], [0], [bound(m, 0)], color=hs.BLUE, s=16, depthshade=False, zorder=7)
# arrows: stage 1 runs to z_LP, stage 2 runs to z_IP (on L's line, slope 1 in both)
assert bound(1.3, 0) == 6.3 and bound(1.9, 0) == 6.9 and bound(2, 4.4) == 11.4 and bound(2, 5.8) == 12.8
for xs, ys, zs, col in (((1.3, 1.9), (0, 0), (6.3, 6.9), hs.BLUE), ((2, 2), (4.4, 5.8), (11.4, 12.8), hs.RUST)):
    ax.add_artist(Arrow3D(xs, ys, zs, arrowstyle="-|>,head_length=0.5,head_width=0.25", mutation_scale=9,
                          color=col, lw=2.4, zorder=8))
for x in (2, 4, 6):
    ax.scatter([2], [x], [bound(2, x)], color=hs.RUST, s=16, depthshade=False, zorder=7)
ax.text(2.1, -0.4, 5.2, "$z_{LP}$ = 7: L = E", color=hs.BLUE, fontsize=hs.FS_SMALL, zorder=8)
ax.text(2.3, 7.6, 14.6, "$z_{IP}$ = 13: L = O", color=hs.RUST, fontsize=hs.FS_SMALL, zorder=8)
ax.text(0.5, -0.4, 2.0, "stage 1: price", color=hs.BLUE, fontsize=hs.FS_SMALL, zorder=8)
ax.text(2.18, 0.9, 6.9, "stage 2: second-order penalty", zdir=(0, 1, 1), color=hs.RUST, fontsize=hs.FS_SMALL, zorder=8)
ax.set_xlabel("price μ", labelpad=0); ax.set_ylabel("penalty ρ", labelpad=0); ax.set_zlabel("bound", labelpad=-2)
ax.set_xticks([0, 1, 2, 3]); ax.set_yticks([0, 2, 4, 6, 8]); ax.set_zticks([0, 3, 7, 13])
ax.view_init(elev=26, azim=-58)
fig.savefig(os.path.join(OUT, "v2r4_step5_3dB.png")); plt.close(fig)
print("two 3D candidates for Picture 5 ->", OUT)
