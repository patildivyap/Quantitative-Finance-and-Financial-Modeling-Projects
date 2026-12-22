# Can a distributor fund four new sales hires?

**Divya Pradip Patil** | FP&A portfolio | Excel | June 2026 close | Simulated U.S. distributor

[Full Word report](docs/Operating_Plan_and_Cash_Flow_Forecast.docx) | [Project files](PROJECT_FILES.md)

Alder Industrial Supply sells standard and specialty maintenance kits. Its annual operating plan includes four sales hires in October. Supplier costs rose and demand shifted toward lower-margin products. The CFO needs to know how many positions to release while keeping at least **$850,000** in cash at every month-end.

**Recommendation - reserve two positions and make the offers conditional.** Two hires raise next-12-month EBITDA by about $67,000 over a hiring freeze. A third puts cash $14,873 below policy. Four hires breach the minimum in both March and June 2027. Before committing, confirm collection performance and a contingency funding plan. Even without hiring, the downside case runs out of cash.

[Read the one-page decision memo](docs/Hiring_Decision.pdf) | [Download the Excel model](model/Operating_Plan.xlsx) | [Model logic and close instructions](docs/model-guide.md)

![June management review with budget, forecast, EBITDA drivers and cash](docs/operating-review.png)

## What changed after the budget was approved?

The June reforecast puts 2026 EBITDA at **$50,292**, down **$386,858** from budget. Higher landed costs and lower unit volume explain most of the decline. Pricing offsets only part of the pressure. The operating plan and the rolling forecast cover different periods. Hiring costs appear immediately, while the new salespeople need five months to reach full productivity.

### October starts in the base case

| New hires | 2026 EBITDA | Jul 2026-Jun 2027 EBITDA | Lowest cash | Headroom vs. policy |
|---:|---:|---:|---:|---:|
| 0 | $72,327 | $264,758 | $989,010 | $139,010 |
| 1 | $61,309 | $298,202 | $937,732 | $87,732 |
| **2** | **$50,292** | **$331,721** | **$886,530** | **$36,530** |
| 3 | $39,238 | $365,167 | $835,127 | ($14,873) |
| 4 | $28,220 | $398,611 | $783,849 | ($66,151) |

Figures are rounded snapshots of the June close. The low point for each base case is June 2027. Change the inputs to recalculate the workbook.

## Reproduce the decision in Excel

1. Open `model/Operating_Plan.xlsx` and start with **Review**. Read the 2026 outlook, then the rolling 12-month liquidity measure in row 18.
2. On **Drivers**, keep `D4` at 1 for Base and set `D5` to 4. The cash shortfall appears in `Review!J18`. Return `D5` to 2.
3. Raise June 2027 collection days in `Drivers!U38` from 39 to 40. The $36,530 cushion becomes a $15,200 shortfall. Restore 39 and select 2 in `D4` to test the broader downside.
4. Reset `D4` to 1. Follow the [July close exercise](docs/model-guide.md#roll-the-close-forward) to advance a month without changing the approved budget.

The eight sheets link unit demand, pricing, product mix, staffing, operating expenses and working capital. The variance bridge separates operating drivers and the Audit sheet checks the ledger, bank balance, plan and cash-flow identities. The workbook contains no macros, external connections or add-ins.

## Data and scope

All case records and forecasts are synthetic. The original plan, six months of close data and a July refresh are included under [data](data/). Pricing and cost assumptions are on Drivers. No employer or customer records are used.

As a scale check on gross margin, [W.W. Grainger's 2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/277135/000027713526000011/gww-20251231.htm) reported 39.1% in its results of operations. Alder's simulated first-half margin is 38.3%. The companies differ in scale and product mix. The filing provides context only. All assumptions for Alder are independent.
