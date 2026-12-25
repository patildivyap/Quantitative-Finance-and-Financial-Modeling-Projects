"""Divya Pradip Patil | Preparing the SPY inputs from a local daily price file"""
from pathlib import Path
import sys
import pandas as pd

if len(sys.argv) != 2:
    raise SystemExit('Optional step. Run build_volume_features.py with a local daily SPY CSV')

prices = pd.read_csv(sys.argv[1], parse_dates=["Date"]).sort_values("Date")
prices = prices.set_index("Date").loc["2016":"2025"]
assert prices.index.is_unique and len(prices) == 2514
assert prices[["High", "Low", "Close", "Volume"]].notna().all().all()
assert (prices.Volume > 0).all() and (prices.High >= prices.Low).all()

# I expressed volume in millions of shares and kept the daily price moves in percent
v = prices.Volume / 1_000_000
inputs = pd.DataFrame(index=prices.index)
inputs["volume"] = v
inputs["avg5"] = v.rolling(5).mean()
inputs["avg20"] = v.rolling(20).mean()
inputs["abs_return"] = 100 * prices.Close.pct_change().abs()
inputs["range_pct"] = 100 * (prices.High - prices.Low) / prices.Close

# The date on each row is the session I am forecasting
# Shifting every input one row keeps that session out of my calculations
panel = inputs.shift(1)
panel["actual"] = v
panel = panel.iloc[20:].round(4)
assert panel.notna().all().all()
panel.to_csv(Path(__file__).with_name("lagged_volume_features.csv"), index_label="date")
