"""Check that no information from the future reaches the model.

Eleven tests over the shared data layer and the design matrices:

- every lagged column is looked up by clock time, so a gap in the hourly file
  cannot silently shift a value from the wrong hour;
- the five expanding-window folds never let training rows follow validation rows;
- corrupting every value after the forecast origin leaves a prediction unchanged;
- building one target's design cannot read another target's column.

Run with:  python -m unittest discover -s leakage_checks -v
"""
import unittest

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.model_selection import cross_validate
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor

from src.data import ROOT, WEATHER, acquire, clean_hourly, daily_check, load_config
from src.features import LEVELS, add_weather_terms, build_design, build_features
from src.pipeline import chronological_cv, make_pipeline


class LeakageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = load_config()
        cls.raw, cls.daily = acquire(ROOT / "data/raw", cls.config)
        cls.hourly = clean_hourly(cls.raw, cls.config)
        cls.design = build_design(cls.hourly, config=cls.config)

    def test_grid_and_daily_totals(self):
        self.assertEqual(len(self.hourly), 17544)
        self.assertEqual(int((~self.hourly.observed).sum()), 165)
        self.assertTrue(daily_check(self.hourly, self.daily, self.config).eq(0).all().all())
        self.assertTrue(self.hourly.loc[~self.hourly.observed, ["cnt", "casual", "registered"]].isna().all().all())

    def test_every_lag_and_derived_feature_against_clock_lookup(self):
        for target in self.config["forecast"]["targets"]:
            design = build_design(self.hourly, target=target, config=self.config)
            X = design.X
            with self.subTest(target=target):
                self.assertTrue(design.available_at.le(design.origin, axis=0).all().all())
                self.assertFalse(set(self.config["forecast"]["targets"]) & set(X))
                for lag in (1, 24, 168):
                    times = X.index - pd.Timedelta(hours=lag)
                    np.testing.assert_equal(X[f"lag{lag}"].to_numpy(), self.hourly[target].loc[times].to_numpy())
                    np.testing.assert_equal(design.available_at[f"lag{lag}"].to_numpy(), times.to_numpy())
                times = X.index - pd.Timedelta(hours=1)
                for name in WEATHER + ["weathersit"]:
                    np.testing.assert_equal(X[f"{name}_lag1"].to_numpy(), self.hourly[name].loc[times].to_numpy())
                for name in WEATHER:
                    column = X[f"{name}_lag1"]
                    np.testing.assert_equal(X[f"{name}_lag1_sq"].to_numpy(), column.to_numpy() ** 2)
                    np.testing.assert_equal(X[f"{name}_lag1_x_peak"].to_numpy(),
                                            (column * X.hr.isin(self.config["forecast"]["peak_hours"])).to_numpy())
                    np.testing.assert_equal(X[f"{name}_lag1_x_workingday"].to_numpy(),
                                            (column * X.workingday).to_numpy())
                for baseline, lag in self.config["forecast"]["baselines"].items():
                    np.testing.assert_equal(design.baselines[baseline].to_numpy(), X[lag].to_numpy())

    def test_gap_is_not_treated_as_one_row_lag(self):
        X = self.design.X
        for lag in (1, 24, 168):
            missing_sources = self.hourly.index[~self.hourly.observed] + pd.Timedelta(hours=lag)
            self.assertTrue(X.index.intersection(missing_sources).empty)

    def test_same_hour_future_and_other_targets_cannot_affect_X(self):
        X = self.design.X
        cutoff = X.index[len(X) // 2]
        changed = self.hourly.copy()
        columns = ["cnt", *WEATHER, "weathersit"]
        changed.loc[changed.observed & (changed.index >= cutoff), columns] = 9999
        changed.loc[changed.observed, ["casual", "registered"]] = 7777
        rebuilt = build_design(changed, config=self.config)
        pd.testing.assert_frame_equal(X.loc[:cutoff], rebuilt.X.loc[:cutoff])

    def test_development_invariant_to_holdout(self):
        changed = self.hourly.copy()
        holdout = changed.index >= pd.Timestamp(self.config["forecast"]["holdout_start"])
        changed.loc[holdout, changed.columns.difference(["observed"])] = np.nan
        changed.loc[holdout, "observed"] = False
        rebuilt = build_design(changed, config=self.config)
        for field in ("X", "y", "available_at", "baselines", "scenarios"):
            original, updated = getattr(self.design, field), getattr(rebuilt, field)
            if isinstance(original, pd.Series):
                pd.testing.assert_series_equal(original, updated, check_dtype=False)
            else:
                pd.testing.assert_frame_equal(original, updated, check_dtype=False)

    def test_holdout_interface_uses_only_previous_observations_on_synthetic_suffix(self):
        changed = self.hourly.copy()
        start = pd.Timestamp(self.config["forecast"]["holdout_start"])
        for offset, count in enumerate([1000, 2000, 3000]):
            stamp = start + pd.Timedelta(hours=offset)
            changed.loc[stamp, "observed"] = True
            changed.loc[stamp, "cnt"] = count
            changed.loc[stamp, WEATHER + ["weathersit"]] = [.1 * (offset + 1), .5, .3, 1]
        # Keep the real holdout outside this integration check.
        changed.loc[changed.index >= start + pd.Timedelta(hours=3), "observed"] = False
        design = build_design(changed, split="holdout", config=self.config)
        later = start + pd.Timedelta(hours=1)
        self.assertEqual(design.X.index[0], start)
        self.assertEqual(design.X.loc[start, "lag1"], self.hourly.loc[start - pd.Timedelta(hours=1), "cnt"])
        self.assertEqual(design.X.loc[later, "lag1"], 1000)
        self.assertEqual(design.y.loc[later], 2000)
        self.assertAlmostEqual(design.X.loc[later, "temp_lag1"], .1)

    def test_calendar_encoding_and_provenance(self):
        X = self.design.X
        self.assertTrue((X.hr == X.index.hour).all())
        self.assertTrue((X.weekday == (X.index.dayofweek + 1) % 7).all())
        self.assertTrue((X.mnth == X.index.month).all())
        for name, period, offset in [("hr", 24, 0), ("weekday", 7, 0), ("mnth", 12, 1)]:
            angle = 2 * np.pi * (X[name] - offset) / period
            np.testing.assert_allclose(X[f"{name}_sin"], np.sin(angle))
            np.testing.assert_allclose(X[f"{name}_cos"], np.cos(angle))
            for suffix in ("sin", "cos"):
                np.testing.assert_equal(self.design.available_at[f"{name}_{suffix}"].to_numpy(),
                                        self.design.origin.to_numpy())

    def test_levels_share_rows_and_are_nested(self):
        previous = []
        for level, width in zip(LEVELS, [6, 12, 15, 19, 28]):
            X = build_features(self.raw, level, config=self.config)
            pd.testing.assert_index_equal(X.index, self.design.X.index)
            self.assertEqual(X.shape[1], width)
            self.assertEqual(X.columns[:len(previous)].tolist(), previous)
            previous = X.columns.tolist()

    def test_five_expanding_folds_with_training_only_statistics(self):
        X, y = self.design.X, self.design.y
        cv = chronological_cv(self.config)
        result = cross_validate(make_pipeline("L4", Ridge(), self.config), X, y, cv=cv,
                                scoring="neg_mean_absolute_error", return_estimator=True,
                                error_score="raise")
        self.assertEqual(len(result["estimator"]), 5)
        prior_train_size = 0
        for (train, validation), fitted in zip(cv.split(X), result["estimator"]):
            self.assertEqual(train[0], 0)
            self.assertGreater(len(train), prior_train_size)
            prior_train_size = len(train)
            self.assertEqual(validation[0] - train[-1], 2)
            self.assertLess(X.index[train[-1]], self.design.origin.iloc[validation[0]])
            self.assertLess(X.index[validation[-1]], pd.Timestamp(self.config["forecast"]["holdout_start"]))
            weather = fitted.named_steps["weather"]
            np.testing.assert_allclose(weather.imputer_.statistics_, X.iloc[train][weather.weather_].median())
            transformed = weather.transform(X.iloc[train])
            scale = fitted.named_steps["encode"].named_transformers_["numeric"]
            np.testing.assert_allclose(scale.mean_, transformed[scale.feature_names_in_].mean())

    def test_validation_mutation_does_not_change_fitted_state(self):
        X, y = self.design.X, self.design.y
        train, validation = next(chronological_cv(self.config).split(X))
        reference = make_pipeline("L4", Ridge()).fit(X.iloc[train], y.iloc[train])
        changed = X.copy()
        changed.loc[X.index[validation], "hum_lag1"] = 9999
        fitted = make_pipeline("L4", Ridge()).fit(changed.iloc[train], y.iloc[train])
        np.testing.assert_equal(reference.named_steps["weather"].imputer_.statistics_,
                                fitted.named_steps["weather"].imputer_.statistics_)
        missing = X.iloc[validation[:2]].copy()
        missing["hum_lag1"] = np.nan
        actual = fitted.named_steps["weather"].transform(missing)
        expected = add_weather_terms(actual.copy(), self.config["forecast"]["peak_hours"])
        self.assertTrue(actual.hum_lag1.notna().all())
        pd.testing.assert_frame_equal(actual, expected)

    def test_tree_and_forest_pipeline_smoke(self):
        X, y = self.design.X, self.design.y
        train, validation = next(chronological_cv(self.config).split(X))
        for estimator in (DecisionTreeRegressor(max_depth=3, random_state=42),
                          RandomForestRegressor(n_estimators=3, max_depth=3, random_state=42)):
            fitted = make_pipeline("L4", estimator).fit(X.iloc[train], y.iloc[train])
            predictions = fitted.predict(X.iloc[validation[:5]])
            self.assertTrue(np.isfinite(predictions).all())


if __name__ == "__main__":
    unittest.main()
