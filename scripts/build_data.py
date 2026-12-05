"""Build the cleaned design tables and the data audit, without scoring the holdout."""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.data import ROOT, TARGETS, WEATHER, acquire, clean_hourly, daily_check, load_config
from src.features import LEVELS, build_design, feature_columns
from src.pipeline import chronological_cv


def run(raw_dir=ROOT / "data/raw", output=ROOT / "outputs"):
    config = load_config()
    raw, daily = acquire(raw_dir, config)
    hourly = clean_hourly(raw, config)
    daily_deltas = daily_check(hourly, daily, config)
    bad_days = daily_deltas.loc[daily_deltas.ne(0).any(axis=1)]
    forecast = config["forecast"]
    start = pd.Timestamp(forecast["train_start"])
    end = pd.Timestamp(forecast["holdout_start"])
    development = hourly.loc[(hourly.index >= start) & (hourly.index < end)]
    observed = development.loc[development.observed]
    # The full snapshot contributes schema and reconciliation checks only.
    dev_raw = raw.loc[raw.dteday.between(str(start.date()), str((end - pd.Timedelta(days=1)).date()))]
    gaps = hourly.index[~hourly.observed]

    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    gaps.to_frame(index=False).to_csv(output / "missing_hours.csv", index=False)
    bad_days.to_csv(output / "daily_discrepancies.csv")
    development.to_csv(output / "hourly_development.csv")
    index = None
    for target in forecast["targets"]:
        design = build_design(hourly, target=target, config=config)
        if index is None:
            index = design.X.index
        if not index.equals(design.X.index):
            raise ValueError("Target designs must share the evaluation index")
        design.X.join(design.y.rename("y")).join(design.baselines).to_csv(output / f"{target}_development.csv")
        design.scenarios.to_csv(output / f"{target}_scenarios.csv")
        design.available_at.assign(forecast_origin=design.origin).to_csv(
            output / f"{target}_availability.csv")

    folds = []
    for number, (train, validation) in enumerate(chronological_cv(config).split(index), start=1):
        folds.append({
            "fold": number, "train_n": len(train), "validation_n": len(validation),
            "train_start": str(index[train[0]]), "train_end": str(index[train[-1]]),
            "gap_row": str(index[train[-1] + 1]),
            "validation_start": str(index[validation[0]]), "validation_end": str(index[validation[-1]]),
        })
    pd.DataFrame(folds).to_csv(output / "cv_folds.csv", index=False)
    audit = {
        "raw_hour_rows": len(raw), "raw_day_rows": len(daily), "grid_rows": len(hourly),
        "duplicate_timestamps": 0, "source_null_cells": 0, "weekday_mismatches": 0,
        "target_identity_mismatches": 0, "missing_hours": len(gaps),
        "first_missing_hour": str(gaps[0]), "last_missing_hour": str(gaps[-1]),
        "cold_start_grid_hours": int((hourly.index < start).sum()),
        "cold_start_observed_hours": int(hourly.loc[hourly.index < start, "observed"].sum()),
        "development_grid_hours": len(development), "development_observed_hours": len(observed),
        "development_common_sample": len(index),
        "development_observed_excluded_for_missing_lags": len(observed) - len(index),
        "development_hum_zero": int(dev_raw.hum.eq(0).sum()),
        "development_weather_four": int(dev_raw.weathersit.eq(4).sum()),
        "development_lagged_humidity_missing_in_design": int(design.X.hum_lag1.isna().sum()),
        "development_temp_atemp_correlation": float(dev_raw.temp.corr(dev_raw.atemp)),
        "development_normalized_weather_ranges": {
            name: [float(dev_raw[name].min()), float(dev_raw[name].max())] for name in WEATHER},
        "development_cnt_summary": observed.cnt.describe().to_dict(),
        "development_cnt_skew": float(observed.cnt.skew()),
        "daily_discrepancy_days": len(bad_days),
        "features": {level: feature_columns(config, level) for level in LEVELS},
        "source_sha256": config["data"]["sha256"],
    }
    (output / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data/raw")
    parser.add_argument("--output", type=Path, default=ROOT / "outputs")
    args = parser.parse_args()
    audit = run(args.raw_dir, args.output)
    print(f"{audit['raw_hour_rows']:,} observed hours, {audit['missing_hours']} gaps, "
          f"{audit['development_common_sample']:,} development examples per target.")
