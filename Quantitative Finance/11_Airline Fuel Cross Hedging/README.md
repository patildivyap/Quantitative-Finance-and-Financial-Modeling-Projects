# Airline fuel cross hedging

Heating oil reduced cost variance by 91.86% in 2019. A simple one to one hedge achieved 92.08% on the same twelve observations.

[Word report](Choosing%20a%20Jet%20Fuel%20Hedge.docx) · [Excel workbook](Hedge%20Ratios%20and%20Futures%20Contract%20Counts.xlsx) · [Python analysis](compare_fuel_hedges.py) · [Monthly hedged costs](results/hedged_cost_changes.csv)

I estimated minimum variance hedge ratios using covariance and linear regression on 38 monthly price changes. I rounded the futures contract counts and evaluated basis risk and variance reduction out of sample in 2019.

USD per gallon changes derived from the earlier Bloomberg study of jet fuel, heating oil and crude. No allowance for rolls or execution costs.

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python compare_fuel_hedges.py
```
