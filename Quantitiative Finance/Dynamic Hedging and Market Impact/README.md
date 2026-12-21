# GME Dynamic Hedging and Market Impact

This project evaluates the profitability and risk of dynamically hedging a short European call position on GameStop (GME) under liquidity constraints. A Monte Carlo framework compares delta-only and delta-gamma hedging with and without stock-price impact, examines hedge-driven price feedback, and tests the sensitivity of hedging outcomes to market liquidity and the characteristics of a second option.

## Notebook

[GME Dynamic Hedging and Market Impact.ipynb](GME%20Dynamic%20Hedging%20and%20Market%20Impact.ipynb) contains the complete Python implementation, model assumptions, commented code, simulation outputs, figures, and interpretation.

## Model assumptions

| Parameter | Value |
|---|---:|
| Initial GME stock price | $100 |
| Annualized risk-free rate | 5% |
| Annualized simulated volatility | 40% |
| Dividend yield | 0% |
| Short call (K1) strike | $110 |
| K1 maturity / implied volatility | 21 trading days / 35% |
| Short call position | 100 contracts (10,000 call units) |
| Gamma-hedge call (K2) strike | $130 |
| K2 maturity / implied volatility | 63 trading days / 30% |
| Rebalancing frequency | Daily |
| Monte Carlo paths | 10,000 |
| Trading days per year | 252 |
| Baseline market-impact coefficient | 2 × 10⁻⁹ per share |
| Aggregate order-flow multiplier | 1,000 |
| Random seed | 774 |

The inputs are stylized assumptions rather than observed market quotations.

## Methodology

1. **Black–Scholes valuation and Greeks:** Calculate price, delta, gamma, vega, initial hedge size and theoretical P&L from the volatility mismatch using both the vega approximation and exact option repricing.
2. **Monte Carlo simulation:** Generate risk-neutral geometric Brownian motion paths with 40% annualized simulated volatility. Reuse identical random shocks across strategies.
3. **Delta-only hedge without impact:** Rebalance daily using 35% implied volatility, account for financing, liquidate stock and settle the short call at maturity.
4. **Delta-only hedge with impact:** Adjust the stock execution price according to aggregate signed hedge demand. Carry the adjusted price forward into the next simulated day.
5. **Delta-gamma hedge:** Add a longer-dated call to offset gamma and use shares to offset delta. Compare outcomes with and without impact.
6. **Market-impact sensitivity:** Test five impact coefficients between zero and 4 × 10⁻⁹, isolating the effect of liquidity on P&L and risk.
7. **Hedge-option sensitivity:** Vary the K2 strike from $115 to $140 and implied volatility from 25% to 45%, one factor at a time.
8. **Risk diagnostics and validation:** Compare downside loss frequency, empirical 95% VaR and expected shortfall; estimate paired P&L differences and verify baseline reproducibility.

The market-impact rule uses the provisional stock price multiplied by (1 + λQ), where Q represents aggregate signed hedge demand. A short-call dealer buys shares as the stock rises and sells shares as it falls. Under this model, synchronized hedge trades can reinforce stock-price movements.

## Key results

All P&L figures represent present-value USD across 10,000 paths. The hedge-risk ratio is P&L standard deviation divided by the initial gross premium received from K1.

| Hedging strategy | Mean P&L | Standard error | P&L standard deviation | Hedge-risk ratio |
|---|---:|---:|---:|---:|
| Delta — no impact | -$4,263.85 | $79.72 | $7,971.68 | 0.7541 |
| Delta — with impact | -$7,260.05 | $101.02 | $10,101.86 | 0.9556 |
| Delta-gamma — no impact | $3,660.97 | $32.56 | $3,256.11 | 0.3080 |
| Delta-gamma — with impact | $3,713.80 | $38.88 | $3,887.95 | 0.3678 |

- The initial delta hedge requires **1,972.27 shares**. The vega approximation predicts a $4,007.01 loss, compared with $4,216.85 from exact repricing. The no-impact simulation is within 0.59 standard errors of the exact benchmark.
- Baseline market impact increases average delta-hedging loss by **$2,996.20**. Average direct execution costs are $3,024.85, with a net residual of approximately -$28.66.
- Delta-gamma hedging lowers P&L standard deviation by approximately **61.5%** relative to delta-only hedging under the baseline impact assumption. Its positive mean P&L partly reflects the favorable implied-versus-simulated volatility of K2, rather than gamma hedging alone.
- The initial delta-gamma hedge requires 36,613.52 K2 call units (approximately 366 contracts) and a short position of 71.92 shares.
- At the highest tested impact coefficient, delta-only mean P&L falls to -$10,270.31 and P&L standard deviation rises to $12,720.77.
- The $120 K2 strike and 35% K2 implied volatility produce the lowest P&L standard deviations in their respective one-factor sensitivity tests.

## Tools and techniques

- Python
- NumPy — vectorized numerical simulation
- SciPy — normal distribution functions and Black–Scholes calculations
- pandas — scenario and sensitivity tables
- Matplotlib — P&L distributions and sensitivity charts
- Jupyter Notebook / Google Colab — interactive execution and reproducibility

## How to run

**Google Colab:** Open [Google Colab](https://colab.research.google.com/), choose **File → Upload notebook**, select the .ipynb file and run all cells from top to bottom. No external datasets, credentials, or Google Drive mounts are needed. The notebook includes saved outputs for convenient review on GitHub.

**Local Jupyter:** Install the required packages:

    pip install numpy scipy pandas matplotlib jupyter

Start Jupyter, open the notebook and run all cells in sequence. The fixed random seed makes the simulation reproducible, subject to minor numerical differences between software versions.

## Model limitations

This is a controlled simulation, not a historical-data backtest or a live trading strategy. The model assumes European exercise, constant rates and volatilities, fractional hedge positions, linear stock-price impact and theoretical option execution prices. Actual listed GME equity options generally permit American exercise. Option bid–ask spreads, separate option impact, stock-borrow costs, intraday market dynamics and transaction fees are not modeled.

Directional conclusions are conditional on the selected inputs. Delta-gamma hedging reduces simulated P&L dispersion but does not eliminate liquidity exposure, vega risk, discrete hedging risk or uncertainty over the cost of establishing the hedge.
