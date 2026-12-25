# Market risk and VaR backtesting

All three methods missed ten losses at 99% confidence. They missed on twelve distinct dates.

[Word report](Daily%20VaR%20Backtest%20Findings.docx) · [Excel workbook](Loss%20Thresholds%20and%20Breach%20Analysis.xlsx) · [Python analysis](backtest_var_and_es.py) · [Dates with at least one breach](results/var_breach_dates.csv)

I compared historical, normal and simulated estimates using only returns available before each forecast. The normal formula and simulation use the same distribution. See [portfolio attribution](../09_Portfolio%20Risk%20and%20Tracking%20Error/) for the risk by holding.

FRED exchange rates and the five year Treasury yield, 2022 to 2025. The bond return is a duration estimate. [DEXUSEU](https://fred.stlouisfed.org/series/DEXUSEU) [DEXUSUK](https://fred.stlouisfed.org/series/DEXUSUK) [DEXJPUS](https://fred.stlouisfed.org/series/DEXJPUS) [DGS5](https://fred.stlouisfed.org/series/DGS5)

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python backtest_var_and_es.py
```
