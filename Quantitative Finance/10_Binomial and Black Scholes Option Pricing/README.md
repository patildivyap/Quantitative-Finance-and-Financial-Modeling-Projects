# Option pricing checks

A price difference can come from a coarse tree or from allowing early exercise. I tested these effects separately.

[Word report](Tree%20Convergence%20and%20Early%20Exercise.docx) · [Excel workbook](European%20and%20American%20Call%20Values.xlsx) · [Python analysis](compare_option_prices.py) · [Dividend sensitivity](results/dividend_yield_sensitivity.csv)

I compared Cox Ross Rubinstein (CRR) binomial call prices at six tree sizes against Black Scholes Merton (BSM) prices. I checked numerical convergence, put call parity and price bounds. Then I changed only the exercise rule. At an 8% dividend yield the $80 strike call gained $2.52 of early exercise value.

Three illustrative contracts with continuous yields. The [AAPL study](../12_AAPL%20Option%20Greeks%20and%20Stress%20Testing/) covers market prices.

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python compare_option_prices.py
```
