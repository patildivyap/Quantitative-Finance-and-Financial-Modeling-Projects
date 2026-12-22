# Operating plan methodology

Divya Pradip Patil | FP&A portfolio

## Model boundary

The June 2026 close fixes six months of actuals. The fiscal year follows the calendar year. The 2026 latest estimate combines those results with the remaining months at current assumptions. The next-12-month view starts one month after the close. The calculation schedules run through December 2027 to allow the horizon to move.

The income statement stops at EBITDA. The cash schedule includes operating working capital, capital spending, cash interest, taxes and principal payments. There is no revolver, refinancing or new equity in this model. A negative balance indicates an unfunded need. Monthly closing balances cannot establish daily liquidity.

## Model map

| Worksheet | What to examine |
|---|---|
| Review | YTD and full-year comparisons, rolling liquidity, chart sources and earnings drivers |
| Drivers | Scenario, hiring timing, availability of actuals, opening balances and monthly assumptions |
| Outlook | Units, price, landed cost, gross profit, loaded payroll, OpEx and EBITDA |
| Cash | Receivables, inventory, trade payables, cash flows and policy headroom |
| Bridge | Monthly allocation of the entire EBITDA change against the approved budget |
| Budget | Original operating plan with four October sales starts |
| Actuals | 25 source lines per closed month, including control totals |
| Audit | Missing records, ledger, bank, bridge, operating and cash-flow checks |

Blue figures on amber are changeable planning inputs. Blue figures in the historical and budget schedules are supplied records. Green figures draw on another sheet. A dash usually represents zero. A blank audit cell can indicate a check outside the applicable period.

## Roll the close forward

1. Work on a copy. Begin with `Drivers!D4:D6` equal to 1, 2 and 6. Restore `U38` to 39 if running the collection sensitivity.
2. Open [july_close.csv](../data/july_close.csv). Confirm the labels in column A align with `Actuals!C6:C30`. Paste **values only** from CSV `B2:B26` into `Actuals!J6:J30`. Include genuine zeros.
3. Confirm `Actuals!J38` shows 25. Set `Drivers!D6` to 7. Review `Audit!J7:J18`. The checks compare calculated sales, EBITDA and closing cash with the supplied ledger and bank controls. `Audit!D20` should be zero.
4. The forward window moves to August 2026-July 2027. Check the calculated 2026 EBITDA of **$46,096**, forward EBITDA of **$371,039** and low cash balance of **$882,334**. The planned year remains unchanged.
5. To reset, change `D6` back to 6 and clear only the 25 July input cells. August and September have open columns K and L for a future close in the same format. The supplied exercise ends in July.

The case supports 6-9 closed months, 0-4 incremental positions, and an October-December 2026 cohort start. Keep salary, unit and working-capital assumptions economically feasible. Use desktop Excel with automatic calculation. All extracts are embedded as values and require no path configuration.

## How the economics work

**Demand and staffing.** Monthly core units use seasonality and the selected demand adjustment. Add the expected output of each new rep at the scenario attainment rate. Ramp is the smaller of one and elapsed active months divided by five at default settings. Mature quota is 470 kits per month. The model rounds unit counts and assigns the residual to standard kits.

**Revenue and expense.** Each product has its own net price and landed unit cost. Product mix changes the blended gross profit per kit. New sales salary is $84,000 annually, loaded at 24% for benefits and payroll taxes. Recruiting costs $4,500 per start. Commissions and delivery vary with sales. Operations headcount is scheduled separately. May actuals include a $26,500 warehouse repair.

**Working capital.** A 30-day approximation converts sales into receivables using DSO, and COGS into inventory and payables using DIO and DPO. Net operating working capital equals AR + inventory - AP. Cash equals opening cash + EBITDA - increase in working capital - CapEx - cash interest and tax - principal. A second path estimates customer collections, inventory purchases and supplier payments and checks that the same cash movement results.

**Why one day matters.** At modeled June 2027 sales of $1,551,903, one collection day ties up about $51,730. With $36,530 of headroom the company can absorb only 0.71 extra days in that month, all else equal. A forecast of 40 DSO breaches policy. Confirm customer payment terms and aging before committing to offers.

## Earnings bridge

Let B denote budget, L the latest actual or forecast, Q total units, q product units, p net price, c unit cost and g budget gross profit per unit. The blended budget margin per unit is budget gross profit divided by total budget units.

| Driver | Signed impact on EBITDA |
|---|---|
| Volume | (Q_L - Q_B) × blended budget gross profit per unit |
| Product mix | Sum of q_L × g_B by product less Q_L × blended budget gross profit per unit |
| Price | Sum of q_L × (p_L - p_B) |
| Unit cost | Sum of q_L × (c_B - c_L) |
| Payroll | Budget less latest payroll, split between headcount at the planned average rate and the remaining rate or workforce mix variance |
| Other costs | Budget less latest delivery, commissions, marketing, admin and one-time expense |

The ordering assigns price and cost interactions to actual or forecast quantities. Bridge figures are earnings effects. On the Review P&L, the convention is latest less plan, so a positive cost change means more expense. A margin change is shown in percentage points. Dollar checks allow one cent for rounding.

## Review limits

The cases are conditional estimates with no probabilities attached. The model assumes incremental demand for rep output, full-month payroll, no cannibalization and no new borrowing. A fixed staffing plan may miss capacity constraints. Test slower attainment, later offers and higher collections days before using the recommendation. The budget and actual control rows are simulated extract totals. Agreement proves internal arithmetic consistency only.
