"""Divya Pradip Patil | IV Review"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sys
from sklearn.tree import DecisionTreeRegressor
from sklearn.linear_model import LinearRegression

folder = Path(__file__).resolve().parent
out = folder / "results"
out.mkdir(exist_ok=True)
plt.rcParams.update({"figure.figsize": (8, 3.45), "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.prop_cycle": plt.cycler(color=["#22516b", "#b4592c", "#46856e", "#876795"])})

# Pass the original SPX file as an argument to repeat the historical study
if len(sys.argv) > 1:
    data = pd.read_csv(sys.argv[1])
    out = folder / "spx_results"
    out.mkdir(exist_ok=True)
else:
    data = pd.read_csv(folder / "simulated_spx_calls.csv")
data = data.rename(columns={"Time to Maturity in Year": "years", "SPX Return": "ret",
                            "Delta": "delta", "Implied Volatility Change": "change"})
data = data.dropna(subset=["Date", "years", "ret", "delta", "change"]).copy()
data["Date"] = pd.to_datetime(data.Date.astype(str), format="%Y%m%d")
assert (data.years > 0).all()
# Keep all options from a trading day together
dates = sorted(data.Date.unique())
cut1, cut2 = dates[int(len(dates)*.60)], dates[int(len(dates)*.80)]
train = data[data.Date < cut1]
valid = data[(data.Date >= cut1) & (data.Date < cut2)]
test = data[data.Date >= cut2].copy()
assert train.Date.max() < valid.Date.min() <= valid.Date.max() < test.Date.min()

def inputs(frame):
    # The same day index return is known here, so this is a conditional estimate
    x = frame.ret / np.sqrt(frame.years)
    return np.column_stack([x, x * frame.delta, x * frame.delta**2])

fit = LinearRegression().fit(inputs(train), train.change)
rows = []
for name, sample in [("Training", train), ("Validation", valid), ("Later dates", test)]:
    for label, estimate in [("No change", np.zeros(len(sample))),
                            ("Regression", fit.predict(inputs(sample)))]:
        # Multiplying by 100 converts decimal errors to volatility points
        error = (estimate - sample.change) * 100
        rows.append([name, label, len(sample), sample.Date.min().date(), sample.Date.max().date(),
                     error.abs().mean(), np.sqrt((error**2).mean()), error.mean()])
summary = pd.DataFrame(rows, columns="split model n first last mae rmse bias".split())
test["error"] = (fit.predict(inputs(test)) - test.change) * 100
test["base"] = test.change.abs() * 100
test["abs_error"] = test.error.abs()
# Compare errors by remaining term and call delta
test["term"] = np.where(test.years <= .25, "Up to 3m", "Over 3m")
test["bucket"] = pd.cut(test.delta, [-np.inf,.3,.7,np.inf], labels=["Low","Middle","High"])
groups = test.groupby(["term","bucket"], observed=True).agg(
    n=("error","size"), mae=("abs_error","mean"), bias=("error","mean"), baseline=("base","mean"))
groups.to_csv(out / "regression_errors_by_group.csv")
assert groups.n.sum() == len(test)
plt.bar([f"{a}\n{b}" for a,b in groups.index], groups.mae, width=.55)
plt.ylabel("Mean absolute error (volatility points)")
plt.title("Later dates by maturity and call delta", loc="left")
plt.tight_layout()
plt.savefig(out / "regression_error_by_segment.png", dpi=180)
plt.close()
print(summary.round(5).to_string(index=False))
summary.to_csv(out / "regression_vs_no_change.csv", index=False)

# Give the tree the same three inputs and dates as the regression
# A leaf needs at least 1% of the training rows so a small group cannot set its own prediction
tree = DecisionTreeRegressor(max_depth=4, min_samples_leaf=.01, random_state=774)
tree.fit(inputs(train), train.change)
results = []
for name, sample in [("Training", train), ("Validation", valid), ("Later dates", test)]:
    for label, prediction in [("No change", np.zeros(len(sample))),
                              ("Regression", fit.predict(inputs(sample))),
                              ("Tree", tree.predict(inputs(sample)))]:
        err = 100 * (prediction - sample.change)
        results.append([name, label, len(err), err.abs().mean(), np.sqrt((err**2).mean()), err.mean()])
comp = pd.DataFrame(results, columns="period method n mae rmse bias".split())
comp.to_csv(out / "model_error_comparison.csv", index=False)
test["tree_error"] = 100 * (tree.predict(inputs(test)) - test.change)
test["tree_abs"] = test.tree_error.abs()
# Average by day too because all calls on one date share the same index return
daily = test.groupby("Date")[["base", "abs_error", "tree_abs"]].mean()
assert len(daily) == test.Date.nunique()
by_group = test.groupby(["term", "bucket"], observed=True).agg(
    n=("change","size"), baseline=("base","mean"), regression=("abs_error","mean"),
    tree=("tree_abs","mean"), tree_bias=("tree_error","mean"))
by_group.to_csv(out / "model_errors_by_group.csv")
pd.DataFrame([dict(dates=len(daily), wins=(daily.tree_abs < daily.abs_error).sum(),
                   regression=daily.abs_error.mean(), tree=daily.tree_abs.mean())]).to_csv(
    out / "daily_model_wins.csv", index=False)
print(comp.round(5).to_string(index=False))
