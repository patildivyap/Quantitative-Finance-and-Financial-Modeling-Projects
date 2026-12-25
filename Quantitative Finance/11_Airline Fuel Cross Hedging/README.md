# Airline fuel cross hedging

Heating oil reduced cost variance by 91.86% in 2019. A simple one to one hedge achieved 92.08% on the same twelve observations.

[Word report](Choosing%20a%20Jet%20Fuel%20Hedge.docx) · [Excel workbook](Hedge%20Ratios%20and%20Futures%20Contract%20Counts.xlsx) · [Python analysis](compare_fuel_hedges.py) · [Monthly hedged costs](results/hedged_cost_changes.csv)

I fitted heating oil and crude hedge ratios using 38 monthly changes, rounded the contract counts and applied them to the following year.

USD per gallon changes derived from the earlier Bloomberg study of jet fuel, heating oil and crude. No allowance for rolls or execution costs.

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python compare_fuel_hedges.py
```
