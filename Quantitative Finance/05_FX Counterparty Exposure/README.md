# FX counterparty exposure

Two opposite EUR/USD positions leave a net purchase of €500,000. How much does that reduce exposure?

[Word report](How%20Netting%20and%20Collateral%20Affect%20Exposure.docx) · [Excel workbook](Forward%20Values%20and%20Collateral%20Timing.xlsx) · [Python analysis](simulate_fx_exposure.py) · [Immediate and delayed collateral](results/collateral_delay_effect.csv)

I used Monte Carlo simulation with geometric Brownian motion (GBM) to reprice both forwards on the same 20,000 exchange rate paths. I compared expected exposure (EE) and potential future exposure (PFE) before and after netting and collateral. At month six the 95th percentile fell from $343,351 to $98,549 with netting. The Spot tab shows the calculation for individual exchange rates.

Hypothetical one year contracts, constant rates and 12% annual volatility.

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python simulate_fx_exposure.py
```
