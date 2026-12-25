"""Divya Pradip Patil | Portfolio"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

folder = Path(__file__).resolve().parent
out = folder / "results"
out.mkdir(exist_ok=True)
plt.rcParams.update({"figure.figsize": (8, 3.45), "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.prop_cycle": plt.cycler(color=["#22516b", "#b4592c", "#46856e", "#876795"])})


# Invert the yen quote so all currency returns are measured in dollars
data = pd.read_csv(folder / "fx_and_treasury_history.csv", index_col="date", parse_dates=True)
assert data.index.is_unique and data.index.is_monotonic_increasing
assert data.notna().all().all() and data.index.to_series().diff().max().days <= 5
fx = data[["usd_per_eur", "usd_per_gbp"]].copy()
fx["yen"] = 1 / data.jpy_per_usd
returns = fx.pct_change()
returns.columns = ["EUR", "GBP", "JPY"]
# Use 4.5 as the modified duration of the five year bond
returns["Bond"] = -4.5 * data.five_year_pct.diff() / 100
returns = returns.dropna()
weights = np.array([.25, .15, .10, .50])
assert np.isclose(weights.sum(), 1)

# The benchmark holds a larger bond position
benchmark = np.array([.15, .10, .05, .70])
assert np.isclose(benchmark.sum(), 1)
comparison = pd.DataFrame({"Portfolio": returns @ weights, "Benchmark": returns @ benchmark})
active = comparison.Portfolio - comparison.Benchmark
wealth = (1 + comparison).cumprod()
# Start the running high at one when measuring maximum drawdown
drawdown = wealth / wealth.cummax().clip(lower=1) - 1
# Tracking error measures variation in the daily differences from the benchmark
tracking = active.std() * np.sqrt(252)
summary = pd.DataFrame({"annual_return": wealth.iloc[-1]**(252 / len(returns)) - 1,
                        "volatility": comparison.std() * np.sqrt(252),
                        "max_drawdown": drawdown.min()}).rename_axis("name").reset_index()
comparison["active"] = active
comparison["rolling_beta"] = (comparison.Portfolio.rolling(63).cov(comparison.Benchmark)
                              / comparison.Benchmark.rolling(63).var())
comparison.to_csv(out / "daily_returns_and_beta.csv")
pd.DataFrame([dict(tracking_error=tracking, information_ratio=active.mean()*252/tracking,
                   average_active=active.mean()*252)]).to_csv(out / "active_return_metrics.csv", index=False)
# Use the annualized covariance matrix to include joint price movements
cov = returns.cov() * 252
risk = np.sqrt(weights @ cov @ weights)
marginal = (cov @ weights) / risk
# This allocates total volatility to the individual holdings
component = marginal * weights
assert np.isclose(component.sum(), risk)
assert np.isclose(risk, summary.volatility.iloc[0])
pd.DataFrame(dict(weight=weights, benchmark=benchmark, marginal=marginal,
                  contribution=component, share=component/risk)).to_csv(out / "volatility_contributions.csv", index_label="asset")
plt.plot(wealth.index, wealth * 100)
plt.legend(wealth.columns, frameon=False)
plt.ylabel("Index starting at 100")
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig(out / "indexed_portfolio_wealth.png", dpi=180)
plt.close()
print(summary.round(5).to_string(index=False))
summary.to_csv(out / "portfolio_vs_benchmark.csv", index=False)

# Split tracking error across differences from benchmark weights
tilt = weights - benchmark
active_risk = tilt * (cov @ tilt) / tracking
assert np.isclose(active_risk.sum(), tracking)
# Move five percentage points from euros to bonds and recalculate risk
trial = weights + np.array([-.05, 0, 0, .05])
assert np.isclose(trial.sum(), 1)
check = (returns @ trial - comparison.Benchmark).std() * np.sqrt(252)
revised = (trial - benchmark) * (cov @ (trial - benchmark)) / check
assert np.isclose(revised.sum(), check)
pd.DataFrame(dict(active_weight=tilt, contribution=active_risk, revised_weight=trial,
                  revised_contribution=revised)).to_csv(out / "tracking_error_decomposition.csv", index_label="asset")
