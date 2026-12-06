# When Is Bike-Sharing Demand Predictable?

**A Machine Learning Approach to Hourly Demand Forecasting**

CSS5230 Introduction to Machine Learning for Social Science · Group Four · The Chinese University of Hong Kong, Shenzhen

---

## Overview

Bike-sharing demand varies with commuting patterns, weather, and user type. Using the UCI Bike Sharing dataset (17,379 hourly records, Washington D.C., 2011–2012), we forecast demand **one hour ahead** from a forecast origin fixed at `t−1`, and ask *when* demand is predictable rather than only *how accurately* it can be predicted.

Three research questions, each tied to one rung of a feature ladder:

| RQ | Question | Experiment |
|---|---|---|
| RQ1 | How much do different **temporal feature representations** contribute? | Ladder L0 → L2 |
| RQ2 | How much do **weather, its nonlinearities, and weather–time interactions** contribute? | Ladder L2 → L4 |
| RQ3 | How do **registered and casual** users differ in forecasting performance and predictive patterns? | Dual models + subgroup + SHAP comparison |

Three design commitments follow from the question:

1. **Chronological validation only.** Outer holdout on the last three months (2012-10-01 → 2012-12-31), inner expanding-window `TimeSeriesSplit(5, gap=1)`. No random K-fold anywhere.
2. **All predictors available at the forecast origin.** The origin is fixed at `t−1` 23:59. Weather enters as a `t−1` observed value (persistence). Same-hour weather is deliberately excluded because it is unavailable at that origin, and is used only to label subgroups after the fact.
3. **Single-step direct forecasting.** Each hour uses the observed `t−1` value; no multi-step recursion.

---

## What each person did

| | Contribution |
|---|---|
| **Yang Xinyi** | Data and features. Verified and cleaned the raw file onto a complete hourly clock grid, fixed the one-hour-ahead information set, built the nested feature sets L0–L4, and wrote the eleven leakage checks. |
| **Zhou Yuzhu** | Exploratory analysis and the report. Produced Fig. 1–3 and the descriptive numbers in §4.1, set the figure style shared by all eight figures, and assembled the manuscript. |
| **Zhang Yunzhou** | Models and validation. Set up the chronological inner CV, the two naive baselines and the three models, ran the feature ladder, and produced Table 1–2 and Fig. 4–5. |
| **Wang Shuhan** | Interpretation and subgroups. Computed SHAP for the three forests, compared what the registered and casual models rely on, and produced Table 3 and Fig. 6–8. |

---

## What is in this repository

| Path | Description |
|---|---|
| `CSS5230_full_pipeline.ipynb` | The whole analysis, parts 1–4 in project order. Executed, so every table renders inline; `scripts/run_all.py` re-runs it. |
| `CSS5230ProjectReport-FourPeople-20261207.pdf` | The written report, sections I–VII, with the code in Appendix C. The Word source is kept locally and git-ignored. |
| `CSS5230ProjectPresentation-[G9_Four_People]-[SubmissionDate-20261207].pptx` | The presentation deck, 26 slides across sections 1–5, one template. |
| `config.yaml` | Single source of parameters: data URL and SHA-256 digests, split dates, the L0–L4 column lists, peak hours, CV settings, random seed. Every module reads it through `src.data.load_config()`. |
| `data/raw/` | The four original UCI files, unmodified. |
| `src/data.py` | Archive and checksum verification, cleaning onto the regular hourly grid, daily reconciliation. |
| `src/features.py` | Target-specific one-hour-ahead designs L0–L4, each column carrying the time at which it becomes available. |
| `src/pipeline.py` | Fold-local preprocessing (median imputation, encoding, scaling) and `TimeSeriesSplit`, so nothing is fitted outside the training rows of a fold. |
| `src/plots.py` | Figure style and the single save path to `results/figures/` at 300 dpi. Every figure in the report goes through it. |
| `scripts/build_data.py` | Rebuilds `outputs/` (git-ignored) and the data audit. |
| `scripts/build_eda_figures.py` | Rebuilds Fig. 1–3 and prints every number quoted in §4.1. |
| `scripts/run_all.py` | Executes the notebook and writes its outputs back into the file. |
| `scripts/test_no_leakage.py` | Eleven checks: every lag looked up by clock time, chronologically ordered folds, a future-data perturbation test, and cross-target isolation. |
| `results/figures/` | Fig. 1–8, 300 dpi. |
| `results/tables/` | Table 1–3, the two SHAP tables, the per-target holdout scores, and the data audit the report's §3.1 cites. |
| `requirements.txt` · `.gitignore` | Dependencies and ignore rules. |

---

## Data

**Bike Sharing Dataset** — UCI Machine Learning Repository, ID 275.

[Landing page](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset) · [Direct download](https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip) (273 KB zip) · [DOI 10.24432/C5W894](https://doi.org/10.24432/C5W894)

| File | Rows | Columns | Size |
|---|---|---|---|
| `data/raw/bike-sharing.zip` | — | — | 273 KB |
| `data/raw/hour.csv` | 17,379 | 17 | 1.1 MB |
| `data/raw/day.csv` | 731 | 16 | 56 KB |
| `data/raw/Readme.txt` | — | — | 5.5 KB |

The three extracted files are the originals, unmodified, and are committed so the repository runs immediately after cloning. `day.csv` is used only for consistency checks; all modelling uses `hour.csv`. Variable definitions and the normalisation formulas are documented in the author's own `data/raw/Readme.txt`.

The archive is committed as well, so `src.data.acquire()` verifies every SHA-256 offline and never has to reach the UCI server. A git checkout can normalise line endings in the extracted text files; `acquire()` compares them with that in mind.

> **Record count.** The extracted hourly CSV and the author's README agree on 17,379 records, while UCI's web metadata reports 17,389. This project uses the CSV record count, which is what the models actually see.

> **Units.** `temp`, `atemp`, `hum` and `windspeed` are **normalised, not in their original units**. Axis labels and text therefore read "normalized units" — never °C, %, or m·s⁻¹.

Two properties of the file that the analysis has to account for, both verified against the data:

- **`weekday` is coded 0 = Sunday … 6 = Saturday** (2011-01-01 is a Saturday and carries `weekday = 6`), unlike Python's Monday-based convention.
- **The hourly grid is incomplete.** 731 days × 24 hours = 17,544 slots exist, but the file has 17,379 rows, so 165 hours are absent. Lags and rolling features must therefore be built after reindexing to a complete hourly index, not by shifting rows.

---

## Methods

- **Baselines**: seasonal naive (`lag168`, same hour last week) and `lag24` (same hour yesterday).
- **Models**: Ridge regression, decision tree, random forest. Hyperparameters chosen by inner-CV MAE on the development period.
- **Feature ladder**: L0 raw calendar → L1 cyclical encoding → L2 + demand lags → L3 + weather at `t−1` → L4 + weather polynomials and weather × time interactions.
- **Metrics**: MAE, RMSE, R², and relative MAE improvement over seasonal naive.
- **Interpretation**: SHAP on the random forest, with the one-hot columns summed back to their source feature.
- **Subgroups**: peak / off-peak, holiday / non-holiday, adverse / normal weather, registered / casual.

---

## Results

The holdout is the 2,098 hours of 2012-10-01 → 2012-12-31. Models are fitted on 14,646 development hours and scored once.

| Model | MAE | RMSE | R² | vs seasonal naive |
|---|---|---|---|---|
| Seasonal naive | 69.56 | 114.85 | 0.68 | — |
| Daily naive | 75.58 | 125.95 | 0.61 | −8.6 % |
| Ridge regression | 50.68 | 74.95 | 0.86 | +27.2 % |
| Decision tree | 38.77 | 65.31 | 0.90 | +44.3 % |
| Random forest | 31.11 | 51.07 | 0.94 | +55.3 % |

**Demand history does almost all the work.** Adding the three demand lags (L2) takes the random forest from MAE 92.87 to 30.02. The weather block (L3) and the interaction block (L4) then change it by −0.4 % and −3.2 %, that is, not at all or slightly worse. Cyclical encoding helps the linear model a great deal (134.18 → 104.61) and the forest not at all.

**What the forest relies on.** For total demand, `lag1` accounts for 52.9 % of the total mean |SHAP| and the three demand lags together for 76.8 %; all thirteen weather columns together account for 6.9 %.

**Error is not uniform across scenarios.** Relative improvement over the naive baseline is largest on holidays (70.3 %, n = 94) and in adverse weather (66.3 %, n = 154), smallest at peak hours (53.3 %, n = 528) and for registered demand (51.3 %). Casual demand improves more in relative terms (58.5 % against 51.3 %) while its absolute error stays far smaller (MAE 7.72 against 27.64). The holiday row rests on 94 hours and is reported with that caveat.

---

## Reproduce

Python 3.10+ (developed on 3.12.10). The raw data is committed, so no download is needed.

```bash
pip install -r requirements.txt

# 1. clean, build the L0-L4 designs, write the audit  (prints: 17,379 observed hours,
#    165 gaps, 14,646 development examples per target; writes outputs/, ~50 MB)
python scripts/build_data.py

# 2. the eleven leakage checks
python -m unittest discover -s scripts -v

# 3. rebuild Fig. 1-3 and print every number quoted in §4.1
python scripts/build_eda_figures.py

# 4. re-execute the whole analysis and write the outputs back into the notebook
python scripts/run_all.py

# or open it interactively
jupyter lab CSS5230_full_pipeline.ipynb
```

The notebook does not need step 1 first: its first code cell calls the same `run()` that `scripts/build_data.py` calls, so a *Restart & Run All* rebuilds `outputs/` before anything reads it. Run step 1 separately only when you want those files without opening the notebook.

`outputs/` is not committed on purpose: it is a deterministic product of step 1 from the committed CSVs, and the three availability tables alone are 26 MB. The two small files the report actually cites are copied into `results/tables/audit/` so they can be read without running anything: `audit.json` holds the data-quality checks behind §3.1, and `cv_folds.csv` holds the five expanding-window fold boundaries behind §3.4.

---

## Citation

If you use this repository, please cite the dataset:

> Fanaee-T, H. (2013). *Bike Sharing* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5W894

---

## Licence

Code: MIT. The dataset is **CC BY 4.0** and is redistributed here in its original, unmodified form with attribution, which that licence permits.
