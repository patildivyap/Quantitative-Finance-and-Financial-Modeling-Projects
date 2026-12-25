# Portfolio risk attribution

Where did the volatility come from? The bond proxy represented half the allocation but only 36.8% of total volatility.

[Word report](Sources%20of%20Portfolio%20and%20Benchmark%20Risk.docx) · [Excel workbook](Risk%20Contributions%20and%20Active%20Weights.xlsx) · [Python analysis](attribute_portfolio_risk.py) · [Tracking error contributions](results/tracking_error_decomposition.csv)

I used the [VaR study](../02_Market%20VaR%20and%20Expected%20Shortfall/) holdings to calculate covariance based risk contributions, annualized volatility, maximum drawdown, tracking error and information ratio. Moving five percentage points from euros to the bond proxy lowered historical tracking error from 1.47% to 1.10%.

FRED rates and currencies from 2022 to 2025. Returns exclude interest and carry. [DEXUSEU](https://fred.stlouisfed.org/series/DEXUSEU) [DEXUSUK](https://fred.stlouisfed.org/series/DEXUSUK) [DEXJPUS](https://fred.stlouisfed.org/series/DEXJPUS) [DGS5](https://fred.stlouisfed.org/series/DGS5)

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python attribute_portfolio_risk.py
```
