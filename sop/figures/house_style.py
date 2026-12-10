"""One style for every figure of the paper (Version 6 figures).

Print size: Transportation Science text width, 6.5 in; fonts Times-like (STIX), as in the body text.
Colours: ink for structure, blue for the optimum or our bound, rust for the competing column or the incumbent,
grey for candidates not chosen. No red with green, no filled colour boxes, no circled numbers.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

WIDTH = 6.5                     # in, full text width
INK, BLUE, RUST = "#1a1a1a", "#1f4e9c", "#c0571b"
GREY, LIGHT, PALE = "#7f7f7f", "#c8c8c8", "#eeeeee"
TEAL, PURPLE, SAND = "#01665e", "#6a51a3", "#e3a248"
FS, FS_SMALL, FS_TINY = 9, 8, 7.5


def setup():
    plt.rcParams.update({
        "font.family": "STIXGeneral", "mathtext.fontset": "stix", "font.size": FS,
        "axes.labelsize": FS, "axes.titlesize": FS, "xtick.labelsize": FS_SMALL, "ytick.labelsize": FS_SMALL,
        "legend.fontsize": FS_SMALL, "legend.frameon": False, "axes.linewidth": 0.7,
        "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
        "axes.titleweight": "normal", "xtick.direction": "out", "ytick.direction": "out",
        "xtick.major.width": 0.7, "ytick.major.width": 0.7, "xtick.major.size": 3, "ytick.major.size": 3,
        "lines.linewidth": 1.2, "savefig.dpi": 400, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
        "pdf.fonttype": 42, "ps.fonttype": 42, "figure.facecolor": "white"})


def panel(ax, letter, x=-0.02, y=1.02):
    """Bold panel letter (a), (b), ... at the top left, outside the drawing."""
    ax.text(x, y, f"({letter})", transform=ax.transAxes, ha="left", va="bottom", fontsize=FS, weight="bold")


# ---------- networks ----------
R = 0.26      # node radius in data units, for networks drawn on an equal-aspect canvas


def node(ax, xy, label, kind="plain", r=R, fs=FS):
    """kind: plain (white), focus (yard or subunit of interest: light blue fill), end (origin/destination: bold ring)."""
    fc = {"plain": "white", "focus": "#dce6f2", "end": "white"}[kind]
    lw = {"plain": 0.8, "focus": 1.0, "end": 1.6}[kind]
    ax.add_patch(Circle(xy, r, fc=fc, ec=INK, lw=lw, zorder=4))
    ax.text(xy[0], xy[1], label, ha="center", va="center", fontsize=fs, zorder=5)


def arc(ax, p, q, color=GREY, lw=0.9, ls="-", rad=0.0, r=R, head=7, z=2, shrink_extra=0.0):
    """Directed arc from node centre p to node centre q, trimmed at the node circles."""
    pts = 72 / 2.54  # not used; shrink is given in points below
    a = FancyArrowPatch(p, q, arrowstyle=f"-|>,head_length={head*0.06:.2f},head_width={head*0.035:.2f}",
                        connectionstyle=f"arc3,rad={rad}", color=color, lw=lw, ls=ls, zorder=z,
                        shrinkA=0, shrinkB=0, mutation_scale=10)
    # trim by node radius: FancyArrowPatch shrinks in points, so convert data radius to points
    fig = ax.figure
    fig.canvas.draw_idle()
    x0, y0 = ax.transData.transform((0, 0)); x1, _ = ax.transData.transform((r + shrink_extra, 0))
    s = (x1 - x0) * 72 / fig.dpi
    a.shrinkA = a.shrinkB = s
    ax.add_patch(a)
    return a


def label_on(ax, xy, text, fs=FS_SMALL, color=INK, ha="center", va="center", bg=True, **kw):
    """Text on a link, on a white ground so the line does not cross it."""
    box = dict(boxstyle="round,pad=0.12", fc="white", ec="none") if bg else None
    return ax.text(xy[0], xy[1], text, fontsize=fs, color=color, ha=ha, va=va, bbox=box, zorder=6, **kw)


def canvas(width=WIDTH, height=2.6):
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_aspect("equal"); ax.axis("off")
    return fig, ax


# ---------- flow charts ----------
def box(ax, x, y, w, h, title, body=None, emph=False, fs=FS, fs_body=FS_SMALL):
    """Plain box: white, thin ink edge (thicker for our steps), title on the first line, body below."""
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.0,rounding_size=0.04",
                                fc="white", ec=INK, lw=1.2 if emph else 0.7, zorder=2))
    if body:
        ax.text(x, y + h * 0.18, title, ha="center", va="center", fontsize=fs, weight="bold", zorder=3)
        ax.text(x, y - h * 0.16, body, ha="center", va="center", fontsize=fs_body, zorder=3, linespacing=1.15)
    else:
        ax.text(x, y, title, ha="center", va="center", fontsize=fs, zorder=3)


def down(ax, p, q, text=None, color=INK, lw=0.8, rad=0.0, ls="-"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>,head_length=0.35,head_width=0.18", color=color, lw=lw,
                                 ls=ls, connectionstyle=f"arc3,rad={rad}", mutation_scale=10, zorder=1))
    if text:
        ax.text((p[0] + q[0]) / 2 + 0.05, (p[1] + q[1]) / 2, text, fontsize=FS_SMALL, va="center", ha="left")


# ---------------------------------------------------------------- V8.7: the paper's math type in figure text
# At savefig, every text of the figure whose whole string is a key of the JSON map named by FIGTEXT_MAP is replaced by
# its value (symbols set in math, the subscripts IP, LP, LR, AU upright, as in the paper's macros); with FIGTEXT_DUMP
# set, the texts of each saved figure are appended to that file. Without either variable nothing changes.
import os as _os, json as _json
if _os.environ.get("FIGTEXT_DUMP") or _os.environ.get("FIGTEXT_MAP"):
    import matplotlib.figure as _mfig
    import matplotlib.text as _mtext
    _MAP = _json.load(open(_os.environ["FIGTEXT_MAP"], encoding="utf-8")) if _os.environ.get("FIGTEXT_MAP") else {}
    _save = _mfig.Figure.savefig

    def _savefig(self, fname, *args, **kw):
        texts = [t for t in self.findobj(_mtext.Text) if t.get_text()]
        for t in texts:
            if t.get_text() in _MAP:
                t.set_text(_MAP[t.get_text()])
        if _os.environ.get("FIGTEXT_DUMP"):
            with open(_os.environ["FIGTEXT_DUMP"], "a", encoding="utf-8") as fh:
                fh.write(_json.dumps({"file": _os.path.basename(str(fname)),
                                      "texts": sorted({t.get_text() for t in texts})}, ensure_ascii=False) + "\n")
        return _save(self, fname, *args, **kw)
    _mfig.Figure.savefig = _savefig
