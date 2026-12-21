# AAPL Computational Option Pricing and Market Risk

## Project Overview

An integrated derivatives-pricing and market-risk modeling project using analytical, lattice and Monte Carlo methods, applied to a historical AAPL option chain to evaluate pricing, implied volatility and nonlinear risk exposure.

The project combines model implementation and numerical validation with market-data calibration, historical volatility benchmarking and scenario-based full revaluation.

## Files

| File | Description |
|---|---|
| [AAPL Computational Option Pricing and Market Risk - Complete.ipynb](AAPL%20Computational%20Option%20Pricing%20and%20Market%20Risk%20-%20Complete.ipynb) | Executed notebook containing the complete methodology, Python functions, charts, validation tests and scenario-based risk analysis. |
| `FI774_Compare_20261114_111237_ET.zip` | Historical option-chain and underlying market-data archive used for reproducibility. |

## Methodology

- Brownian motion, exact geometric Brownian motion, and two correlated GBM stock simulations, including distribution and correlation tests.
- Black–Scholes–Merton European option valuation, implied-volatility inversion and analytical Greeks.
- Numerical validation using put–call parity, IV recovery and finite-difference sensitivities; strike and volatility pricing curves.
- Cox–Ross–Rubinstein binomial pricing for European and American options, lattice convergence and a control-variate correction.
- Early exercise premium analysis across spot, interest rate, dividend yield, volatility and maturity.
- Risk-neutral GBM Monte Carlo valuation, antithetic variates, standard errors and convergence diagnostics.
- Bid–ask midpoint filtering, AAPL volatility skew, near-ATM term structure and matched call–put IV comparisons.
- Historical volatility benchmarking and joint spot/volatility stress testing, comparing nonlinear repricing with a delta–gamma–vega approximation.

## Selected Results

Historical snapshot: November 13, 2026 stock close; option chain retrieved November 14, 2026.

| Metric | Result |
|---|---:|
| Raw AAPL option quotes | 771 |
| Retained quotes | 102 |
| Expirations analyzed | 5 |
| Matched call–put IV ranges overlapping | 6 of 6 |
| Near-ATM IV across shortest and longest expiration | 21.65%–26.22% |
| 63-trading-day annualized historical volatility | 22.32% |
| Selected matched strike | $355 |
| Selected expiration | December 18, 2026 |
| Observed call midpoint | $11.10 |
| Observed put midpoint | $8.35 |
| Illustrative call-plus-put base value (per share) | $19.45 |

The scenario-risk analysis evaluates 35 combinations of stock-price shocks from −10% to +10% and volatility shocks from −5 to +5 percentage points. It compares full repricing with a local Greek approximation, illustrating the importance of nonlinearity under larger shocks.

Midpoint-calibrated BSM prices reproduce market mids by construction. They are not evidence of a predictive pricing edge.

## Reproduce the Analysis

1. Keep the notebook and original data ZIP in the same directory.
2. Open the notebook in Jupyter or Google Colab.
3. Install NumPy, Pandas, SciPy, Matplotlib, IPython and Jinja2 if required.
4. Run all cells in sequence. In Colab, upload the ZIP when prompted.

The notebook contains 31 executed code cells, 15 rendered charts, test outputs and model findings and limitations. The notebook uses the historical ZIP without downloading current option quotes.

## Limitations

The analysis uses a single historical snapshot. AAPL options are American-style; European BSM-equivalent implied volatilities and continuous dividend yield are approximations. The volatility shocks assume parallel changes in leg-level IVs, with time and rates held constant. Transaction costs, time decay and higher-order Greeks are excluded from the instantaneous risk scenarios. This is a modeling and risk-analysis illustration, not a trading recommendation or backtest.

## Tools

Python · NumPy · SciPy · Pandas · Matplotlib · Jupyter/Google Colab

**Divya Patil**
