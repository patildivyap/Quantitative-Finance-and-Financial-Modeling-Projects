# Airline Fuel Risk and Cross-Hedging Analysis

An Excel-based derivatives and risk management analysis of jet fuel price exposure using heating oil and WTI crude oil futures. The project combines a Southwest Airlines (NYSE: LUV) case study with minimum-variance hedge optimization, regression analysis, and futures contract sizing.

## Objective

Jet fuel is a major operating expense for airlines. When a direct hedge is unavailable or impractical, related energy futures can be used to manage exposure through cross-hedging. This analysis compares the effectiveness of heating oil and crude oil futures in reducing jet fuel price risk and estimates the number of futures contracts required under a hypothetical fuel-hedging scenario.

## Data and Tools

| Item | Description |
|---|---|
| Company | Southwest Airlines Co. (LUV) |
| Jet fuel spot price | Bloomberg JETINYPR Index |
| Heating oil futures | Bloomberg H01 COMB Comdty |
| WTI crude oil futures | Bloomberg CL1 |
| Estimation period | October 2015–December 2019 |
| Observations | 51 month-end prices; 50 monthly price changes |
| Price units | USD per gallon |
| Tools | Microsoft Excel, regression analysis, statistical formulas, and charts |

The last trading day of each month is used to construct the monthly price series. Jet fuel and heating oil prices quoted in cents per gallon are converted to dollars per gallon. Crude oil prices quoted in dollars per barrel are divided by 42 to obtain comparable per-gallon prices. The estimation sample ends before the COVID-19 period.

## Methodology

### 1. Southwest Airlines Case Study

The analysis reviews the evolution of Southwest's fuel hedging strategy, including its historical use of energy derivatives, cross-hedging through related fuel benchmarks, changing hedge coverage, and its decision to discontinue its fuel hedging program in 2025. The quantitative model considers a hypothetical situation in which fuel exposure is hedged again.

### 2. Minimum-Variance Hedge Ratio

The optimal hedge ratio minimizes the variance of the hedged price change. It is calculated using the correlation and standard deviations of monthly changes in jet fuel spot prices and futures prices.

$$
h^* = \rho_{SF}\frac{\sigma_S}{\sigma_F}
$$

The equivalent regression-based approach estimates the slope in:

$$
\Delta S = \alpha + h^*\Delta F + \epsilon
$$

where $\Delta S$ is the monthly change in the jet fuel spot price and $\Delta F$ is the monthly change in the futures price, expressed in USD per gallon.

### 3. Variance Minimization and Hedge Effectiveness

The variance of the hedged position is:

$$
\operatorname{Var}(\Delta S-h\Delta F)
= \sigma_S^2+h^2\sigma_F^2-2h\operatorname{Cov}(\Delta S,\Delta F)
$$

A sensitivity grid evaluates 30,001 hedge ratios from 0 to 1.5, using an increment of 0.00005. The minimum on each variance curve is compared with the estimates obtained from the analytical formula and regression slope.

Hedge effectiveness is measured by:

$$
HE=1-\frac{\operatorname{Var}(\Delta S-h^*\Delta F)}{\operatorname{Var}(\Delta S)}
$$

For the in-sample minimum-variance hedge, this measure equals the coefficient of determination ($R^2$) from the corresponding simple regression with an intercept.

## Key Results

| Metric | Heating oil futures | WTI crude oil futures |
|---|---:|---:|
| Correlation with jet fuel price changes | 0.8309 | 0.6051 |
| Optimal hedge ratio (analytical) | 0.9798 | 0.8360 |
| Optimal hedge ratio (regression) | 0.9798 | 0.8360 |
| Optimal hedge ratio (variance grid) | 0.97975 | 0.83600 |
| Unhedged variance (USD/gal)² | 0.023490 | 0.023490 |
| Minimum hedged variance (USD/gal)² | 0.007272 | 0.014891 |
| **Variance reduction / hedge effectiveness** | **69.04%** | **36.61%** |

Heating oil futures produced a stronger historical cross-hedge, with higher correlation and lower residual variance. The hedge effectiveness exceeds that of crude oil by approximately **32.43 percentage points**. The analytical, regression, and numerical variance-minimization methods yield consistent hedge ratios, with minor rounding differences due to the grid resolution.

## Hypothetical Futures Contract Sizing

A 2026 fuel consumption assumption of 2.2 billion gallons is used, with 50% of expected consumption assumed to be hedged.

| Input | Value |
|---|---:|
| Annual projected fuel consumption | 2.2 billion gallons |
| Assumed hedge coverage | 50% |
| Annual hedged exposure | 1.1 billion gallons |
| Average monthly hedged exposure | 91.67 million gallons |

The number of contracts is calculated as:

$$
N^*=h^*\frac{Q_A}{Q_F}
$$

where $Q_A$ is the monthly fuel exposure to be hedged and $Q_F$ is the size of one futures contract.

| Instrument | Contract size | Optimal monthly position |
|---|---|---:|
| Heating oil futures | 42,000 gallons | 2,138 long contracts |
| WTI crude oil futures | 1,000 barrels (42,000 gallons) | 1,825 long contracts |

A long futures position offsets the risk of rising expected fuel purchase costs. Under the historical estimation assumptions, the heating oil cross-hedge reduces variance more effectively than the crude oil alternative.

## Workbook Guide

[Airline Fuel Risk and Cross-Hedging Analysis.xlsx](Airline%20Fuel%20Risk%20and%20Cross-Hedging%20Analysis.xlsx)

| Worksheet | Purpose |
|---|---|
| JETINYPR Index | Historical jet fuel spot prices |
| CL1 | Historical WTI crude oil futures prices |
| H01 COMB Comdty | Historical heating oil futures prices |
| Part 1 | Southwest Airlines fuel hedging case study |
| Part 2-> Monthly prices | Month-end prices, unit conversions and monthly changes |
| Regressions | Regression estimates and statistical outputs |
| Regression Charts | Visual comparison of jet fuel and futures price changes |
| Variance Analysis | Hedge ratio sensitivity grid and variance curves |
| Calculations | Optimal hedge ratios, variance reduction and futures contract sizing |

## How to Use

1. Download the Excel workbook and open it in Microsoft Excel.
2. Review the source data and unit conversions in the monthly prices worksheet.
3. Examine the regression outputs and variance curves to compare hedge effectiveness.
4. Visit **Calculations** to inspect the optimal hedge ratios and contract sizing assumptions. The annual fuel consumption and hedge coverage inputs can be adjusted to explore alternative scenarios.

## Limitations

- The results are based on an in-sample historical period ending in December 2019. No out-of-sample validation is presented.
- Correlation, volatility and cross-hedge basis risk may change over time.
- The contract sizing assumes an average monthly exposure and does not explicitly model seasonal fuel demand, futures rolls, transaction costs, margin requirements or liquidity constraints.
- The 2026 contract positions are hypothetical model outputs, not actual Southwest Airlines positions.
- Source data are historical Bloomberg observations; the company background and consumption assumptions are documented in the workbook.

