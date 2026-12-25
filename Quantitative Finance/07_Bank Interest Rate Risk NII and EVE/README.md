# Bank income and rate sensitivity

A one percentage point rate rise added $13,500 to first year income and reduced economic value by $145,752. The two measures use different time horizons.

[Word report](How%20Rate%20Changes%20Affect%20Bank%20Income%20and%20Value.docx) · [Excel workbook](Repricing%20Schedule%20and%20Deposit%20Sensitivity.xlsx) · [Python analysis](stress_bank_rates.py) · [Deposit rate sensitivity](results/deposit_pass_through.csv)

I modeled interest rate risk in the banking book (IRRBB) as a simple asset liability management (ALM) exercise using parallel rate shocks to net interest income (NII) and economic value of equity (EVE). I followed loan and deposit repricing month by month and varied the deposit beta. The income benefit disappears when the bank passes about 54.55% of the rate rise to depositors.

Four hypothetical positions in [bank_positions.csv](bank_positions.csv). Balances run off at maturity.

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python stress_bank_rates.py
```
