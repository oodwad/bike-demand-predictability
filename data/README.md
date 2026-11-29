# Data

## Source

**Bike Sharing Dataset** — UCI Machine Learning Repository, dataset ID 275.

- Landing page: https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset
- Direct download: https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip (273 KB zip)
- DOI: https://doi.org/10.24432/C5W894
- Donated: 2013-12-19 · Published paper: Fanaee-T & Gama (2013), *Progress in Artificial Intelligence*

The data cover hourly and daily rental counts from the Capital Bikeshare system in Washington, D.C., for 2011 and 2012, together with the corresponding weather and seasonal information.

## Files

| File | Rows | Columns | Size | Committed |
|---|---|---|---|---|
| `raw/hour.csv` | 17,379 | 17 | 1.1 MB | yes |
| `raw/day.csv` | 731 | 16 | 56 KB | yes |

`day.csv` is used only for consistency checks; all modelling uses `hour.csv`.

## Quick verification after cloning

```python
import pandas as pd
hour = pd.read_csv("data/raw/hour.csv")
day = pd.read_csv("data/raw/day.csv")
assert hour.shape == (17379, 17), hour.shape
assert day.shape == (731, 16), day.shape
assert (hour["casual"] + hour["registered"] == hour["cnt"]).all()
print(hour["dteday"].min(), "→", hour["dteday"].max())
```

Expected date range: `2011-01-01` → `2012-12-31`.

## Notes on the variables

`temp`, `atemp`, `hum` and `windspeed` are **normalised**, not in their original units. The UCI documentation gives the transformation for each:

- `temp = (t − t_min) / (t_max − t_min)` with `t_min = -8`, `t_max = +39`
- `atemp`: same form with `t_min = -16`, `t_max = +50`
- `hum`: divided by 100
- `windspeed`: divided by 67

Figures and text in this project therefore label these axes **"normalized units"**; they are not °C, %, or m/s.

`weathersit` is an ordinal scale from 1 (clear) to 4 (heavy rain, ice pellets, snow, fog). Category 4 has very few hourly records, so the analysis merges 3 and 4.

## Licence and attribution

This dataset is licensed under the **Creative Commons Attribution 4.0 International (CC BY 4.0)** licence, which permits sharing and adaptation for any purpose provided that appropriate credit is given.

The two CSV files are included in this repository under that licence. Attribution:

> Fanaee-T, H. (2013). *Bike Sharing* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5W894

If you reuse this data, please cite the dataset and the accompanying paper:

> Fanaee-T, H., & Gama, J. (2013). Event labeling combining ensemble detectors and background knowledge. *Progress in Artificial Intelligence*. https://doi.org/10.1007/s13748-013-0040-3
