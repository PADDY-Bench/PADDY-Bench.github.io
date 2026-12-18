#!/bin/bash
# Rebuild every result in results/ from the files in data/. Run from the repository root.
set -e
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2}
python3 code/ndvi_slopes.py 1        # 64 districts: Table I, Figures 3 and 4
python3 code/ndvi_slopes.py 100      # 61 districts: panel for the prediction experiments
python3 code/ndvi_robustness.py
python3 code/embedding_checks.py boro2017
python3 code/embedding_checks.py boro2017 results/checks_tessera_boro2017.json data/tessera_district.csv
python3 code/nonlinear_and_planted.py
python3 code/nonlinear_anomaly.py
python3 code/incremental_and_history.py   # Tables II and III
python3 code/make_tables.py build/tables
python3 code/make_figures.py build/figures
python3 code/export_site.py          # numbers on the project page
python3 results/verify.py
