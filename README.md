# PADDY

Placebo And Detrending Diagnostics for Yield: four checks that show whether satellite data add information about crop
yield or only identify the year.

**Status:** under double-blind review. Author names are withheld.

## Results

Boro rice in Bangladesh. All numbers come from the files in `results/`.

| Yield variation explained in held-out districts (61 districts, 2017 to 2024) | NDVI | TESSERA | AlphaEarth |
|---|---:|---:|---:|
| Satellite data alone | 3.1% | 17.0% | 11.4% |
| Satellite data after the seven year directions are removed | 0.0% | 0.2% | -0.1% |
| Calendar year alone, without satellite data | 18.3% | 18.3% | 18.3% |

- In all 64 districts, mean NDVI has a positive slope with district effects and a negative slope once year effects are
  included, for each of four crop masks.
- Satellite features added to the calendar do not reliably reduce the error.
- For a held-out year, the average yield of the adjacent seasons (RMSE 0.171 t/ha) is as accurate as a Gaussian process
  with satellite features (0.172 to 0.174 t/ha). The trend baseline has an error of 0.221 t/ha.

## Check the numbers

```bash
pip install -r requirements.txt
python results/verify.py
```

The script recomputes the main slopes and errors from the saved panels and compares them with the stored results.

## Contents

| Path | Contents |
|---|---|
| `index.html`, `static/` | Project page with interactive charts and a map of the districts |
| `data/` | Every input table: yields, NDVI, embeddings, masks and boundaries ([description](data/README.md)) |
| `code/` | Extraction scripts, the four checks, models, tables and figures |
| `logs/` | Logs of the satellite extraction and of the full run that produced `results/` |
| `build/` | LaTeX tables and figures of the paper, written by the scripts |
| `results/` | Every stored result, the two analysis panels and `verify.py` |
| `REPRODUCE.md` | How to rebuild each result, table and figure |
| `LICENSE.md` | Licenses of the code, the results and each data source |

To view the page from a local copy, run `python -m http.server` and open `http://localhost:8000`.
