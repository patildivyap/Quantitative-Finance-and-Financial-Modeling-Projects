# Metric definitions and close procedures

Divya Pradip Patil | FP&A portfolio

## Data contract

All dates use ISO format with day 01 as the month key. Dollars are USD. The closed history spans January 2024 through September 2026. The approved plan covers calendar 2026.

| Input | One row represents | Fields and decisions |
|---|---|---|
| [customers](../data/customers.csv) | An account | Synthetic customer ID, fixed segment, contract start and annual renewal month |
| [contracts](../data/contracts.csv) | One account in one month | Subscription MRR in whole dollars and a 0-100 utilization percentage |
| [ledger](../data/ledger.csv) | A month, segment and GL account | 4000 recurring subscriptions, 4090 negative service credits, 4200 implementation services |
| [budget](../data/budget.csv) | A month and segment | Opening and ending MRR plus new, expansion, contraction and churn. Losses enter as positive magnitudes. |

All subscriptions start on the first day of the month and renew annually. Each active account has one contract. Churn creates a zero row that persists to the last closed month. Reactivations, partial months, FX and migrations are out of scope. Some accounts predate the first snapshot. January 2024 is the opening reference and February 2024 the first complete movement month.

The budget uses the December 2025 closing renewal book and separate acquisition assumptions. Its opening ties to actuals and each subsequent opening ties to the prior budget close. The synthetic mid-market segment faces declining adoption and a higher cancellation risk. The simulator contains the data-generating rules. The prediction queries see only the supplied observed fields.

## Revenue and budget logic

**Monthly recurring revenue (MRR)** is the sum of active subscription rates at month-end. SQL `LAG` compares each customer to its prior snapshot. A first sale adds new MRR. An increase on renewal is expansion. A reduction with a positive balance is contraction. A fall to zero is churn.

**ARR** is 12 × ending MRR. Use the ending balance at a point in time. Summing the run rates of consecutive months would double-count the same contracts. The September bridge annualizes only the signed January-September flow differences. Positive amounts are favorable.

| Component | Company ARR variance |
|---|---:|
| September budget | $20,425,272 |
| New business below target | ($208,920) |
| Less expansion | ($105,852) |
| Higher contraction | ($62,172) |
| Higher churn | ($997,092) |
| September actual | $19,051,236 |

**Monthly reported revenue** sums all three ledger accounts. Because this case assumes full months and uniform subscription recognition, MRR ties to 4000. For September, $1,587,603 - $5,348 + $50,959 = $1,633,214. The $19,486 August mid-market credit includes an exceptional $18,500 customer service adjustment that leaves future subscription rates unchanged. A production implementation would also bridge effective dates, revenue deferrals, contract amendments, foreign currency and accounting policy.

## Retention

Fix the cohort of positive-MRR accounts at the same month last year. Keep every original customer in the calculation, including subsequent cancellations at zero. New customers are excluded. For September, the opening cohort has 793 accounts and $1,324,501 of MRR.

- **Net revenue retention (NRR)** divides current MRR for that cohort by its opening MRR. $1,251,473 / $1,324,501 = 94.5%.
- **Gross revenue retention (GRR)** caps each account at its own opening MRR before summing. $1,120,668 / $1,324,501 = 84.6%.

The dashboard recomputes portfolio ratios from dollar totals. Averaging percentages across customer segments would give small and large books equal weight.

## Two different tests

### 1. Ending ARR forecast

At each quarter-end, predict each segment three months ahead. Use December 2025, March 2026 and June 2026 as historical origins. September 2026 produces the live Q4 case. No December actual is available.

- **Trend benchmark** adds the prior quarter's absolute net ARR change to the current closing balance.
- **Renewal model** starts with the same balance, adds three times average monthly new ARR over six closed months, then adds the estimated net change from renewals due in the coming quarter. The net change already includes churn, contraction and expansion. Deducting expected churn a second time would understate the forecast.
- **Weighted absolute percentage error (WAPE)** equals the sum of absolute errors divided by the sum of actual ending ARR across the nine closed segment-quarter cells. Errors are taken before aggregation so offsetting segment misses remain visible. The benchmark wins 2.08% to 2.42%. Model selection and evaluation share the same small historical sample. No independent future performance is implied.

### 2. Renewal review queue

Measure utilization at quarter-end, before renewals. Low means below 50%, medium means 50% to below 75%, and high means at least 75%. Only contracts active on the origin date with an anniversary in the following quarter enter that queue.

For each origin, segment and band, use only outcomes through the origin. Estimate dollar-weighted loss and net-change rates from historical amounts due. Smooth thin cells with a fixed $25,000 of prior MRR at the portfolio rate for that usage band. This is a modeling assumption. It avoids treating a small cell with no observed cancellations as risk free.

```text
loss rate = (lost MRR + 25,000 × pooled band loss rate) / (due MRR + 25,000)
net rate  = (net change + 25,000 × pooled band net rate) / (due MRR + 25,000)
estimated exposure = current account ARR × loss rate
```

Exposure measures dollar risk at a group rate. It is neither a customer-specific probability nor a guaranteed recovery. Review capacity is fixed at 15 accounts per quarter. Rank by full-precision exposure, using customer ID to break ties. Compare against a separate ranking by starting contract value with the same 15-account capacity. Attach outcomes only after ranking.

| 2026 quarter | Renewals | Lost ARR | Lost ARR in exposure top 15 | Lost ARR in size top 15 |
|---|---:|---:|---:|---:|
| Q1 | 196 | $526,968 | $94,296 | $0 |
| Q2 | 212 | $810,480 | $131,784 | $186,312 |
| Q3 | 211 | $601,548 | $188,892 | $0 |
| **Total** | **619** | **$1,938,996** | **$414,972** | **$186,312** |

This test measures the share of actual churn dollars flagged before renewal. It does not measure treatment effectiveness. In the simulation, adoption and churn are related by design. Collect cancellation reasons and use a controlled outreach pilot before attributing any retention uplift.

## Close controls and changes

[run.py](../run.py) enforces keys, monthly completeness, anniversary restrictions, plan continuity, GL reconciliation, bridge identities and forecast coverage before publishing. A failed check leaves old reports in place. Treat them as stale until the error is resolved. The source CSVs remain unchanged by regular refreshes.

The [tests](../tests/test_close.py) include duplicate or missing records, a one-dollar ledger discrepancy and a time-order test. The latter doubles future MRR and changes future utilization to verify that the first forecast remains unchanged. The regression tests compare against the supplied snapshot. If changing assumptions, preserve a clean copy and document new expected results.

This is a fixed September case. Advancing the reporting period requires updating the calendar, plan period, forecast origins and date-specific report text and assertions together.
