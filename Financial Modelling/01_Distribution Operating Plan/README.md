# Distribution Operating Plan and Cash Flow Forecasting

Divya Pradip Patil | Excel | Simulated case

## Objective

I prepared a driver-based annual operating plan (AOP) and rolling 12-month forecast for a distributor of maintenance kits. I wanted to explain the EBITDA variance and understand how many sales representatives the company could hire while keeping a minimum month-end cash balance of $850,000.

## Findings

- The latest 2026 EBITDA estimate is $50,292 vs a budget of $437,150, a shortfall of $386,858.
- The EBITDA bridge explains the impact of sales volume, selling price, mix, landed costs, payroll and other operating expenses.
- Two hires increase the next-12-month EBITDA by $66,964 (about $67K) compared with no new hires. The lowest cash is $886,530, or $36,530 above the required minimum.
- One more collection day in June 2027 changes the cash cushion into a $15,200 shortfall. Hiring should depend on collections and funding availability.

![Hiring scenarios](Hiring%20Scenarios.png)

## Files

- [Operating Budget and Cash Flow Forecast.xlsx](Operating%20Budget%20and%20Cash%20Flow%20Forecast.xlsx) – monthly model with scenarios and formulas
- [Sales Hiring and Cash Flow Analysis.docx](Sales%20Hiring%20and%20Cash%20Flow%20Analysis.docx) – short explanation of the project, calculations and results
- [data](data/) – approved budget, January–June actuals and July close

## How to use the model

Open the workbook in Excel with automatic calculation enabled. Start with Review. The yellow cells in Drivers are the inputs. Blue numbers in Budget and Actuals are supplied values. Green formulas link to another sheet. All amounts are in USD.

| Sheet | Purpose |
|---|---|
| Review | Financial results, budget vs actual, forecast vs budget and summary of cash |
| Drivers | Assumptions for volume, price, costs, headcount and payment days |
| Outlook | Monthly revenue, gross profit, payroll, expenses and EBITDA |
| Cash | Working capital, cash flow and month-end cash |
| Bridge | Difference in EBITDA explained by each driver |
| Budget | Fixed original 2026 budget |
| Actuals | Closed monthly results |
| Audit | Checks that calculations agree with the source values |

### Scenario and sensitivity analysis

1. Base inputs on Drivers: D4 = 1 (base), D5 = 2 (hires), D6 = 6 (closed months), D8 = 10 (October start). U38 = 39 (June 2027 collection days).
2. Change D5 from 0 to 4. Check Review E18 (next-12-month EBITDA), G18 (lowest cash) and J18 (cash above/below minimum).
3. Return D5 to 2. Change D4 to 2 for downside or 3 for upside. Return D4 to 1 for base.
4. Increase U38 to 40 to test a one-day collection delay. Restore 39 afterward.

### Update the rolling forecast

The original workbook is saved at the June close. Work on a copy.

1. Confirm the base inputs above. Open data/july_close.csv. Check column A matches Actuals C6:C30, then paste B2:B26 as values into Actuals J6:J30, including zeros.
2. Actuals J38 should show 25 values. Set Drivers D6 to 7. Audit J7:J18 and D20 should show no differences.
3. Review 2026 EBITDA ($46,096), rolling EBITDA ($371,039) and lowest cash ($882,334). The forecast now covers August 2026 to July 2027.
4. To restore the June close, set Drivers D6 back to 6 and clear Actuals J6:J30.

## Main financial calculations

- A driver is an assumption that affects the forecast, such as volume, price or staffing.
- Revenue = units × selling price. Cost of goods sold (COGS) = units × landed unit cost. Gross profit = revenue − COGS. Gross margin = gross profit / revenue.
- Operating expenses (OpEx) include payroll, delivery, commissions and other expenses. EBITDA means earnings before interest, taxes, depreciation and amortization.
- Price-volume-mix (PVM) analysis separates how many units were sold, the selling price and the share of each product. The EBITDA bridge also includes landed cost, payroll and other expenses.
- FTE (full-time equivalent) measures employee capacity. Payroll includes salaries, benefits and payroll taxes.
- DSO (days sales outstanding) measures collection days, DIO (days inventory outstanding) measures inventory days and DPO (days payable outstanding) measures supplier payment days. Net working capital = receivables + inventory − payables.
- Closing cash = opening cash + EBITDA − increase in working capital − capital spending − cash interest and taxes − debt principal repayments.

The workbook includes extra scenario inputs and a direct cash flow check for validation. It assumes incremental sales, a five-month sales ramp, no new borrowing and available capacity. Negative cash indicates funding is needed. There are no macros or external connections.
