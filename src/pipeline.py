"""Fold-local preprocessing and the Role B model integration API."""

from sklearn.base import BaseEstimator, TransformerMixin, clone
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .data import load_config, require
from .features import LAGGED_WEATHER, add_weather_terms, feature_columns


class WeatherTerms(BaseEstimator, TransformerMixin):
    """Fit weather medians on training rows and derive terms after imputation."""

    def __init__(self, peak_hours):
        self.peak_hours = peak_hours

    def fit(self, X, y=None):
        self.columns_ = X.columns
        self.weather_ = [name for name in LAGGED_WEATHER if name in X]
        if self.weather_:
            require(X[self.weather_].notna().any().all(), "A fold has no observed weather for a median")
            self.imputer_ = SimpleImputer(strategy="median").fit(X[self.weather_])
        return self

    def transform(self, X):
        output = X.copy()
        if self.weather_:
            output[self.weather_] = self.imputer_.transform(output[self.weather_])
            if "temp_lag1_sq" in self.columns_:
                add_weather_terms(output, self.peak_hours)
        return output.loc[:, self.columns_]


def make_pipeline(level, estimator, config=None):
    config = load_config() if config is None else config
    columns = feature_columns(config, level)
    categories = [name for name in ("season", "weathersit_lag1") if name in columns]
    numeric = [name for name in columns if name not in categories]
    scale = StandardScaler() if isinstance(estimator, Ridge) else "passthrough"
    encode = ColumnTransformer([
        ("numeric", scale, numeric),
        ("categorical", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categories),
    ])
    return Pipeline([
        ("weather", WeatherTerms(tuple(config["forecast"]["peak_hours"]))),
        ("encode", encode),
        ("model", clone(estimator)),
    ])


def chronological_cv(config=None):
    config = load_config() if config is None else config
    return TimeSeriesSplit(**config["cv"])
