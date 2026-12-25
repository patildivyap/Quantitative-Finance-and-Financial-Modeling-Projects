"""Divya Pradip Patil | Bonds"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import brentq

folder = Path(__file__).resolve().parent
out = folder / "results"
out.mkdir(exist_ok=True)
plt.rcParams.update({"figure.figsize": (8, 3.45), "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.prop_cycle": plt.cycler(color=["#22516b", "#b4592c", "#46856e", "#876795"])})

# Start with par yields quoted at the available maturities
quotes = pd.read_csv(folder / "treasury_par_yields.csv")
years = np.arange(0.5, 10.5, 0.5)
# Fill in the half years between quotes and convert percentages to decimals
par = np.interp(years, quotes.years, quotes.rate_pct) / 100
# Bootstrap the next discount factor using the earlier coupon values
discount = []
for rate in par:
    coupon = rate / 2
    # A bond issued at par should be worth 1 including the final principal
    last = (1 - coupon * sum(discount)) / (1 + coupon)
    discount.append(last)
    assert abs(coupon * sum(discount) + last - 1) < 1e-10

discount = np.array(discount)
spot = 2 * (discount ** (-1 / (2 * years)) - 1)
forward = 2 * (np.r_[1, discount[:-1]] / discount - 1)
pd.DataFrame(dict(year=years, par=par, discount=discount, spot=spot,
                  forward=forward)).to_csv(out / "spot_and_forward_rates.csv", index=False)

rows = []
for bond in pd.read_csv(folder / "bond_terms.csv").itertuples():
    periods = 2 * bond.years
    time = years[:periods]
    cash = np.full(periods, bond.face * bond.coupon / 2)
    cash[-1] += bond.face

    def price(rates):
        return np.sum(cash / (1 + rates / 2) ** (2 * time))

    zero = spot[:periods]
    value = price(zero)
    # Solve yield to maturity (YTM) as one rate matching the spot curve price
    ytm = brentq(lambda y: price(y) - value, -0.10, 0.30)
    pv = cash / (1 + ytm / 2) ** (2 * time)
    mac = sum(pv * time) / value
    mod = mac / (1 + ytm / 2)
    convex = sum(pv * time * (time + 0.5)) / (value * (1 + ytm / 2)**2)
    # Half the price difference between a 1 bp fall and a 1 bp rise gives DV01
    dv01 = (price(zero - .0001) - price(zero + .0001)) / 2

    # The short end falls 25 bp while the long end rises 75 bp
    steep = np.interp(time, [.5, 10], [-.0025, .0075])
    rows.append([bond.years, value, ytm, mac, mod, convex, dv01,
                 price(zero + .005) - value, price(zero - .005) - value,
                 price(zero + steep) - value, price(ytm + .005) - value,
                 value * (-mod * .005 + .5 * convex * .005**2)])
    assert abs(value - sum(cash * discount[:periods])) < .001
summary = pd.DataFrame(rows, columns="years value ytm macaulay modified convexity dv01 up50 down50 steepening yield_up50 approximation".split())
plt.bar(summary.years.astype(str) + " years", summary.dv01, width=.52)
plt.ylabel("Dollars per basis point")
plt.title("Change in value for a one basis point shift", loc="left")
plt.tight_layout()
plt.savefig(out / "dv01_by_maturity.png", dpi=180)
plt.close()
print(summary.round(5).to_string(index=False))
summary.to_csv(out / "bond_valuation_and_shocks.csv", index=False)

# Shift individual curve regions to calculate key rate DV01
# The three weights at any coupon date add up to one
buckets = [2, 5, 10]
result = []
for bond in pd.read_csv(folder / "bond_terms.csv").itertuples():
    t = years[:2 * bond.years]
    cash = np.full(len(t), bond.face * bond.coupon / 2)
    cash[-1] += bond.face
    zeros = spot[:len(t)]
    parts = []
    for shape in np.eye(3):
        bump = .0001 * np.interp(t, buckets, shape)
        down = cash / (1 + (zeros - bump) / 2)**(2*t)
        up = cash / (1 + (zeros + bump) / 2)**(2*t)
        parts.append((down.sum() - up.sum()) / 2)
    result.append([bond.years, *parts])
key = pd.DataFrame(result, columns=["years", "short", "middle", "long"])
key["parallel"] = summary.dv01
key["difference"] = key.iloc[:, 1:4].sum(axis=1) - key.parallel
assert key.difference.abs().max() < .001
key.to_csv(out / "key_rate_dv01.csv", index=False)
