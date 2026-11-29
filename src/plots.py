"""Shared plotting style and save helpers.

Every figure in this project is produced through this module so that the eight
report figures share one visual language (font sizes, palette, figure size,
DPI, grid, spines). Notebooks should not call ``plt.savefig`` directly.

Typical use from a notebook
---------------------------
    import sys, pathlib
    sys.path.append(str(pathlib.Path.cwd().parent))   # run jupyter from the repo root

    import matplotlib.pyplot as plt
    import src.plots as P

    fig, ax = P.plot_series(hour_df["dteday"], hour_df["cnt"], ylabel="Hourly rentals")
    P.save(fig, "fig01_demand_timeline")

`import src.plots` applies the style immediately, so any figure you create
afterwards already looks right.

Run ``python src/plots.py`` to render a test figure and confirm the module works.
"""

from __future__ import annotations

from pathlib import Path

import sys

import matplotlib

# In a plain script we render straight to a file and never open a window.
# Inside Jupyter / IPython we leave the backend the kernel already chose, so
# figures still display inline in the notebook.
if "ipykernel" not in sys.modules and not hasattr(sys, "ps1"):
    matplotlib.use("Agg")

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[1]
FIGURE_DIR = REPO_ROOT / "results" / "figures"

# --------------------------------------------------------------------------
# Palette and constants
# --------------------------------------------------------------------------

# One colour per role, used consistently across all figures.
PALETTE = {
    "primary": "#2E5C8A",    # main series, model of interest
    "secondary": "#B4622A",  # comparison series
    "tertiary": "#2F6F53",   # third series
    "muted": "#8A8A8A",      # baselines and reference lines
    "accent": "#A8322E",     # highlights, warnings, split boundaries
    "shade": "#4B2E5A",      # shaded regions
}

COLOR_CYCLE = [
    PALETTE["primary"],
    PALETTE["secondary"],
    PALETTE["tertiary"],
    PALETTE["muted"],
]

FIG_SIZE = (6.0, 4.0)
FIG_SIZE_WIDE = (9.0, 3.6)
DPI_SCREEN = 110
DPI_EXPORT = 300


def apply_style() -> None:
    """Set rcParams for the whole project. Called on import."""
    plt.rcParams.update(
        {
            "figure.figsize": FIG_SIZE,
            "figure.dpi": DPI_SCREEN,
            "savefig.dpi": DPI_EXPORT,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.05,
            "font.size": 10,
            "font.family": "sans-serif",
            # Per-glyph fallback: Latin from Segoe UI, CJK from Microsoft YaHei.
            "font.sans-serif": ["Segoe UI", "Microsoft YaHei", "DejaVu Sans"],
            "axes.unicode_minus": False,
            "axes.titlesize": 11,
            "axes.titleweight": "semibold",
            "axes.titlepad": 8,
            "axes.labelsize": 10,
            "axes.labelcolor": "#333333",
            "axes.edgecolor": "#BFBFBF",
            "axes.linewidth": 0.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.axisbelow": True,
            "axes.prop_cycle": plt.cycler(color=COLOR_CYCLE),
            "grid.color": "#E6E6E6",
            "grid.linewidth": 0.7,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "xtick.color": "#555555",
            "ytick.color": "#555555",
            "legend.fontsize": 9,
            "legend.frameon": False,
            "lines.linewidth": 1.4,
            "lines.markersize": 4,
        }
    )


apply_style()


# --------------------------------------------------------------------------
# Save
# --------------------------------------------------------------------------


def save(fig: Figure, name: str, *, dpi: int = DPI_EXPORT, close: bool = False) -> Path:
    """Save ``fig`` to ``results/figures/<name>.png`` and return the path.

    A ``.png`` suffix is added when missing, so ``save(fig, "fig04_model_comparison")``
    and ``save(fig, "fig04_model_comparison.png")`` behave the same.
    """
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    path = Path(name)
    if path.suffix.lower() != ".png":
        path = path.with_suffix(".png")
    out = FIGURE_DIR / path.name
    fig.savefig(out, dpi=dpi, bbox_inches="tight", facecolor="white")
    if close:
        plt.close(fig)
    return out


def close_all() -> None:
    """Close every open figure. Handy at the end of a notebook."""
    plt.close("all")


# --------------------------------------------------------------------------
# Figure helpers
# --------------------------------------------------------------------------


def new_figure(nrows: int = 1, ncols: int = 1, *, wide: bool = False, **kwargs):
    """Create a figure with the project's default size."""
    figsize = FIG_SIZE_WIDE if wide else FIG_SIZE
    fig, axes = plt.subplots(nrows, ncols, figsize=figsize, **kwargs)
    return fig, axes


def plot_series(
    x,
    y,
    *,
    ax: Axes | None = None,
    label: str | None = None,
    color: str | None = None,
    shade: tuple | None = None,
    shade_label: str | None = None,
    vline=None,
    vline_label: str | None = None,
    xlabel: str | None = None,
    ylabel: str | None = None,
    title: str | None = None,
    date_axis: bool = True,
) -> tuple[Figure, Axes]:
    """Line plot with optional shaded region and vertical reference line.

    ``shade`` is ``(start, end)`` in the same units as ``x``; ``vline`` is a
    single position. Both are useful for marking the cold-start period and the
    train/holdout boundary.
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=FIG_SIZE)
    else:
        fig = ax.figure

    ax.plot(x, y, color=color or PALETTE["primary"], linewidth=1.0, label=label)

    if shade is not None:
        ax.axvspan(shade[0], shade[1], color=PALETTE["shade"], alpha=0.10,
                   label=shade_label, zorder=0)

    if vline is not None:
        ax.axvline(vline, color=PALETTE["accent"], linestyle="--", linewidth=1.2,
                   label=vline_label)

    if date_axis:
        locator = mdates.AutoDateLocator()
        ax.xaxis.set_major_locator(locator)
        ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))

    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title)
    if label or shade_label or vline_label:
        ax.legend(loc="best")
    return fig, ax


def plot_bar(
    labels,
    values,
    *,
    errors=None,
    ax: Axes | None = None,
    baseline: float | None = None,
    baseline_label: str | None = None,
    colors=None,
    value_fmt: str = "{:.1f}",
    rotate: int = 0,
    xlabel: str | None = None,
    ylabel: str | None = None,
    title: str | None = None,
) -> tuple[Figure, Axes]:
    """Vertical bar chart with optional error bars and a horizontal reference line."""
    if ax is None:
        fig, ax = plt.subplots(figsize=FIG_SIZE)
    else:
        fig = ax.figure

    positions = np.arange(len(labels))
    if colors is None:
        colors = [PALETTE["primary"]] * len(labels)

    ax.bar(
        positions,
        values,
        yerr=errors,
        color=colors,
        edgecolor="white",
        linewidth=0.8,
        capsize=3 if errors is not None else 0,
        error_kw={"elinewidth": 1.0, "ecolor": "#444444"},
    )

    for pos, val in zip(positions, values):
        # anchor the label on top of the error bar, not inside it
        top = val if errors is None else val + errors[pos]
        ax.annotate(value_fmt.format(val), (pos, top), textcoords="offset points",
                    xytext=(0, 5), ha="center", fontsize=8, color="#333333",
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))

    headroom = max(v + (errors[i] if errors is not None else 0) for i, v in enumerate(values))
    if min(values) >= 0:
        ax.set_ylim(0, headroom * 1.14)

    if baseline is not None:
        ax.axhline(baseline, color=PALETTE["muted"], linestyle=":", linewidth=1.2,
                   label=baseline_label)

    ax.set_xticks(positions)
    ax.set_xticklabels(labels, rotation=rotate, ha="right" if rotate else "center")
    ax.set_axisbelow(True)
    ax.grid(axis="x", visible=False)

    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title)
    if baseline_label:
        ax.legend(loc="upper right", frameon=True, framealpha=0.9,
                  facecolor="white", edgecolor="none")
    return fig, ax


def plot_heatmap(
    matrix,
    row_labels,
    col_labels,
    *,
    ax: Axes | None = None,
    cmap: str = "YlGnBu",
    annotate: bool = True,
    fmt: str = "{:.0f}",
    cbar_label: str | None = None,
    xlabel: str | None = None,
    ylabel: str | None = None,
    title: str | None = None,
) -> tuple[Figure, Axes]:
    """Heatmap with row/column labels and an optional colour-bar label.

    ``matrix`` must have shape ``(len(row_labels), len(col_labels))``.
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(7.0, 4.2))
    else:
        fig = ax.figure

    data = np.asarray(matrix, dtype=float)
    image = ax.imshow(data, aspect="auto", cmap=cmap, origin="lower")

    ax.set_xticks(np.arange(len(col_labels)))
    ax.set_xticklabels(col_labels)
    ax.set_yticks(np.arange(len(row_labels)))
    ax.set_yticklabels(row_labels)
    ax.grid(False)

    if annotate:
        threshold = (np.nanmin(data) + np.nanmax(data)) / 2
        for i in range(data.shape[0]):
            for j in range(data.shape[1]):
                ax.text(j, i, fmt.format(data[i, j]), ha="center", va="center",
                        fontsize=7, color="white" if data[i, j] > threshold else "#222222")

    bar = fig.colorbar(image, ax=ax, pad=0.02)
    if cbar_label:
        bar.set_label(cbar_label, fontsize=9)

    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title)
    return fig, ax


def caption(text: str, ax: Axes | None = None, *, y: float = -0.22) -> None:
    """Attach a one-line, conclusion-style note underneath a figure.

    Report figures should not rely on the surrounding paragraph to say what
    they show; the note written here becomes the figure caption.
    """
    target = ax if ax is not None else plt.gca()
    target.annotate(text, xy=(0.5, y), xycoords="axes fraction", ha="center",
                    va="top", fontsize=8, color="#555555", wrap=True)


# --------------------------------------------------------------------------
# Self-test:  python src/plots.py
# --------------------------------------------------------------------------

if __name__ == "__main__":
    x = np.arange(24 * 14)
    y = 100 + 80 * np.sin(2 * np.pi * x / 24) + np.random.default_rng(0).normal(0, 12, x.size)

    fig, ax = plot_series(x, y, ylabel="Hourly rentals (test)", xlabel="Hour index",
                          title="self-test", date_axis=False)
    path = save(fig, "_selftest_plots_module", close=True)
    print("wrote", path)

    fig, ax = plot_bar(["naive", "ridge", "tree", "forest"], [312.0, 288.0, 271.0, 254.0],
                       errors=[12, 10, 9, 8], baseline=312.0,
                       baseline_label="seasonal naive", ylabel="MAE", title="self-test")
    path = save(fig, "_selftest_plots_bar", close=True)
    print("wrote", path)
