# Quantitative finance and risk analysis

Divya Pradip Patil

I use these studies to check how financial decisions change when prices, model assumptions or the data window change. Each folder contains a short Word report, an Excel workbook and Python scripts.

The studies cover yield curve bootstrapping, derivative pricing, credit and market risk, Monte Carlo simulation, portfolio analysis and basic statistical and machine learning models.

## Pricing and credit

- [Independent price verification](04_Independent%20Price%20Verification/) · [Report](04_Independent%20Price%20Verification/ABS%20Pricing%20Exceptions%20and%20Review%20Priorities.docx)
- [Auto loan ABS cash flows](03_Auto%20ABS%20Cash%20Flows%20and%20Credit%20Losses/) · [Report](03_Auto%20ABS%20Cash%20Flows%20and%20Credit%20Losses/When%20Senior%20Auto%20ABS%20Notes%20Take%20Losses.docx)
- [Treasury curve and bond risk](01_Bond%20Pricing%20and%20Interest%20Rate%20Risk/) · [Report](01_Bond%20Pricing%20and%20Interest%20Rate%20Risk/Bond%20Sensitivity%20to%20Yield%20Curve%20Shifts.docx)
- [AAPL option stress test](12_AAPL%20Option%20Greeks%20and%20Stress%20Testing/) · [Report](12_AAPL%20Option%20Greeks%20and%20Stress%20Testing/When%20Option%20Sensitivities%20Miss%20Large%20Moves.docx)
- [Option pricing checks](10_Binomial%20and%20Black%20Scholes%20Option%20Pricing/) · [Report](10_Binomial%20and%20Black%20Scholes%20Option%20Pricing/Tree%20Convergence%20and%20Early%20Exercise.docx)

## Market risk and hedging

- [Market risk and VaR backtesting](02_Market%20VaR%20and%20Expected%20Shortfall/) · [Report](02_Market%20VaR%20and%20Expected%20Shortfall/Daily%20VaR%20Backtest%20Findings.docx)
- [Dynamic hedging and market impact](13_Dynamic%20Hedging%20and%20Market%20Impact/) · [Report](13_Dynamic%20Hedging%20and%20Market%20Impact/Trading%20Impact%20on%20Simulated%20GME%20Hedges.docx)
- [FX counterparty exposure](05_FX%20Counterparty%20Exposure/) · [Report](05_FX%20Counterparty%20Exposure/How%20Netting%20and%20Collateral%20Affect%20Exposure.docx)
- [Airline fuel cross hedging](11_Airline%20Fuel%20Cross%20Hedging/) · [Report](11_Airline%20Fuel%20Cross%20Hedging/Choosing%20a%20Jet%20Fuel%20Hedge.docx)
- [Bank income and rate sensitivity](07_Bank%20Interest%20Rate%20Risk%20NII%20and%20EVE/) · [Report](07_Bank%20Interest%20Rate%20Risk%20NII%20and%20EVE/How%20Rate%20Changes%20Affect%20Bank%20Income%20and%20Value.docx)

## Portfolio analysis

- [Portfolio risk attribution](09_Portfolio%20Risk%20and%20Tracking%20Error/) · [Report](09_Portfolio%20Risk%20and%20Tracking%20Error/Sources%20of%20Portfolio%20and%20Benchmark%20Risk.docx)
- [Equity allocation and benchmark performance](14_Equity%20Portfolio%20Optimization%20and%20Valuation/) · [Report](14_Equity%20Portfolio%20Optimization%20and%20Valuation/How%20the%20Sample%20Period%20Changes%20Equity%20Weights.docx)

## Model testing and forecasting

- [Loan default model review](06_Loan%20Default%20Probability%20Model/) · [Report](06_Loan%20Default%20Probability%20Model/Default%20Risk%20Ranking%20and%20Calibration.docx)
- [SPX implied volatility changes](08_SPX%20Implied%20Volatility%20Model%20Comparison/) · [Report](08_SPX%20Implied%20Volatility%20Model%20Comparison/Explaining%20Changes%20in%20SPX%20Implied%20Volatility.docx)
- [SPY trading volume forecasts](15_SPY%20Trading%20Volume%20Forecasting/) · [Report](15_SPY%20Trading%20Volume%20Forecasting/Can%20a%20Neural%20Network%20Improve%20Volume%20Forecasts.docx)

## Working with the files

Open a project folder in PyCharm with Python 3.12. Install its requirements and run the Python script linked under “Python analysis” in the project README. Each script reads files relative to its own folder and refreshes the CSV results and chart. Reports and workbooks record the original runs. All default analyses run offline after installation.

For the full collection, install the requirements in this directory once. Only the SPY volume study needs PyTorch. I used NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, Matplotlib 3.10.8, scikit-learn 1.8.0 and PyTorch 2.8.0 on CPU.

## Reading the workbooks

Pale yellow marks inputs to try. Blue numbers are stored values. Black formulas calculate results and green formulas reference another sheet. The note above each table explains which figures come from Python. Changing an Excel input does not update a Python simulation.

## Data

The individual project notes identify the sources and simulated records. The SPX example runs on synthetic data, with historical results shown separately. The AAPL stress test runs on a selected pair. The full quote audit needs the original private archive.
