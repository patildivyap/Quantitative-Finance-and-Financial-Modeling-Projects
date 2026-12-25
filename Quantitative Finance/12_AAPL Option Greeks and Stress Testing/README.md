# AAPL option stress test

A $355 call and put cost $19.45 together at their quoted midpoints. I tested how much a local estimate could differ from repricing both legs.

[Word report](When%20Option%20Sensitivities%20Miss%20Large%20Moves.docx) · [Excel workbook](Straddle%20Repricing%20and%20Joint%20Shocks.xlsx) · [Python analysis](stress_aapl_straddle.py) · [Full and approximate price changes](results/straddle_stress_grid.csv)

I calibrated implied volatility using Black Scholes Merton and estimated delta, gamma and vega by finite differences. I compared the Greeks based approximation against full repricing of the long straddle across 35 joint shocks. The largest absolute error was $6.85 per share. See [option checks](../10_Binomial%20and%20Black%20Scholes%20Option%20Pricing/) for exercise and convergence tests.

[Selected pair](selected_call_and_put.csv) from an archived Yahoo Finance snapshot, November 13, 2026 close. Volatilities use a European approximation.

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python stress_aapl_straddle.py
```

Optional quote audit with a permitted copy of the original archive

`python audit_option_quotes.py "path/to/FI774_Compare_20261114_111237_ET.zip"`

This checks the pair and updates the IV ranges. The archive is excluded.
