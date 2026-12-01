"""Target-specific, one-hour-ahead designs on the regular clock grid."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .data import WEATHER, clean_hourly, load_config, require

LEVELS = ["L0", "L1", "L2", "L3", "L4"]
LAGGED_WEATHER = [f"{name}_lag1" for name in WEATHER]


@dataclass
class Design:
    X: pd.DataFrame
    y: pd.Series
    baselines: pd.DataFrame
    scenarios: pd.DataFrame
    available_at: pd.DataFrame
    origin: pd.Series


def feature_columns(config, level):
    return [name for layer in LEVELS[:LEVELS.index(level) + 1]
            for name in config["features"][layer]]


def add_weather_terms(frame, peak_hours):
    peak = frame.hr.isin(peak_hours)
    for name in LAGGED_WEATHER:
        frame[f"{name}_sq"] = frame[name].pow(2)
        frame[f"{name}_x_peak"] = frame[name] * peak
        frame[f"{name}_x_workingday"] = frame[name] * frame.workingday
    return frame


def build_design(hourly, level="L4", target="cnt", split="development", config=None):
    """Return X, y, baseline predictions and separate retrospective scenario metadata."""
    config = load_config() if config is None else config
    forecast = config["forecast"]
    require(forecast["horizon_hours"] == 1, "Only one-hour-ahead forecasts are supported")
    require(target in forecast["targets"], f"Unknown target: {target}")
    require(split in {"development", "holdout"}, f"Unknown split: {split}")
    index = pd.date_range(config["data"]["first_hour"], config["data"]["last_hour"],
                          freq="h", name="timestamp")
    require(hourly.index.equals(index), "Expected the full regular hourly grid")
    timestamps = index.to_series()
    holdout_start = pd.Timestamp(forecast["holdout_start"])
    # Development never passes holdout values to feature arithmetic.
    if split == "development":
        hourly = hourly.loc[hourly.index < holdout_start]
        timestamps = timestamps.loc[hourly.index]
    origin = timestamps - pd.Timedelta(hours=1)
    frame = hourly[config["features"]["L0"]].copy()
    provenance = {name: origin for name in frame}  # predetermined calendar at issuance
    for name, period, offset in [("hr", 24, 0), ("weekday", 7, 0), ("mnth", 12, 1)]:
        angle = 2 * np.pi * (frame[name] - offset) / period
        frame[f"{name}_sin"], frame[f"{name}_cos"] = np.sin(angle), np.cos(angle)
        provenance[f"{name}_sin"] = provenance[f"{name}_cos"] = origin
    for lag in forecast["lags"]:
        frame[f"lag{lag}"] = hourly[target].shift(lag)
        provenance[f"lag{lag}"] = timestamps.shift(lag)
    for name in WEATHER + ["weathersit"]:
        lagged = f"{name}_lag1"
        frame[lagged] = hourly[name].shift(1)
        provenance[lagged] = timestamps.shift(1)
    add_weather_terms(frame, forecast["peak_hours"])
    provenance.update({name: timestamps.shift(1) for name in config["features"]["L4"]})

    # Use identical observed rows for every feature level, model and both baselines.
    lag_columns = config["features"]["L2"]
    eligible = hourly.observed & frame[lag_columns].notna().all(axis=1)
    eligible &= hourly.index >= pd.Timestamp(forecast["train_start"])
    if split == "holdout":
        eligible &= hourly.index >= holdout_start
    columns = feature_columns(config, level)
    X = frame.loc[eligible, columns]
    availability = pd.DataFrame(provenance, index=hourly.index).loc[X.index, columns]
    y = hourly.loc[X.index, target].astype("int64")
    scenarios = pd.DataFrame({
        "peak": frame.hr.isin(forecast["peak_hours"]),
        "holiday": hourly.holiday.eq(1),
        "adverse_weather": hourly.weathersit.isin(forecast["adverse_weather"]),
        "user_type": target,
    }).loc[X.index]
    baselines = frame.loc[X.index, list(forecast["baselines"].values())].copy()
    baselines.columns = list(forecast["baselines"])
    issue = origin.loc[X.index]
    require(not availability.isna().any().any() and availability.le(issue, axis=0).all().all(),
            "Predictor timing violation")
    require(X.columns.is_unique and not set(forecast["targets"]).intersection(X),
            "Unexpected contemporaneous target")
    return Design(X, y, baselines, scenarios, availability, issue)


def build_features(raw_df, level="L4", target="cnt", split="development", config=None):
    """Notebook convenience API. Pass the original hourly CSV DataFrame."""
    config = load_config() if config is None else config
    return build_design(clean_hourly(raw_df, config), level, target, split, config).X
