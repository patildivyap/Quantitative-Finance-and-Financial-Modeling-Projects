"""Divya Pradip Patil | AAPL"""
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

from scipy.stats import norm
from scipy.optimize import brentq

# Read the selected pair so the stress test works without the full archive
x = pd.read_csv(folder / "selected_call_and_put.csv").iloc[0]
s, k, r, q = x.spot, x.strike, x.rate, x.dividend
t = x.days / 365

def price(spot, vol, side):
    d1 = (np.log(spot/k) + (r-q+vol**2/2)*t) / (vol*np.sqrt(t))
    d2 = d1 - vol*np.sqrt(t)
    # A sign of 1 prices the call and a sign of -1 prices the put
    return side * (spot*np.exp(-q*t)*norm.cdf(side*d1) - k*np.exp(-r*t)*norm.cdf(side*d2))

def solve(mid, side):
    # Find the volatility that brings the model price back to the midpoint
    return brentq(lambda v: price(s, v, side) - mid, .0001, 4)

legs = [(1, solve(x.call, 1)), (-1, solve(x.put, -1))]
def value(spot, shift):
    return sum(price(spot, vol + shift, side) for side, vol in legs)

base = value(s, 0)
assert abs(base - x.call - x.put) < 1e-7
# Reprice just above and below the starting point to estimate each sensitivity
h = .02
delta = (value(s+h, 0) - value(s-h, 0)) / (2*h)
gamma = (value(s+h, 0) + value(s-h, 0) - 2*base) / h**2
vega = (value(s, .0001) - value(s, -.0001)) / .0002
benchmark = sum(price(s, x.realized63, side) for side, _ in legs)
pd.DataFrame([dict(call_iv=legs[0][1], put_iv=legs[1][1], base=base,
                   historical=benchmark, delta=delta, gamma=gamma, vega_per_point=vega/100
                   )]).to_csv(out / "straddle_sensitivities.csv", index=False)
rows = []
for move in [-.10, -.05, -.02, 0, .02, .05, .10]:
    for change in [-.05, -.025, 0, .025, .05]:
        # A change of .05 means five volatility points on both options
        full = value(s*(1+move), change) - base
        approx = delta*s*move + .5*gamma*(s*move)**2 + vega*change
        rows.append([move, change, full, approx, approx - full])
summary = pd.DataFrame(rows, columns="move iv_change full approximation error".split())
assert abs(summary.loc[(summary.move==0) & (summary.iv_change==0), "full"].item()) < 1e-8
fixed = summary[summary.iv_change == 0]
plt.plot(fixed.move*100, fixed.full, "o-", label="Full repricing")
plt.plot(fixed.move*100, fixed.approximation, "o-", label="Local estimate")
plt.xlabel("Stock price change (%) with volatility held fixed")
plt.ylabel("Change per share ($)")
plt.legend(frameon=False)
plt.tight_layout()
plt.savefig(out / "repricing_vs_greeks.png", dpi=180)
plt.close()
print(summary.round(5).to_string(index=False))
summary.to_csv(out / "straddle_stress_grid.csv", index=False)
