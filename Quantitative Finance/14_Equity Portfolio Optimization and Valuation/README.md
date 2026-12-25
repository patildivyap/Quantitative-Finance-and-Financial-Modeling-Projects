# Equity allocation and benchmark performance

Changing the historical window from 36 to 60 months moved the Exxon weight from 42.47% to 80.80%.

[Word report](How%20the%20Sample%20Period%20Changes%20Equity%20Weights.docx) · [Excel workbook](Stock%20Allocation%20and%20Valuation%20Scenarios.xlsx) · [Python analysis](optimize_equity_weights.py) · [Results by estimation window](results/optimal_weights_by_window.csv)

I used mean variance optimization to maximize the monthly Sharpe ratio for a long only mix of Exxon and Amazon. I compared the next three intervals with equal weights and the S&P 500. The short evaluation period ends on November 18, 2025.

Monthly returns derived from my earlier Bloomberg workbook. The separate valuation tab uses P/E multiple sensitivity and a CAPM based cost of equity with illustrative earnings assumptions.

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python optimize_equity_weights.py
```
