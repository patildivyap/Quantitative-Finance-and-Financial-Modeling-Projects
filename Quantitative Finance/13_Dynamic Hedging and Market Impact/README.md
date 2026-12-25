# Dynamic hedging and market impact

How much of the apparent benefit of a second option came from its assumed price? Changing its volatility from 30% to 40% reversed the sign of average profit.

[Word report](Trading%20Impact%20on%20Simulated%20GME%20Hedges.docx) · [Excel workbook](Delta%20and%20Gamma%20Hedge%20Scenarios.xlsx) · [Python analysis](simulate_dynamic_hedges.py) · [Sensitivity to the hedge option](results/hedge_volatility_sensitivity.csv)

I used Monte Carlo simulation with 10,000 paths based on geometric Brownian motion (GBM), adding a trade dependent price adjustment in the market impact cases. I used common random numbers to compare delta and delta gamma hedging using Black Scholes Merton Greeks, P&L, VaR and expected shortfall.

Illustrative GME assumptions. Prices, trading impact and positions are simulated.

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python simulate_dynamic_hedges.py
```
