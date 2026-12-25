"""Divya Pradip Patil | GME"""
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

from scipy.special import ndtr
# Generate common Monte Carlo shocks for GBM stock moves before trading impact
r, dt, realized, units = .05, 1/252, .40, 10000
shocks = np.random.default_rng(774).standard_normal((10000, 21))
moves = np.exp((r - .5*realized**2)*dt + realized*np.sqrt(dt)*shocks)

def call(s, strike, days, vol):
    time = days * dt
    width = vol * np.sqrt(time)
    d = (np.log(s / strike) + (r + .5*vol**2)*time) / width
    delta = ndtr(d)
    gamma = np.exp(-d**2/2) / (np.sqrt(2*np.pi)*s*width)
    premium = s*delta - strike*np.exp(-r*time)*ndtr(d-width)
    return premium, delta, gamma

def hedge(gamma_hedge, impact, hedge_vol=.30, strike=130):
    spot = np.full(len(shocks), 100.)
    premium, d1, g1 = call(spot, 110, 21, .35)
    price2, d2, g2 = call(spot, strike, 63, hedge_vol)
    options = units*g1/g2 if gamma_hedge else np.zeros_like(spot)
    shares = units*d1 - options*d2
    # Start with the premium received less the cost of the first hedge
    cash = units*premium - shares*spot - options*price2
    turnover = np.zeros_like(spot)
    for day in range(1, 21):
        before = spot * moves[:, day-1]
        _, d1, g1 = call(before, 110, 21-day, .35)
        _, d2, g2 = call(before, strike, 63-day, hedge_vol)
        # Use the second call for gamma hedging and shares for the remaining delta
        new_options = units*g1/g2 if gamma_hedge else np.zeros_like(spot)
        new_shares = units*d1 - new_options*d2
        order = new_shares - shares
        # Use the execution price after impact as the next day’s starting point
        spot = before * (1 + impact*1000*order)
        assert (spot > 0).all()
        price2 = call(spot, strike, 63-day, hedge_vol)[0]
        # Accrue interest on yesterday’s cash before paying for today’s trades
        cash = cash*np.exp(r*dt) - order*spot - (new_options-options)*price2
        turnover += abs(order)
        shares, options = new_shares, new_options
    # Sell the second call with 42 trading days left and settle the first call
    spot = spot*moves[:, -1]
    liquidation = shares*spot + options*call(spot, strike, 42, hedge_vol)[0]
    # Settle the short call after selling the remaining hedge
    net = cash*np.exp(r*dt) + liquidation - units*np.maximum(spot-110, 0)
    return net*np.exp(-r*21*dt), turnover.mean()

rows = []
paired = []
for gamma_hedge in [False, True]:
    name = "Delta gamma" if gamma_hedge else "Delta"
    for level in range(5):
        pnl, volume = hedge(gamma_hedge, level*1e-9)
        if level == 0:
            reference = pnl.copy()
        diff = pnl - reference
        # Compare each path with the zero impact path using the same random shocks
        loss = -pnl
        var = np.quantile(loss, .95)
        rows.append([name, level, pnl.mean(), pnl.std(ddof=1), var, loss[loss >= var].mean(),
                     (pnl < 0).mean(), volume])
        paired.append([name, level, diff.mean(), diff.std(ddof=1)/np.sqrt(len(diff)), (diff < 0).mean()])
summary = pd.DataFrame(rows, columns="hedge impact mean sd var95 es95 loss_rate turnover".split())
pd.DataFrame(paired, columns="hedge impact change paired_se worse".split()).to_csv(out / "paired_path_changes.csv", index=False)
# Check the simulated delta hedge against the price difference from changing volatility
fair = units*(call(100,110,21,.35)[0] - call(100,110,21,realized)[0])
assert abs(summary.iloc[0]["mean"] - fair) < 4*summary.iloc[0].sd/np.sqrt(len(shocks))
# Changing only the second option tells me how much the positive result depends on its price
rows = []
for iv in [.25, .30, .35, .40, .45]:
    pnl, volume = hedge(True, 2e-9, iv)
    rows.append([iv, pnl.mean(), pnl.std(ddof=1), volume])
pd.DataFrame(rows, columns="vol mean sd turnover".split()).to_csv(out / "hedge_volatility_sensitivity.csv", index=False)
for name, group in summary.groupby("hedge"):
    plt.plot(group.impact, group["mean"], "o-", label=name)
plt.xlabel("Impact coefficient in billionths per share")
plt.ylabel("Mean discounted P&L ($)")
plt.legend(frameon=False)
plt.tight_layout()
plt.savefig(out / "mean_pnl_by_impact.png", dpi=180)
plt.close()
print(summary.round(5).to_string(index=False))
summary.to_csv(out / "hedge_pnl_and_risk.csv", index=False)
