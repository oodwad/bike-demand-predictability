"""Build the Section 4.1 exploratory figures (Fig. 1-3) for Role D.

Runs on Role A's package unchanged: imports src.data, config.yaml and the
team's src/plots.py by file path, because both packages are named `src`.

    python run_role_d.py
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
# Works both in the shared repo (scripts at the root) and in a standalone copy.
REPO = HERE.parent / "bike-demand-predictability"
if not (REPO / "src" / "plots.py").is_file():
    REPO = HERE

# Team plotting module, loaded by path so its `src` package does not collide.
_spec = importlib.util.spec_from_file_location("project_plots", REPO / "src" / "plots.py")
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

import matplotlib.pyplot as plt  # noqa: E402  (after the shared style is applied)

P.FIGURE_DIR = HERE / "results" / "figures"

sys.path.insert(0, str(HERE))
from src.data import TARGETS, WEATHER, acquire, clean_hourly, load_config  # noqa: E402

CFG = load_config()
HOLDOUT = pd.Timestamp(CFG["forecast"]["holdout_start"])
TRAIN = pd.Timestamp(CFG["forecast"]["train_start"])

WEEKDAY_ORDER = [1, 2, 3, 4, 5, 6, 0]
WEEKDAY_LABELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def load():
    """Return Role A's cleaned hourly grid and the daily check table."""
    raw, daily = acquire(HERE / "data" / "raw", CFG)
    return clean_hourly(raw, CFG), daily


def development(hourly):
    """Observed hours of the development period; the holdout is never summarised."""
    frame = hourly.loc[(hourly.index >= TRAIN) & (hourly.index < HOLDOUT)]
    return frame.loc[frame.observed]


# ------------------------------------------------------------------ Fig. 1
def fig1(hourly):
    daily_mean = hourly.cnt.resample("D").mean()
    trend = daily_mean.rolling(28, min_periods=14, center=True).mean()

    fig, ax = P.plot_series(
        daily_mean.index, daily_mean.values,
        color=P.PALETTE["primary"], label="Daily mean of hourly rentals",
        ylabel="Hourly rentals (count)",
    )
    ax.lines[0].set_linewidth(0.7)
    ax.lines[0].set_alpha(0.45)
    ax.plot(trend.index, trend.values, color=P.PALETTE["primary"], linewidth=1.8,
            label="28-day centred mean")

    # The full series is drawn so the evaluation period is visible, but no
    # statistic in Section 4.1 is computed on the shaded holdout.
    ax.axvspan(pd.Timestamp("2011-01-01"), TRAIN, color=P.PALETTE["shade"],
               alpha=0.16, zorder=0, label="Warm-up (not used for training)")
    ax.axvspan(HOLDOUT, daily_mean.index[-1], color=P.PALETTE["accent"], alpha=0.07,
               zorder=0, label="Holdout (Oct-Dec 2012)")
    ax.axvline(HOLDOUT, color=P.PALETTE["accent"], linestyle="--", linewidth=1.1)

    ax.set_xlim(daily_mean.index[0], daily_mean.index[-1])
    ax.set_ylim(0, np.nanmax(daily_mean.values) * 1.30)
    ax.legend(loc="upper left", ncol=2, frameon=True, framealpha=0.92,
              facecolor="white", edgecolor="none")
    ax.set_title("Daily mean demand, January 2011 to December 2012")
    return P.save(fig, "fig01_demand_timeline", close=True)


# ------------------------------------------------------------------ Fig. 2
def fig2(hourly):
    dev = development(hourly)
    grid = dev.pivot_table(index="weekday", columns="hr", values="cnt", aggfunc="mean")

    # plot_heatmap draws with origin="lower", so reverse the rows to read Mon -> Sun.
    fig, ax = P.plot_heatmap(
        grid.loc[WEEKDAY_ORDER].to_numpy()[::-1], WEEKDAY_LABELS[::-1],
        [str(hour) for hour in range(24)],
        annotate=False, cmap="YlGnBu", cbar_label="Mean hourly rentals",
        xlabel="Hour of day (start of hour)",
    )
    ax.set_title("Mean demand by hour of day and weekday")
    return P.save(fig, "fig02_hour_weekday_heatmap", close=True)


# ------------------------------------------------------------------ Fig. 3
def _decile_curve(frame, column, bins=10):
    data = frame[[column, "cnt"]].dropna()
    edges = np.unique(np.quantile(data[column], np.linspace(0, 1, bins + 1)))
    edges[0] -= 1e-9
    edges[-1] += 1e-9
    label = pd.cut(data[column], edges, labels=False, include_lowest=True)
    grouped = data.groupby(label, observed=True).cnt
    return (data.groupby(label, observed=True)[column].mean(),
            grouped.mean(), grouped.sem())


def fig3(hourly):
    dev = development(hourly).copy()
    # Use the weather of the preceding hour, matching the model's information set.
    for column in WEATHER:
        dev[column] = hourly[column].shift(1).loc[dev.index]

    panels = [("temp", "Temperature"), ("hum", "Relative humidity"),
              ("windspeed", "Wind speed")]
    fig, axes = plt.subplots(1, 3, figsize=(8.8, 3.7), sharey=True)
    for ax, (column, label) in zip(axes, panels):
        centre, mean, sem = _decile_curve(dev, column)
        ax.plot(centre, mean, color=P.PALETTE["primary"], marker="o", linewidth=1.4)
        ax.fill_between(centre, mean - 1.96 * sem, mean + 1.96 * sem,
                        color=P.PALETTE["primary"], alpha=0.16, linewidth=0)
        ax.set_title(label)
        ax.set_xlabel(f"{label} (normalized units)")
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Mean hourly rentals")
    fig.suptitle("Demand against weather in the preceding hour, deciles of the development period",
                 fontsize=11, y=1.02)
    fig.tight_layout()
    return P.save(fig, "fig03_weather_response", close=True)


# ------------------------------------------------------------------ numbers
def summary(hourly):
    """Print every number quoted in Section 4.1."""
    dev = development(hourly)
    monthly = dev.cnt.resample("ME").mean()

    print(f"observed hours: {len(hourly.observed)} grid, {int(hourly.observed.sum()):,} observed, "
          f"{int((~hourly.observed).sum())} missing")
    print(f"monthly mean range: {monthly.min():.1f} ({monthly.idxmin():%b %Y}) to "
          f"{monthly.max():.1f} ({monthly.idxmax():%b %Y})")

    early = dev.loc[dev.index.month <= 9]
    y11 = early.loc[early.index.year == 2011].cnt.mean()
    y12 = early.loc[early.index.year == 2012].cnt.mean()
    print(f"Jan-Sep mean: 2011 {y11:.1f} | 2012 {y12:.1f} | ratio {y12 / y11:.2f}")

    work = dev.loc[dev.workingday.eq(1)].groupby("hr").cnt.mean()
    rest = dev.loc[dev.workingday.eq(0)].groupby("hr").cnt.mean()
    print(f"working-day peak {work.idxmax()}:00 = {work.max():.1f} | "
          f"non-working peak {rest.idxmax()}:00 = {rest.max():.1f}")

    for column, label in [("temp", "temperature"), ("hum", "humidity"),
                          ("windspeed", "wind speed")]:
        centre, mean, _ = _decile_curve(dev.assign(
            **{column: hourly[column].shift(1).loc[dev.index]}), column)
        print(f"{label} deciles: {mean.iloc[0]:.0f} -> {mean.iloc[-1]:.0f} rentals/hour")

    lagged = {column: dev.cnt.corr(hourly[column].shift(1).loc[dev.index])
              for column in WEATHER + ["weathersit"]}
    print("lag-1 correlations: " + ", ".join(f"{k} {v:+.2f}" for k, v in lagged.items()))
    print(f"targets modelled separately: {', '.join(TARGETS)}")


def main():
    hourly, daily = load()
    for path in (fig1(hourly), fig2(hourly), fig3(hourly)):
        print("wrote", path)
    print()
    summary(hourly)


if __name__ == "__main__":
    main()
