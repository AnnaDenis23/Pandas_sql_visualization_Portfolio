"""One visual language for every notebook and report."""

import matplotlib
import matplotlib.pyplot as plt

PALETTE = {
    "primary": "#2E5AAC",
    "accent": "#E4572E",
    "positive": "#2A9D8F",
    "negative": "#C1443C",
    "muted": "#8C8C8C",
    "grid": "#D9D9D9",
    "background": "#FFFFFF",
}

GROUP_COLORS = {"test": PALETTE["primary"], "control": PALETTE["muted"]}

FIGSIZE = (10, 5)
DPI = 120
PLOTLY_TEMPLATE = "plotly_white"


def apply_theme() -> None:
    """Set matplotlib defaults once per session."""
    matplotlib.rcParams.update(
        {
            "figure.figsize": FIGSIZE,
            "figure.dpi": DPI,
            "figure.facecolor": PALETTE["background"],
            "axes.facecolor": PALETTE["background"],
            "axes.edgecolor": PALETTE["grid"],
            "axes.labelcolor": "#333333",
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.grid": True,
            "grid.color": PALETTE["grid"],
            "grid.linewidth": 0.6,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "lines.linewidth": 2,
            "font.size": 10,
            "legend.frameon": False,
        }
    )
    plt.close("all")
