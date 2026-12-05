# When Is Bike-Sharing Demand Predictable?

**A Machine Learning Approach to Hourly Demand Forecasting**

CSS5230 Introduction to Machine Learning for Social Science · Group Four · The Chinese University of Hong Kong, Shenzhen

> **Status**: the analysis is complete and reproducible — all eight figures and all three
> tables are in the repository, and notebooks 01–04 re-execute end to end. The report itself
> is part-written: §II, §III (3.1–3.3) and §IV (4.1) are assembled in `report/Report.docx`;
> the §3.4–3.5 and §IV (4.2–4.5) prose, §V and §VI are still open. See [Progress](#progress).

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
| **B** Modelling & validation | `notebooks/03_models.ipynb`, `run_all.py`, Table 1–2, Fig. 4–5 | D3–D4 | 🟡 |
| **C** Interpretation & subgroups | `notebooks/04_shap_and_subgroups.ipynb`, Table 3, Fig. 6–8 | D3–D4 | 🟡 |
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
| `P.caption(text, ax)` | one-line note under the axes. **Not used in the report**: captions are set in the Word file, so the PNGs carry no baked-in text |
| `P.PALETTE` | the five shared colours, if you need them directly |

**Check it works** before writing real figures:

```bash
python src/plots.py
```

It writes two `_selftest_*.png` files into `results/figures/`. Those are ignored by git; delete them afterwards.

## Progress

### Setup (D1)

- [x] Repository skeleton, `.gitignore`, `requirements.txt`
- [x] Report outline with section word budgets and the figure/table register (`report/outline.md`)
- [x] Submission checklist (`report/qa_checklist.md`)
- [x] Reference library in Zotero (8 entries)
- [x] Python environment and dependencies installed

### Writing

- [x] **§II Introduction** — 544 words, 8 citations, claims checked against source abstracts
- [x] **§III Methodology 3.1–3.3** — data, forecast origin, feature ladder (Role A)
- [ ] §III 3.4 Validation — *Role B*
- [x] **§IV 4.1 Descriptive patterns** — 349 words, Fig. 1–3 (Role D)
- [ ] §IV 4.2–4.5 — *Roles B and C*
- [ ] §I Title and Abstract — *needs results*
- [ ] §V Discussion
- [ ] §VI Conclusion — *needs results*
- [ ] §VII References (renumbered from the current `References` heading at final assembly)

### Analysis and figures

- [x] Data cleaning and feature ladder L0–L4 (`run_role_a.py`, 11 leakage tests)
- [x] EDA figures (Fig. 1–3) (`run_role_d.py`)
- [x] Model comparison (Table 1, Fig. 4) — Role B
- [x] Feature ladder results (Table 2, Fig. 5) — Role B
- [x] SHAP analysis (Fig. 6–7) — Role C
- [x] Subgroup analysis (Table 3, Fig. 8) — Role C

### Delivery

- [ ] Report PDF (sections I–VII)
- [ ] Slides (16 pages)
- [ ] Presentation video (20 minutes, 4 × 5 min)
- [ ] Public repository tagged `v1.0`

---

## Project Structure

Each role's files carry the role in their name (`run_role_a.py`, `run_role_d.py`,
`role_a_audit/`) and the notebooks are numbered 01–04 in role order. Code that more than one role
imports stays in the shared `src/` package, because every notebook reaches it with
`from src.data import ...` from the repository root. Splitting `src/` by owner would mean rewriting
those import lines in A's files, which this repository deliberately does not do.

**Start with `notebooks/CSS5230_full_pipeline.ipynb`.** It is the four role notebooks concatenated
in project order — A, D, B, C — with a banner opening each part that names the owner and lists what
that part produces. The four numbered notebooks are the editable source; the merged one is the
reading copy, so edit the part and re-merge rather than editing it directly.

### Shared

| Path | Description |
|---|---|
| `data/raw/` | The four original UCI files, unmodified |
| `config.yaml` | Data URL and checksums, split dates, ladder definitions, peak hours, CV settings |
| `src/` | The importable package, used by every notebook and script |
| `notebooks/CSS5230_full_pipeline.ipynb` | The whole analysis, parts 1–4 in project order, one banner per role |
| `requirements.txt` · `.gitignore` · `README.md` | Project scaffolding |

### Role A — data and features

| Path | Description |
|---|---|
| `src/data.py` | Archive and checksum verification, cleaning onto the regular hourly grid, daily reconciliation |
| `src/features.py` | Target-specific one-hour-ahead designs L0–L4, with a recorded availability time per column |
| `src/pipeline.py` | Fold-local preprocessing; the modelling entry point for B |
| `run_role_a.py` | Rebuilds `outputs/` (git-ignored) and the audit |
| `notebooks/01_data_and_features.ipynb` | Data audit, cleaning, feature ladder, availability checks |
| `tests/test_no_leakage.py` | 11 tests: clock lookup for every lag, fold boundaries, future-data perturbation, cross-target isolation |
| `results/tables/role_a_audit/` | `audit.json` — every check and count in §3.1 · `cv_folds.csv` — the five fold boundaries |

### Role B — models and validation

| Path | Description |
|---|---|
| `notebooks/03_models.ipynb` | Inner expanding-window CV, hyperparameter search, one holdout scoring, the L0–L4 ladder (Table 1–2, Fig. 4–5) |
| `run_all.py` | Runs notebooks 01 → 04 in order; a missing notebook is skipped with a warning |
| `results/tables/table1_model_comparison.csv` | Table 1 — the two baselines and three models on the holdout |
| `results/tables/table2_feature_ladder.csv` | Table 2 — holdout MAE and ΔMAE per feature level |
| `results/tables/holdout_by_target.csv` | Supporting `casual` / `registered` scores for Role C |

### Role C — interpretation and subgroups

| Path | Description |
|---|---|
| `notebooks/04_shap_and_subgroups.ipynb` | SHAP on the three forests, Table 3, Fig. 6–8 |
| `results/tables/table3_subgroup_errors.csv` | Table 3 — MAE, relative improvement and paired-bootstrap 95 % intervals per subgroup |
| `results/tables/shap_importance_by_target.csv` | mean&#124;SHAP&#124; per feature, in rentals per hour, for the three targets |
| `results/tables/shap_share_by_target.csv` | The same, as a share of each model's total — the scale Fig. 7 uses |

### Role D — figures and report

| Path | Description |
|---|---|
| `src/plots.py` | Figure style and save helpers; B, C and D all import it |
| `run_role_d.py` | Builds Fig. 1–3 and prints every number quoted in §4.1 |
| `notebooks/02_eda.ipynb` | Demand over time, hour × weekday, weather response (Fig. 1–3) |
| `results/figures/` | Fig. 1–8 at 300 dpi |
| `report/Report.docx` | The assembled report, sections I–VII |
| `report/outline.md` | Section word budgets and the figure/table register the team writes against |
| `report/qa_checklist.md` | Submission checklist |

### Not written yet

`slides/` (D).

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

The archive is committed as well, so `src.data.acquire()` verifies every SHA-256 offline and never has to reach the UCI server. The expected digests live in `config.yaml`. A git checkout can normalise line endings in the extracted text files; `acquire()` compares them with that in mind.

> **Record count.** The extracted hourly CSV and the author's README agree on 17,379 records, while UCI's web metadata reports 17,389. This project uses the CSV record count, which is what the models actually see.

> **Units.** `temp`, `atemp`, `hum` and `windspeed` are **normalised, not in their original units**. Axis labels and text therefore read "normalized units" — never °C, %, or m·s⁻¹.

Two properties of the file that the analysis has to account for, both verified against the data:

- **`weekday` is coded 0 = Sunday … 6 = Saturday** (2011-01-01 is a Saturday and carries `weekday = 6`), unlike Python's Monday-based convention.
- **The hourly grid is incomplete.** 731 days × 24 hours = 17,544 slots exist, but the file has 17,379 rows, so 165 hours are absent. Lags and rolling features must therefore be built after reindexing to a complete hourly index, not by shifting rows.

Licence: **CC BY 4.0**, which permits redistribution with attribution. Cite as shown under [Citation](#citation).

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

Python 3.10+ (developed on 3.12.10). The raw data is committed, so no download is needed.

```bash
# 1. install
pip install -r requirements.txt

# 2. clean, build the L0-L4 designs, write the audit
python run_role_a.py
#    prints: 17,379 observed hours, 165 gaps, 14,646 development examples per target
#    writes: outputs/   (ignored by git, ~50 MB, fully reproducible from the committed CSVs)

# 3. leak tests: lags, fold boundaries, future-data perturbation
python -m unittest discover -s tests -v

# 4. rebuild Fig. 1-3 and print every number quoted in Section 4.1
python run_role_d.py

# 5. every notebook in stage order, re-executed and written back in place
python run_all.py
#    -> Random forest uses n_jobs=-1; even pinned to one core the whole run finishes
#       in a few minutes
#    -> a notebook that is not in the repository yet is skipped with a warning

# 6. or open them interactively — start with the merged notebook
jupyter lab notebooks/CSS5230_full_pipeline.ipynb
```

`results/tables/role_a_audit/` holds two of the small files that step 2 writes into `outputs/`: `audit.json` (every count and check behind §3.1) and `cv_folds.csv` (the five fold boundaries). They are committed so the audit can be read without running anything, and they are 4 KB rather than 50 MB.

`notebooks/01_data_and_features.ipynb` reads `outputs/missing_hours.csv` and `outputs/cv_folds.csv`, so step 2 has to run before that notebook is opened. `notebooks/02_eda.ipynb` reads the raw CSVs directly and does not. The merged notebook inherits that dependency: run step 2 once before *Restart & Run All* on it.

`outputs/` is not committed on purpose: it is a deterministic product of `run_role_a.py` from the committed CSVs, and the three availability tables alone are 26 MB. Committing it would store the same information twice.

---

## Visualisations

| Figure | Content |
|---|---|
| Fig. 1 | Daily mean demand over time, with warm-up, train / holdout boundary and holdout shaded |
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

> Fanaee-T, H. (2013). *Bike Sharing* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5W894

---

## Licence

Code: MIT. The dataset is **CC BY 4.0** and is redistributed here in its original, unmodified form with attribution, which that licence permits.
