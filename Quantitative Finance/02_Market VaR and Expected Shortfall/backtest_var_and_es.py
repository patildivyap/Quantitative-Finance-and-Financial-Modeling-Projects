"""Divya Pradip Patil | Market Risk"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import norm

folder = Path(__file__).resolve().parent
out = folder / "results"
out.mkdir(exist_ok=True)
plt.rcParams.update({"figure.figsize": (8, 3.45), "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.prop_cycle": plt.cycler(color=["#22516b", "#b4592c", "#46856e", "#876795"])})


# Convert yen per dollar into dollars per yen
data = pd.read_csv(folder / "fx_and_treasury_history.csv", index_col="date", parse_dates=True)
assert data.index.is_unique and data.index.is_monotonic_increasing
assert data.notna().all().all() and data.index.to_series().diff().max().days <= 5
fx = data[["usd_per_eur", "usd_per_gbp"]].copy()
fx["yen"] = 1 / data.jpy_per_usd
returns = fx.pct_change()
returns.columns = ["EUR", "GBP", "JPY"]
# Approximate the five year bond return using a modified duration of 4.5
returns["Bond"] = -4.5 * data.five_year_pct.diff() / 100
returns = returns.dropna()
weights = np.array([.25, .15, .10, .50])
assert np.isclose(weights.sum(), 1)

# A loss is positive here. Each day starts with the same $1 million allocation
loss = -(returns @ weights) * 1_000_000
rng = np.random.default_rng(774)
rows = []
window = 250
for i in range(window, len(loss)):
    # Stop before today so the forecast uses only past losses
    past = loss.iloc[i-window:i].to_numpy()
    average, std = past.mean(), past.std(ddof=1)
    # Monte Carlo draws losses from the same normal distribution as parametric VaR
    simulated = rng.normal(average, std, 10000)
    for level in [.95, .99]:
        z = norm.ppf(level)
        # The upper tail contains the largest losses
        hist = np.quantile(past, level)
        mc = np.quantile(simulated, level)
        rows.append([loss.index[i], level, loss.iloc[i], hist, past[past >= hist].mean(),
                     average + std * z, average + std * norm.pdf(z) / (1 - level),
                     mc, simulated[simulated >= mc].mean()])

# Each date should have two rows, one per confidence level
test = pd.DataFrame(rows, columns="date level loss Historical ES1 Normal ES2 Simulation ES3".split())
test.to_csv(out / "daily_var_es.csv", index=False)
stats = []
for level, sample in test.groupby("level"):
    for method, es in zip(["Historical", "Normal", "Simulation"], ["ES1", "ES2", "ES3"]):
        # Backtest a VaR breach only if the realized loss exceeds the prior forecast
        hit = sample.loss > sample[method]
        assert (sample[es] >= sample[method]).all()
        stats.append([method, level, len(sample), hit.sum(), hit.mean(),
                      sample[method].mean(), sample[es].mean()])
summary = pd.DataFrame(stats, columns="method level days breaches rate mean_var mean_es".split())
sample = test[test.level == .99]
plt.plot(sample.date, sample.loss, lw=.65, label="Loss")
plt.plot(sample.date, sample.Historical, lw=1.3, label="Historical 99% VaR")
plt.ylabel("USD")
plt.legend(ncol=2, frameon=False)
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig(out / "daily_losses_vs_historical_var.png", dpi=180)
plt.close()
print(summary.round(5).to_string(index=False))
summary.to_csv(out / "breaches_by_method.csv", index=False)

# Measure the size of each miss as well as the number of misses
methods = ["Historical", "Normal", "Simulation"]
hits = sample[methods].lt(sample.loss, axis=0)
exceptions = sample.loc[hits.any(axis=1), ["date", "loss"] + methods].copy()
exceptions["methods_breached"] = hits.sum(axis=1)
exceptions.to_csv(out / "var_breach_dates.csv", index=False)

# Keep the evaluation dates the same for both windows
rows = []
for lookback in [250, 500]:
    forecast = loss.shift(1).rolling(lookback).quantile(.99).iloc[500:]
    excess = loss.iloc[500:] - forecast
    missed = excess[excess > 0]
    rows.append([lookback, len(excess), len(missed), forecast.mean(),
                 missed.mean(), missed.max(), missed.idxmax().date()])
    if lookback == 250:
        assert np.allclose(forecast, sample.Historical.tail(len(forecast)))
pd.DataFrame(rows, columns="window days breaches mean_var mean_excess worst_excess date".split()).to_csv(
    out / "window_comparison.csv", index=False)
