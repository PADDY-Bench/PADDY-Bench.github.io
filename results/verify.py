"""Recompute the main numbers of the paper from the saved panels with numpy and pandas only (a few seconds).
Each line compares a fresh value with the value stored by the full analysis. Run from the repository root."""
import json
import sys

import numpy as np
import pandas as pd

failed = 0


def check(name, new, old, tol=5e-4):
    global failed
    ok = abs(new - old) < tol
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name:62s} {new:8.4f}  stored {old:8.4f}")


S = json.load(open("results/ndvi_slopes_64.json"))
V = json.load(open("results/incremental_and_history.json"))
A = pd.read_csv("results/panel_64districts.csv")


def within(x, g):
    return x - x.groupby(g).transform("mean")


print("NDVI in", A.d.nunique(), "districts,", A.y.min(), "to", A.y.max())
for m in ("none", "cropland", "boro2017", "hybrid"):
    x = A["mean_" + m]
    x = (x - x.mean()) / x.std()
    xd, yd = within(x, A.d), within(A.yld, A.d)
    shared = xd.groupby(A.y).transform("mean")
    u, v = xd - shared, yd - yd.groupby(A.y).transform("mean")
    o = S["m64"][m]["mean"]
    check(f"mean NDVI, {m}: slope, district effects", (xd @ yd) / (xd @ xd), o["fe"]["b"])
    check(f"mean NDVI, {m}: slope, district and year effects", (u @ v) / (u @ u), o["twfe"]["b"])
    check(f"mean NDVI, {m}: shared part", (shared @ yd) / (xd @ xd), o["common_share_var"] * o["b_common"])

P = pd.read_csv("results/panel_61districts.csv")
P = P[P.y >= 2017].sort_values(["d", "y"])
Y = P.pivot(index="d", columns="y", values="yld").values
D, T = Y.shape
print("\nPrediction in", D, "districts,", T, "years")
Yt = Y - Y.mean(1, keepdims=True)
fold = np.random.default_rng(1).permutation(D) % 10
cal = np.zeros_like(Y)
for k in range(10):
    cal[fold == k] = Yt[fold != k].mean(0)


def rmse(e):
    return float(np.sqrt(np.nanmean(e ** 2)))


c = V["district"]["calendar"]
check("calendar, held-out districts: RMSE", rmse(Yt - cal), c["rmse"])
check("calendar, held-out districts: variation explained", 1 - ((Yt - cal) ** 2).sum() / (Yt ** 2).sum(), c["r2w"])
t = np.arange(T) - 3.0
trend, adjacent = np.zeros_like(Y), np.zeros_like(Y)
for j in range(T):
    r = np.arange(T) != j
    m = Y[:, r].mean(1)
    b = ((t[r] - t[r].mean()) * (Y[:, r] - m[:, None])).sum() / (D * ((t[r] - t[r].mean()) ** 2).sum())
    trend[:, j] = m + b * (t[j] - t[r].mean())
    adjacent[:, j] = Y[:, [i for i in (j - 1, j + 1) if 0 <= i < T]].mean(1)
check("trend baseline, held-out years: RMSE", rmse(Y - trend), V["time_year"]["trend"]["rmse"])
check("adjacent seasons, held-out years: RMSE", rmse(Y - adjacent), V["time_year"]["nearest year(s)"]["rmse"])

G = np.load("results/gp_predictions.npz")
for split, target in (("district", Yt), ("year", Y), ("forward", Y)):
    for k in ("geo", "geo+x:tessera", "geo+x:aef"):
        check(f"Gaussian process {k}, {split}: RMSE", rmse(target - G[f"{split}|{k}"].reshape(D, T)), V["gp"][f"{split}|{k}"]["rmse"])

print("\nall checks passed" if not failed else f"\n{failed} checks failed")
sys.exit(failed > 0)
