# When Is Bike-Sharing Demand Predictable?

**A Machine Learning Approach to Hourly Demand Forecasting**

CSS5230 Introduction to Machine Learning for Social Science · Group Four · The Chinese University of Hong Kong, Shenzhen

> **状态**：v0 骨架（D1 建立）。所有 `TODO` 待对应负责人补齐。

---

## Overview

Bike-sharing demand varies with commuting patterns, weather, and user type. Using the UCI Bike Sharing dataset (17,379 hourly records, Washington D.C., 2011–2012), we forecast demand **one hour ahead** from a forecast origin fixed at `t−1`, and ask *when* demand is predictable rather than only *how accurately* it can be predicted.

Three research questions, each tied to one rung of a feature ladder:

| RQ | Question | Experiment |
|---|---|---|
| RQ1 | How much do different **temporal feature representations** contribute? | Ladder L0 → L2 |
| RQ2 | How much do **weather, its nonlinearities, and weather–time interactions** contribute? | Ladder L2 → L4 |
| RQ3 | How do **registered and casual** users differ in forecasting performance and predictive patterns? | Dual models + subgroup + SHAP comparison |

**Design commitments** (in response to TA feedback):

1. **Chronological validation only.** Outer holdout on the last three months (2012-10-01 → 2012-12-31), inner expanding-window `TimeSeriesSplit(5, gap=1)`. No random K-fold anywhere.
2. **All predictors available at the forecast origin.** The origin is fixed at `t−1` 23:59. Weather enters as a `t−1` observed value (persistence). Same-hour weather is deliberately excluded because it is unavailable at that origin.
3. **Single-step direct forecasting.** Each hour uses the observed `t−1` value; no multi-step recursion.

---

## What each person delivers

| Role | Deliverables | Target | Status |
|---|---|---|---|
| **A** Data & features | `notebooks/01_data_and_features.ipynb`, `src/features.py`, `config.yaml` | D2–D4 | ⬜ |
| **B** Modelling & validation | `notebooks/03_models.ipynb`, `run_all.py`, Table 1–2, Fig. 4–5 | D3–D4 | ⬜ |
| **C** Interpretation & subgroups | `notebooks/04_shap_and_subgroups.ipynb`, Table 3, Fig. 6–8 | D3–D4 | ⬜ |
| **D** Figures & report | `notebooks/02_eda.ipynb`, `src/plots.py`, Fig. 1–3, §I · §II · §4.1 · §VI · §VII | ongoing | 🟡 |

> **How to hand in**: send the notebook file, the figure files, and your section text to D. D commits everything to this repository, so `main` stays consistent. If you want to push yourself, use a `feature/<name>-<topic>` branch and open a pull request — do not push to `main` directly.
>
> Zip the figures rather than sending single images through a chat app — messaging apps re-compress PNGs and the 300 dpi output is lost.

### Figures: use `src/plots.py`

All eight report figures go through **`src/plots.py`**, so they share one visual style. Do not tune fonts or colours per figure, and do not call `plt.savefig` directly.

**Where it is:** `src/plots.py` (repo root → `src` folder).

**How to use it** — top of your notebook:

```python
import sys, pathlib
sys.path.append(str(pathlib.Path.cwd().parent))   # run jupyter from the repo root

import matplotlib.pyplot as plt
import src.plots as P          # importing this applies the shared style
```

Then build a figure and save it:

```python
# line chart with a shaded period and a vertical reference line
fig, ax = P.plot_series(dates, counts, ylabel="Hourly rentals",
                        shade=(start, end), shade_label="start-up period",
                        vline=split_date, vline_label="train / holdout split")
P.save(fig, "fig01_demand_timeline")     # -> results/figures/fig01_demand_timeline.png, 300 dpi

# bar chart with error bars and a baseline reference line
fig, ax = P.plot_bar(labels, values, errors=fold_sd, baseline=naive_mae,
                     baseline_label="seasonal naive", ylabel="MAE")
P.save(fig, "fig04_model_comparison")

# annotated heatmap
fig, ax = P.plot_heatmap(matrix, row_labels, col_labels, cbar_label="mean rentals")
P.save(fig, "fig02_hour_dow_heatmap")
```

| Helper | What it draws |
|---|---|
| `P.plot_series(...)` | line, plus optional shaded range and vertical reference line |
| `P.plot_bar(...)` | bars with error bars, a baseline reference line, and value labels |
| `P.plot_heatmap(...)` | heatmap with cell labels and a colour bar |
| `P.save(fig, name)` | writes to `results/figures/` at 300 dpi; the only save path we use |
| `P.caption(text, ax)` | one-line conclusion-style note under the figure |
| `P.PALETTE` | the five shared colours, if you need them directly |

**Check it works** before writing real figures:

```bash
python src/plots.py
```

It writes two `_selftest_*.png` files into `results/figures/`. Those are ignored by git; delete them afterwards.

## Progress

### Setup (D1)

- [x] Repository skeleton, `.gitignore`, `requirements.txt`
- [x] Report outline with section word budgets and figure/table register (`report/outline.md`)
- [x] Submission checklist (`report/qa_checklist.md`)
- [x] Reference library in Zotero (9 entries)
- [x] Python environment and dependencies installed

### Writing

- [x] **§II Introduction** — 544 words, 8 citations, claims checked against source abstracts (`report/Section_II_Introduction.docx`)
- [ ] §I Title and Abstract — *needs results*
- [ ] §III Methodology (A: 3.1–3.3; B: 3.4–3.5)
- [ ] §IV Results (D: 4.1; B: 4.2; C: 4.3–4.5)
- [ ] §V Discussion
- [ ] §VI Conclusion — *needs results*
- [ ] §VII References (final, generated with Zotero)

### Analysis and figures

- [ ] Data cleaning and feature ladder L0–L4
- [ ] EDA figures (Fig. 1–3)
- [ ] Model comparison (Table 1, Fig. 4)
- [ ] Feature ladder results (Table 2, Fig. 5)
- [ ] SHAP analysis (Fig. 6–7)
- [ ] Subgroup analysis (Table 3, Fig. 8)

### Delivery

- [ ] Report PDF (sections I–VII)
- [ ] Slides (16 pages)
- [ ] Presentation video (20 minutes, 4 × 5 min)
- [ ] Public repository tagged `v1.0`

---

## Project Structure

| File | Owner | Description |
|---|---|---|
| `notebooks/01_data_and_features.ipynb` | A | Data audit, cleaning, feature ladder L0–L4, availability checks |
| `notebooks/02_eda.ipynb` | D | Exploratory analysis: demand over time, hour × weekday, weather response (Fig. 1–3) |
| `notebooks/03_models.ipynb` | B | Splits, expanding-window CV, baselines, three models, L0→L4 ladder, single holdout evaluation |
| `notebooks/04_shap_and_subgroups.ipynb` | C | SHAP, four subgroup dimensions, registered vs casual comparison |
| `src/features.py` | A | Feature construction shared by `01` and `03` |
| `src/plots.py` | D | Figure style and save helpers, shared by all notebooks |
| `config.yaml` | A | Split dates, ladder definitions, random seed |
| `run_all.py` | B | Runs `01 → 02 → 03 → 04` in order |
| `report/` | D | `final_report.pdf` (sections I–VII), section drafts, `outline.md` (plan), `qa_checklist.md` (submission check) |
| `slides/slides.pdf` | D | 16 slides, 20-minute presentation |

---

## Data

**Bike Sharing Dataset** — UCI Machine Learning Repository, ID 275.

[Landing page](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset) · [Direct download](https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip) (273 KB zip) · [DOI 10.24432/C5W894](https://doi.org/10.24432/C5W894)

| File | Rows | Columns | Size |
|---|---|---|---|
| `data/raw/hour.csv` | 17,379 | 17 | 1.1 MB |
| `data/raw/day.csv` | 731 | 16 | 56 KB |
| `data/raw/Readme.txt` | — | — | 5.5 KB |

All three are the originals, unmodified, and are committed so the repository runs immediately after cloning. `day.csv` is used only for consistency checks; all modelling uses `hour.csv`. Variable definitions and the normalisation formulas are documented in the author's own `data/raw/Readme.txt`.

> **Units.** `temp`, `atemp`, `hum` and `windspeed` are **normalised, not in their original units**. Axis labels and text therefore read "normalized units" — never °C, %, or m·s⁻¹.

Two properties of the file that the analysis has to account for, both verified against the data:

- **`weekday` is coded 0 = Sunday … 6 = Saturday** (2011-01-01 is a Saturday and carries `weekday = 6`), unlike Python's Monday-based convention.
- **The hourly grid is incomplete.** 731 days × 24 hours = 17,544 slots exist, but the file has 17,379 rows, so 165 hours are absent. Lags and rolling features must therefore be built after reindexing to a complete hourly index, not by shifting rows.

Licence: **CC BY 4.0**, which permits redistribution with attribution.

> Fanaee-T, H. (2013). *Bike Sharing* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5W894

---

## Methods (summary)

- **Baselines**: seasonal naive (`lag168`, same hour last week) and `lag24` (same hour yesterday).
- **Models**: Ridge Regression, Decision Tree, Random Forest.
- **Feature ladder**: L0 raw calendar → L1 cyclical encoding → L2 + demand lags → L3 + weather at `t−1` → L4 + weather polynomials and weather × time interactions.
- **Metrics**: MAE, RMSE, R², and relative MAE improvement over seasonal naive.
- **Interpretation**: SHAP on the Random Forest.
- **Subgroups**: peak / off-peak, holiday / non-holiday, severe / normal weather, registered / casual.

---

## Reproduce

```bash
# 1. install
pip install -r requirements.txt

# 2. place data/raw/hour.csv and data/raw/day.csv (see data/README.md)

# 3. run everything
python run_all.py
```

<!-- TODO: verify these three commands on a clean machine before submission -->

---

## Visualisations

| Figure | Content |
|---|---|
| Fig. 1 | Hourly demand over time, with train / holdout boundary |
| Fig. 2 | Mean demand by hour × weekday |
| Fig. 3 | Weather response: demand by temperature bin, humidity and wind panels |
| Fig. 4 | Model comparison: MAE / RMSE with fold-level error bars |
| Fig. 5 | Feature ladder L0 → L4 |
| Fig. 6 | SHAP beeswarm (Random Forest) |
| Fig. 7 | SHAP ranking comparison, registered vs casual |
| Fig. 8 | Subgroup relative MAE improvement |

---

## Results (to be filled)

<!-- TODO: B and C fill after the holdout is opened on D3 -->

---

## Citation

If you use this repository, please cite the dataset:

> Fanaee-T, H., & Gama, J. (2013). *Bike Sharing Dataset*. UCI Machine Learning Repository. https://doi.org/10.24432/C5W894

---

## Licence

Code: MIT. Data: see the UCI repository terms. Raw data is not redistributed here.
