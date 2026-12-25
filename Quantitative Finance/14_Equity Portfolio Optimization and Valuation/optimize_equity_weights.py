"""Divya Pradip Patil | Equities"""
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

from scipy.optimize import minimize_scalar

returns = pd.read_csv(folder / "monthly_equity_returns.csv", index_col="date", parse_dates=True)
assert returns.index.is_monotonic_increasing and returns.index.is_unique
train = returns.loc[:"2025-08-29"]
later = returns.loc["2025-09-01":]
assert len(train) == 60 and len(later) == 3
# Convert the risk free rate to monthly units for Sharpe optimization
rf = (1 + .041434)**(1/12) - 1

def optimize(sample, cash_rate):
    stocks = sample[["XOM", "AMZN"]]
    avg = stocks.mean().to_numpy()
    cov = stocks.cov().to_numpy()
    def sharpe(w):
        mix = np.array([w, 1-w])
        return (mix @ avg - cash_rate)/np.sqrt(mix @ cov @ mix)
    fit = minimize_scalar(lambda w: -sharpe(w), bounds=(0, 1), method="bounded")
    assert fit.success
    best = max([0, fit.x, 1], key=sharpe)
    assert sharpe(best) >= max(sharpe(w) for w in np.linspace(0,1,101)) - 1e-9
    return best, sharpe(best)

rows = []
for months in [36, 48, 59, 60]:
    w, sr = optimize(train.tail(months), rf)
    mix = w*train.XOM + (1-w)*train.AMZN
    rows.append([months, w, 1-w, mix.tail(months).mean(), mix.tail(months).std(), sr])
pd.DataFrame(rows, columns="months XOM AMZN mean sd sharpe".split()).to_csv(out / "optimal_weights_by_window.csv", index=False)
# Reset both weights at the start of each later interval
summary = later.copy()
summary["portfolio"] = w*later.XOM + (1-w)*later.AMZN
summary["equal"] = .5*(later.XOM + later.AMZN)
summary = summary[["portfolio","equal","SPX"]]
levels = (1+summary).cumprod()*100
levels.to_csv(out / "benchmark_wealth_paths.csv")
summary = summary.reset_index()
# Value EPS times the exit P/E multiple plus dividend using CAPM discounting
valuation = []
for stock, eps, dividend, start, multiple in [("XOM",7.42,4.15,119.03,12.38),
                                             ("AMZN",7.89,0,222.55,24.31)]:
    beta = train[stock].cov(train.SPX)/train.SPX.var()
    hurdle = .034 + beta*(.065-.034)
    for factor in [.8, 1., 1.2]:
        exit_price = eps * multiple * factor
        # The dividend is cash to the investor. Earnings are already in the exit price
        value = (exit_price + dividend)/(1+hurdle)
        valuation.append([stock, beta, hurdle, eps, multiple*factor, dividend, start, value, value/start-1])
pd.DataFrame(valuation, columns="stock beta rate eps multiple dividend start value gap".split()).to_csv(
    out / "exit_multiple_sensitivity.csv", index=False)
for col in levels:
    plt.plot(["Aug 29","Sep 30","Oct 31","Nov 18"], [100]+levels[col].tolist(), "o-", label=col.title() if col != "SPX" else "S&P 500")
plt.xlabel("2025 with a partial final month")
plt.ylabel("Value of $100")
plt.legend(frameon=False, ncol=3)
plt.tight_layout()
plt.savefig(out / "growth_of_100_dollars.png", dpi=180)
plt.close()
print(summary.round(5).to_string(index=False))
summary.to_csv(out / "allocation_and_performance.csv", index=False)
