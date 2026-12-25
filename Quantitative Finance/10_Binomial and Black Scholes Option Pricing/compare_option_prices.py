"""Divya Pradip Patil | Option Checks"""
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

def european(spot, strike, years, rate, dividend, vol):
    # Black Scholes Merton prices use continuous rates and dividend yields
    d1 = (np.log(spot/strike) + (rate-dividend+.5*vol**2)*years) / (vol*np.sqrt(years))
    d2 = d1 - vol*np.sqrt(years)
    stock = spot*np.exp(-dividend*years)
    bond = strike*np.exp(-rate*years)
    return stock*norm.cdf(d1) - bond*norm.cdf(d2), bond*norm.cdf(-d2) - stock*norm.cdf(-d1)

def tree(spot, strike, years, rate, dividend, vol, steps, early=False):
    dt = years / steps
    up = np.exp(vol * np.sqrt(dt))
    down = 1 / up
    # CRR binomial tree uses risk neutral weights for backward induction
    p = (np.exp((rate - dividend)*dt) - down) / (up - down)
    assert 0 < p < 1
    stock = spot * up**np.arange(-steps, steps + 1, 2)
    option = np.maximum(stock - strike, 0)
    for step in range(steps-1, -1, -1):
        option = np.exp(-rate*dt) * (p*option[1:] + (1-p)*option[:-1])
        if early:
            # Exercise now only if that pays more than waiting
            spot_now = spot * up**np.arange(-step, step+1, 2)
            option = np.maximum(option, spot_now - strike)
    return option[0]

rows = []
for case in pd.read_csv(folder / "option_terms.csv").itertuples():
    args = (case.spot, case.strike, case.years, case.rate, case.dividend, case.vol)
    call, put = european(*args)
    asset = case.spot*np.exp(-case.dividend*case.years)
    bond = case.strike*np.exp(-case.rate*case.years)
    # Check put and call prices against the same discounted cash flows
    parity = call - put - asset + bond
    assert abs(parity) < 1e-9 and max(0, asset-bond) <= call <= asset
    for steps in [25, 50, 100, 200, 400, 800]:
        euro = tree(*args, steps)
        american = tree(*args, steps, early=True)
        assert american >= euro - 1e-8
        if case.dividend == 0:
            assert abs(american - euro) < 1e-8
        rows.append([case.name, steps, call, put, parity, euro, abs(euro-call), american, american-euro])
summary = pd.DataFrame(rows, columns="name steps call put parity tree error american premium".split())
for name, series in summary.groupby("name"):
    plt.plot(series.steps, series.error, ".-", label=name)
plt.ylabel("Absolute pricing error ($ per share)")
plt.xlabel("Tree steps")
plt.legend(frameon=False)
plt.tight_layout()
plt.savefig(out / "error_by_tree_size.png", dpi=180)
plt.close()
print(summary.round(5).to_string(index=False))
summary.to_csv(out / "tree_pricing_errors.csv", index=False)

# Change only the dividend yield on the in the money call
# An odd and an even tree help me see if the conclusion depends on the grid
terms = pd.read_csv(folder / "option_terms.csv").set_index("name").loc["High yield"]
rows = []
for q in [0., .02, .04, .06, .08, .10]:
    args = (terms.spot, terms.strike, terms.years, terms.rate, q, terms.vol)
    prices = []
    for n in [799, 800]:
        euro = tree(*args, n)
        american = tree(*args, n, early=True)
        assert american >= euro - 1e-8 and american >= terms.spot - terms.strike - 1e-8
        prices.append(american - euro)
    rows.append([q, euro, american, *prices, abs(prices[0] - prices[1])])
pd.DataFrame(rows, columns="yield european american premium799 premium800 gap".split()).to_csv(
    out / "dividend_yield_sensitivity.csv", index=False)
