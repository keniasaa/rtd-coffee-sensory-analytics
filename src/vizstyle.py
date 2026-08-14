"""
vizstyle.py
===========
Single source of truth for the appearance of every figure in this project.

Principles applied:
- Identity is carried by CATEGORICAL colour (max 3 slots), not by order/ranking.
- Magnitude uses a single-hue ramp (blue, light -> dark).
- Polarity (negative/positive correlation) uses a diverging blue <-> red scale
  with a neutral grey midpoint.
- Grid and axes are recessive; direct labels are used so that identity never
  depends on colour alone.
- Every figure has a matching CSV table in outputs/tables (the table view).
"""

import matplotlib as mpl
from matplotlib.colors import LinearSegmentedColormap

# --- chrome & ink -------------------------------------------------------------
SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"

# --- categorical (fixed slot order, never cycled) -----------------------------
SERIES = ["#2a78d6", "#eb6834", "#1baf7a"]
BENCHMARK = SERIES[0]   # competitor products already on the market
PROTOTYPE = SERIES[1]   # client prototypes
VECTOR = INK_2          # attribute arrows = chrome, not a series

# --- sequential (magnitude) ---------------------------------------------------
BLUE_RAMP = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
SEQ_BLUE = LinearSegmentedColormap.from_list("seq_blue", BLUE_RAMP)

# --- diverging (polarity) -----------------------------------------------------
DIVERGING = LinearSegmentedColormap.from_list(
    "blue_gray_red",
    ["#0d366b", "#256abf", "#9ec5f4", "#f0efec", "#f0a3a3", "#d03b3b", "#8f1f1f"],
)


def apply_style() -> None:
    mpl.rcParams.update(
        {
            "figure.facecolor": SURFACE,
            "axes.facecolor": SURFACE,
            "savefig.facecolor": SURFACE,
            "savefig.dpi": 200,
            "savefig.bbox": "tight",
            "font.family": "sans-serif",
            "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
            "font.size": 10,
            "text.color": INK,
            "axes.edgecolor": AXIS,
            "axes.labelcolor": INK_2,
            "axes.titlecolor": INK,
            "axes.titlesize": 12,
            "axes.titleweight": "semibold",
            "axes.titlelocation": "left",
            "axes.titlepad": 30,
            "axes.axisbelow": True,
            "axes.labelsize": 10,
            "axes.linewidth": 0.9,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "grid.color": GRID,
            "grid.linewidth": 0.8,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "xtick.labelcolor": INK_2,
            "ytick.labelcolor": INK_2,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "legend.frameon": False,
            "legend.fontsize": 9,
            "lines.linewidth": 2.0,
            "lines.markersize": 8,
        }
    )


def subtitle(ax, text: str) -> None:
    """Small subtitle beneath the title: used to carry the 'so what'."""
    ax.annotate(
        text,
        xy=(0, 1.0),
        xytext=(0, 6),
        xycoords="axes fraction",
        textcoords="offset points",
        color=INK_2,
        fontsize=9.5,
        va="bottom",
        ha="left",
    )
