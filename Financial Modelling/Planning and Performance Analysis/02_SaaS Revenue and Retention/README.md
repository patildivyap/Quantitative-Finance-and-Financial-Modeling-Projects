# SaaS Revenue Forecasting and Customer Retention Analysis

Divya Pradip Patil | SQL and Python | Simulated case

## Objective

I used subscription records for a simulated software company to explain the difference between actual and budgeted recurring revenue, measure customer retention, forecast year-end ARR and identify renewal accounts that need attention.

## Findings

- 28,558 customer-month observations across 1,189 simulated customers. All 99 segment-month general ledger (GL) reconciliations had zero difference.
- September ARR was $19,051,236 vs a budget of $20,425,272. Excess churn of $997,092 accounted for 72.6% of the $1,374,036 shortfall.
- Net revenue retention (NRR) was 94.49% and gross revenue retention (GRR) was 84.61% for the September 2025 customer cohort.
- The quarterly trend forecast had lower backtest WAPE (2.08%) than the renewal-based method (2.42%). I selected the $19,700,856 year-end ARR forecast.
- The top 15 accounts due to renew in Q4 represent $148,512 of estimated churn exposure.

![ARR variance](ARR%20Variance.png)

## How to run

Use Python 3.11 or later with SQLite 3.37 or later. No additional packages are needed.

Open the downloaded folder in PyCharm and run revenue_analysis.py, or run:

```bash
python revenue_analysis.py
```

Open [Revenue_Review.html](reports/Revenue_Review.html) from your downloaded folder in a browser. Select Portfolio or one of the three segments to see results and renewal priorities.

## Main files

| File | Purpose |
|---|---|
| [Revenue Forecast and Retention Analysis.docx](Revenue%20Forecast%20and%20Retention%20Analysis.docx) | Explanation of the calculations and conclusions |
| revenue_analysis.py | Loads the CSVs, runs SQL, checks the data and saves reports |
| revenue_dashboard.py, style.css | Builds and formats the offline dashboard |
| data/ | Customer, contract, ledger and budget CSVs |
| sql/01_schema.sql | Creates the tables and checks the inputs |
| sql/02_close.sql | MRR movements, GL reconciliation, retention and ARR bridge |
| sql/03_outlook.sql | Forecasts, backtesting, renewal rates and account ranking |
| [Forecast Backtest.png](Forecast%20Backtest.png) | Comparison of forecast errors |

## Main calculations

- Monthly recurring revenue (MRR) is the monthly subscription value. Annual recurring revenue (ARR) = closing MRR × 12. Excludes one-time fees and credits that do not change ongoing MRR.
- SQL JOIN matches records across tables. A common table expression (CTE) gives an intermediate result a name. LAG is a window function that retrieves a customer's previous month MRR.
- New, expansion (increase), contraction (decrease) and churn (cancellation) movements explain the change in MRR. The ARR bridge compares these changes against budget by segment.
- A cohort is a fixed group of customers. NRR = closing MRR of that group / opening MRR. GRR uses the lower of each customer's opening and closing MRR, so expansion does not offset losses.
- Weighted absolute percentage error (WAPE) = total absolute forecast error / total actual ARR. The backtest uses only information available at the forecast date.
- Estimated churn exposure = ARR due × historical loss rate by segment and usage. The rate includes $25,000 of MRR at the overall rate for the same usage group to reduce the effect of small samples.

## Reports

| CSV | Purpose |
|---|---|
| plan_mrr.csv, monthly_mrr.csv | Monthly budget and actual MRR movement |
| ledger_reconciliation.csv | Compare contract MRR with recurring GL revenue |
| retention.csv | Cohort retention by segment |
| arr_bridge.csv | ARR variance against budget |
| model_rates.csv | Historical renewal rates |
| quarterly_outlook.csv, backtest.csv | Forecast and actual ARR, forecast errors |
| renewal_queue.csv | Q4 renewal accounts ranked by estimated exposure |

## Supporting files

The supplied data is ready to use. You do not need to run generate_sample_data.py, which recreates the simulated CSV files. The original secondary ranking comparison is retained in reports/screening_test.csv as supporting analysis, not a dashboard measure.

Optional validation:

```bash
python -m unittest discover -s tests -v
```

All records are simulated. The estimated exposure is a group-based estimate of recurring revenue at risk, not a customer-specific probability of cancellation or actual revenue savings. The backtest is based on three quarters.
