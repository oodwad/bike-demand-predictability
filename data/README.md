# Data

## Source

**Bike Sharing Dataset** — UCI Machine Learning Repository, dataset ID 275.

- Landing page: https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset
- Direct download: https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip (273 KB zip)
- DOI: https://doi.org/10.24432/C5W894

Hourly and daily rental counts from the Capital Bikeshare system in Washington, D.C., for 2011 and 2012, with the corresponding weather and seasonal information.

## Files

| File | Rows | Columns | Size | Source |
|---|---|---|---|---|
| `raw/hour.csv` | 17,379 | 17 | 1.1 MB | original, unmodified |
| `raw/day.csv` | 731 | 16 | 56 KB | original, unmodified |
| `raw/Readme.txt` | — | — | 5.5 KB | original, unmodified |

`day.csv` is used only for consistency checks; all modelling uses `hour.csv`.

## Variable definitions and units

See **`raw/Readme.txt`** — the dataset author's own documentation, included here unmodified. It defines every field and gives the normalisation formulas for `temp`, `atemp`, `hum` and `windspeed`.

One consequence matters for every figure and every sentence in this project: those four weather variables are **normalised, not in their original units**. Axis labels therefore read `"normalized units"`. They are not °C, %, or m/s, and converting them back would require the formulas in `Readme.txt`.

## Verification after cloning

```python
import pandas as pd

hour = pd.read_csv("data/raw/hour.csv")
day = pd.read_csv("data/raw/day.csv")

assert hour.shape == (17379, 17), hour.shape
assert day.shape == (731, 16), day.shape
assert (hour["casual"] + hour["registered"] == hour["cnt"]).all()

# 731 days x 24 hours = 17,544 hourly slots; the file has 17,379, so 165 hours are absent
full = pd.date_range("2011-01-01", "2012-12-31 23:00", freq="h")
present = pd.to_datetime(hour["dteday"]) + pd.to_timedelta(hour["hr"], unit="h")
print("missing hours:", len(full) - len(present))     # expected 165
```

Two facts worth remembering, both verified against the file:

- `weekday` is coded **0 = Sunday … 6 = Saturday** (2011-01-01 is a Saturday and carries `weekday = 6`), unlike Python's Monday-based convention.
- The time grid is **not complete**: 17,544 slots exist, 17,379 are present. Any lag or rolling feature must be built after reindexing to the full hourly index.

## Licence and attribution

Licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)**, which permits sharing and adaptation provided that credit is given. The three files above are included in this repository under that licence.

> Fanaee-T, H. (2013). *Bike Sharing* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5W894

If you reuse the data, please also cite the accompanying paper:

> Fanaee-T, H., & Gama, J. (2013). Event labeling combining ensemble detectors and background knowledge. *Progress in Artificial Intelligence*. https://doi.org/10.1007/s13748-013-0040-3
