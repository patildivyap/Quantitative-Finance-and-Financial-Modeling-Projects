"""Divya Pradip Patil | FX Exposure"""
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

# Both trades face the same counterparty and settle in month 12
spot, usd, eur, vol = 1.10, .04, .025, .12
quantity = np.array([2_000_000, -1_500_000])
strike = np.array([1.11, 1.12])
paths = 20000
rng = np.random.default_rng(774)
rates = np.full(paths, spot)
rows = []
lags = []
posted = np.zeros(paths)
for month in range(13):
    if month:
        # Each path gets a fresh monthly shock. Both forwards use the same exchange rate
        shock = rng.standard_normal(paths)
        rates *= np.exp((usd - eur - .5 * vol**2) / 12 + vol * shock / np.sqrt(12))
    remaining = 1 - month / 12
    # Discount each currency at its own interest rate
    values = quantity * (rates[:, None] * np.exp(-eur * remaining)
                         - strike * np.exp(-usd * remaining))
    # Without netting, a loss on one trade cannot reduce exposure on the other
    gross = np.maximum(values, 0).sum(axis=1)
    net = np.maximum(values.sum(axis=1), 0)
    # The counterparty posts any excess above a $25,000 threshold immediately
    # The bank keeps exposure up to the threshold after collateral
    secured = np.minimum(net, 25000)
    # Only collateral from the previous month is available here
    lagged = np.maximum(net - posted, 0)
    posted = np.maximum(net - 25000, 0)
    assert np.all(lagged <= net)
    lags.append([month, np.quantile(net, .95), np.quantile(secured, .95),
                 np.quantile(lagged, .95), np.mean(lagged > 25000 + 1e-6)])
    assert (secured <= net).all() and (net <= gross + 1e-7).all()
    rows.append([month, gross.mean(), net.mean(), np.quantile(gross, .95),
                 np.quantile(net, .95), np.quantile(net, .99), np.quantile(secured, .95)])
    if month == 6:
        pd.DataFrame(dict(spot=rates, long=values[:, 0], short=values[:, 1],
                          gross=gross, net=net)).to_csv(out / "month_six_trade_values.csv", index=False)
# Month 12 is immediately before settlement. Both trades then expire
summary = pd.DataFrame(rows, columns="month gross_EE net_EE gross95 net95 net99 secured95".split())
for col, label in zip(["gross95", "net95", "secured95"], ["Gross", "Netted", "With collateral"]):
    plt.plot(summary.month, summary[col] / 1000, label=label)
plt.legend(frameon=False)
plt.xlabel("Months since inception (month 12 before settlement)")
plt.ylabel("95% exposure ($ thousands)")
plt.tight_layout()
plt.savefig(out / "exposure_by_netting_rule.png", dpi=180)
plt.close()
print(summary.round(5).to_string(index=False))
summary.to_csv(out / "monthly_exposure_metrics.csv", index=False)

# The lagged case holds the previous month’s collateral until the next reset
timing = pd.DataFrame(lags, columns=["month", "net95", "instant95", "lagged95", "above_limit"])
timing.to_csv(out / "collateral_delay_effect.csv", index=False)
