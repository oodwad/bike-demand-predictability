"""Acquisition and structural audit for the pinned UCI snapshot."""

from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
WEATHER = ["temp", "hum", "windspeed"]
TARGETS = ["cnt", "casual", "registered"]


def load_config(path=ROOT / "scripts" / "config.yaml"):
    with Path(path).open(encoding="utf-8") as stream:
        return yaml.safe_load(stream)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def acquire(directory, config):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    archive = directory / "bike-sharing.zip"
    hashes = config["data"]["sha256"]
    if archive.exists():
        blob = archive.read_bytes()
    else:
        with urlopen(config["data"]["url"], timeout=45) as response:
            blob = response.read()
    require(sha256(blob).hexdigest() == hashes[archive.name], "UCI archive checksum mismatch")
    with ZipFile(BytesIO(blob)) as zipped:
        for name, digest in hashes.items():
            contents = blob if name == archive.name else zipped.read(name)
            require(sha256(contents).hexdigest() == digest, f"Archive member mismatch: {name}")
            path = directory / name
            if path.exists():
                local = path.read_bytes()
                matches = sha256(local).hexdigest() == digest
                if name != archive.name and not matches:
                    # Git may normalize text line endings on checkout.
                    matches = local.replace(b"\r\n", b"\n") == contents.replace(b"\r\n", b"\n")
                require(matches, f"Local checksum mismatch: {name}")
            else:
                path.write_bytes(contents)
    return pd.read_csv(directory / "hour.csv"), pd.read_csv(directory / "day.csv")


def clean_hourly(raw, config):
    """Keep missing hours and demand unfilled. Calendar values come from target time."""
    data = config["data"]
    require(len(raw) == data["expected_hourly_rows"], "Unexpected hourly row count")
    require(not raw.isna().any().any(), "Unexpected source null")
    require(raw.instant.is_unique, "Duplicate instant identifiers")
    dates = pd.to_datetime(raw.dteday, format="%Y-%m-%d")
    for column, allowed in {
        "hr": range(24), "weekday": range(7), "mnth": range(1, 13),
        "season": range(1, 5), "holiday": [0, 1], "workingday": [0, 1],
        "weathersit": range(1, 5),
    }.items():
        require(raw[column].isin(allowed).all(), f"Invalid category in {column}")
    weekday = (dates.dt.dayofweek + 1) % 7
    require(weekday.eq(raw.weekday).all(), "UCI weekday convention mismatch")
    require(dates.dt.month.eq(raw.mnth).all(), "UCI month mismatch")
    require((~weekday.isin([0, 6]) & raw.holiday.eq(0)).eq(raw.workingday).all(),
            "UCI working-day convention mismatch")
    require(raw[WEATHER + ["atemp"]].apply(lambda column: column.between(0, 1).all()).all(),
            "Weather normalization outside [0, 1]")
    require((raw[TARGETS].ge(0) & raw[TARGETS].mod(1).eq(0)).all().all(),
            "Demand must be non-negative integer counts")
    require(raw.casual.add(raw.registered).eq(raw.cnt).all(), "Demand identity mismatch")
    index = pd.DatetimeIndex(dates + pd.to_timedelta(raw.hr, unit="h"), name="timestamp")
    grid = pd.date_range(data["first_hour"], data["last_hour"], freq="h", name="timestamp")
    require(index.is_unique and index.isin(grid).all(), "Invalid hourly primary key")
    hourly = raw.drop(columns=["instant", "dteday", "yr", "atemp"]).set_axis(index).reindex(grid)
    hourly["hr"] = grid.hour
    hourly["weekday"] = (grid.dayofweek + 1) % 7
    hourly["mnth"] = grid.month
    hourly["observed"] = hourly.cnt.notna()
    hourly["hum"] = hourly.hum.mask(hourly.hum.eq(0))
    hourly["weathersit"] = hourly.weathersit.replace(4, 3)
    # Season/holiday/workingday are fixed in advance. Missing target hours
    # remain unscored, so their missing source calendar codes need no fill.
    return hourly


def daily_check(hourly, daily, config):
    require(len(daily) == config["data"]["expected_daily_rows"], "Unexpected daily row count")
    calendar = ["season", "holiday", "workingday", "weekday", "mnth"]
    daily_by_date = daily.set_index(pd.to_datetime(daily.dteday)).sort_index()
    expected = daily_by_date[TARGETS]
    actual = hourly[TARGETS].resample("D").sum(min_count=1)
    require(expected.index.equals(actual.index), "Daily date coverage mismatch")
    require(expected.casual.add(expected.registered).eq(expected.cnt).all(), "Daily demand identity mismatch")
    observed = hourly.loc[hourly.observed, calendar]
    scheduled = daily_by_date[calendar].loc[observed.index.normalize()]
    require((observed.to_numpy() == scheduled.to_numpy()).all(), "Hourly/daily calendar mismatch")
    return actual.sub(expected).rename_axis("date")
