# Reproducing PADDY

Run all commands from the repository root. The results were produced with Python 3.9 and the versions in
`requirements.txt`.

## 1. Check the reported numbers (a few seconds)

```bash
pip install -r requirements.txt
python results/verify.py
```

## 2. Rebuild every result

```bash
bash code/run_all.sh
```

This step uses only the files in `data/`. Random seeds are fixed, and a rerun gives the stored values. `logs/full_run.log` is
the output of this step, and `logs/extraction/` holds the download logs. The script runs these parts in order:

| Script | Output in `results/` | Used in the paper for |
|---|---|---|
| `ndvi_slopes.py 1` | `ndvi_slopes_64.json`, `panel_64districts.csv` | NDVI slopes in 64 districts, Table I, Figures 3 and 4 |
| `ndvi_slopes.py 100` | `ndvi_slopes_61.json`, `panel_61districts.csv` | Panel for the prediction experiments |
| `ndvi_robustness.py` | `ndvi_robustness.json` | Slopes without flagged districts, years or small Boro areas |
| `embedding_checks.py` | `checks_alphaearth_boro2017.json`, `checks_tessera_boro2017.json` | Figures 1 and 5 |
| `nonlinear_and_planted.py` | `nonlinear_and_planted.json` | Random forest, support vector machine, planted signals |
| `nonlinear_anomaly.py` | `nonlinear_anomaly.json` | Yield anomalies with nonlinear models |
| `incremental_and_history.py` | `incremental_and_history.json`, `gp_predictions.npz` | Tables II and III, divisions held out, exchanges, yield history, Gaussian process |
| `make_tables.py`, `make_figures.py` | `build/` | LaTeX tables and Figures 3 to 5 |

`panel_lib.py` holds the panel regressions and `gaussian_process.py` holds the covariance. `make_overview.py` writes the
TikZ source of Figure 2. `export_site.py` writes the numbers on the project page.

## 3. Download the satellite data again (optional)

`data/` already contains the extracted tables. To repeat the extraction:

```bash
pip install -r requirements-extract.txt
for y in 2016,2017 2018,2019 2020 2021,2022 2023 2024 2025; do python code/extract_modis.py $y; done
python code/extract_alphaearth.py
python code/tessera_points.py && python code/extract_tessera.py
```

No account is needed. `data/masks.npz` stores the Boro and cropland masks on the MODIS grid. If you delete it,
`extract_modis.py` builds it again from ESA WorldCover and from the 10 m Boro map `Boro_BGD_2017_V1.tif` of
Singha et al. (2019), which must be saved as `data/boro2017.tif`.

## Evaluation protocol

- **Held-out districts:** ten folds, seed 1. The target is the deviation from the average yield of the district, so this
  split is retrospective.
- **Held-out years and later years:** district averages, trends and feature scales come from the training years only.
- The Gaussian process and its primary split were fixed before its results were computed. The yield-history baselines
  were added afterwards.
- Intervals come from 4,000 bootstrap resamples of districts. The stored results also contain intervals from resampled
  years (`ylo`, `yhi`).
