"""Optional review of my original AAPL quote archive"""
import sys
from zipfile import ZipFile
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq

folder = Path(__file__).resolve().parent
if len(sys.argv) != 2:
    raise SystemExit("Pass the original snapshot ZIP as the only argument")

with ZipFile(sys.argv[1]) as archive:
    raw = pd.read_csv(archive.open("AAPL_RAW_UNFILTERED.csv"))
    history = pd.read_csv(archive.open("AAPL_stock_history.csv"))

spot, rate, q = raw.loc[0, ["stock_close", "r_irx_proxy", "q_ttm_proxy"]]
date = pd.Timestamp(raw.stock_close_date.iloc[0])
history = history.sort_values("price_date")
prices = history.loc[history.price_date.str[:10] <= str(date.date()), "Adj Close"]
rv = np.log(prices).diff().tail(63).std() * np.sqrt(252)
assert len(prices) >= 64

def implied_vol(mid, sign, strike, t):
    def gap(v):
        d1 = (np.log(spot/strike)+(rate-q+.5*v*v)*t)/(v*np.sqrt(t))
        d2 = d1 - v*np.sqrt(t)
        a = spot*np.exp(-q*t)*norm.cdf(sign*d1)
        b = strike*np.exp(-rate*t)*norm.cdf(sign*d2)
        return sign*(a-b) - mid
    try:
        return brentq(gap, .00001, 5)
    except ValueError:
        return np.nan

rows = []
for quote in raw.fillna({"volume":0, "openInterest":0}).itertuples():
    bid, ask, k = quote.bid, quote.ask, quote.strike
    days = (pd.Timestamp(quote.expiration) - date).days
    if not (0 < bid < ask and days > 0 and .85*spot <= k <= 1.15*spot):
        continue
    if quote.volume < 5 and quote.openInterest < 100:
        continue
    mid = (bid + ask)/2
    if ask-bid > min(1, .2*mid):
        continue
    # I excluded options too close to immediate exercise value for a stable inversion
    tick = .01 if mid < 3 else .05
    sign = 1 if quote.option_type == "call" else -1
    if mid <= max(sign*(spot-k), 0) + tick:
        continue
    low, iv, high = [implied_vol(p, sign, k, days/365) for p in (bid, mid, ask)]
    if np.isfinite(iv):
        rows.append([days, k, quote.option_type, mid, low, iv, high])
kept = pd.DataFrame(rows, columns="days strike side mid low iv high".split())
pairs = kept.query("side == 'call'").merge(kept.query("side == 'put'"),
            on=["days","strike"], suffixes=("_c","_p"), validate="one_to_one")
# I used the expiry with the most pairs, then the closest strike to spot
expiry = pairs.groupby("days").size().idxmax()
pairs = pairs.loc[pairs.days == expiry].copy()
pairs["overlap"] = (pairs.low_c <= pairs.high_p) & (pairs.low_p <= pairs.high_c)
pair = pairs.loc[(pairs.strike-spot).abs().idxmin()]
data = dict(spot=spot, strike=pair.strike, days=expiry, rate=rate, dividend=q,
            call=pair.mid_c, put=pair.mid_p, realized63=rv)
folder_out = folder / "results"
folder_out.mkdir(exist_ok=True)
pd.DataFrame([data]).to_csv(folder_out / "verified_option_pair.csv", index=False)
pairs.drop(columns=["mid_c","mid_p","side_c","side_p"]).sort_values("strike").to_csv(
    folder_out / "bid_ask_iv_ranges.csv", index=False)
print(len(raw), len(kept), len(pairs), pairs.overlap.sum(), data)
if (folder/"selected_call_and_put.csv").exists():
    assert np.allclose(pd.read_csv(folder/"selected_call_and_put.csv").iloc[0], list(data.values()))
