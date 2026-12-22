# Which renewals deserve attention after a $1.37M ARR miss?

**Divya Pradip Patil** | FP&A portfolio | SQL, Python and SQLite | September 2026 close | Simulated software business

[Full Word report](docs/SaaS_Revenue_and_Customer_Retention.docx) | [Project files](PROJECT_FILES.md)

Pineworth Cloud sells annual software subscriptions. Finance needs to explain September's recurring revenue shortfall, reset the year-end forecast and decide which 15 of 216 upcoming renewals deserve a closer review.

**December outlook**  
Carry **$19.70M** of annual recurring revenue (ARR) into the December outlook, about $2.00M below budget. Prioritize the 15 largest estimated churn exposures. Twelve of those accounts are in the mid-market segment.

[Read the one-page decision memo](docs/Revenue_Decision.pdf) | [Open the dashboard file](reports/Revenue_Review.html) | [Review the methods](docs/methods.md) | [Inspect the account ranking](reports/renewal_queue.csv)

Download the HTML file and open it locally for the segment filters. The dashboard runs offline. The chart below summarizes the full portfolio.

![September ARR variance from new business, expansion, contraction and churn](docs/arr-bridge.png)

## The decision behind the dashboard

- **Separate growth from retention.** A $1.72M mid-market shortfall outweighed a $466,380 enterprise surplus. Churn above budget explains $997,092 of the $1,374,036 net miss across all segments.
- **Choose a forecast using historical performance.** Repeating prior-quarter net adds produced 2.08% weighted absolute percentage error across nine segment-quarter forecasts. The renewal model returned 2.42%. Budget remains the target and the simpler forecast is the working estimate.
- **Use the renewal model for a different decision.** At 15 reviews per quarter across Q1-Q3, its ranking identified 21.4% of subsequently lost ARR. The largest-contract ranking identified 9.6%. The exposure screen lost to size alone in Q2. Three quarters provide limited evidence.
- **Keep the financial statements separate from the sales metric.** September reported revenue of $1,633,214 includes implementation services and credits. Only $1,587,603 in monthly subscription revenue enters the ARR calculation.

## Reproduce the analysis

Use Python 3.11+ with SQLite 3.37+ for STRICT tables. Everything runs with the standard library. Run these commands in the extracted project directory.

```bash
python run.py
python -m unittest discover -s tests -v
```

The first command validates the four CSV inputs, builds an in-memory database, executes the SQL and writes ten CSV reports and one self-contained HTML dashboard to `reports/`. The second runs 13 checks, including deliberately corrupted inputs and a test that changes future data to detect look-ahead bias.

The included CSV files are sufficient to run the project. To regenerate the synthetic extracts in a fresh copy, run `python simulate.py` before rebuilding. This replaces the four input CSVs with the seeded case. No account, API key or external service is required.

## Follow the analysis

| Business question | Calculation | Output |
|---|---|---|
| Do subscriptions agree with the general ledger? | [Monthly close](sql/02_close.sql) | [99 reconciliations](reports/ledger_reconciliation.csv) |
| What caused the annual recurring revenue variance? | [Monthly actuals](reports/monthly_mrr.csv) and [budget](reports/plan_mrr.csv) | [ARR bridge](reports/arr_bridge.csv) |
| How much of last year's book remains? | [Fixed-cohort retention](sql/02_close.sql) | [NRR and GRR](reports/retention.csv) |
| Which December forecast is credible? | [Rolling forecasts](sql/03_outlook.sql) | [Outlook](reports/quarterly_outlook.csv) and [backtest](reports/backtest.csv) |
| Who needs a renewal review? | [Historical loss rates](reports/model_rates.csv) | [Priority list](reports/renewal_queue.csv) and [historical coverage](reports/screening_test.csv) |

## Sources and limitations

Pineworth Cloud, its 1,189 account IDs and all 28,558 customer-month observations are synthetic. [The simulator](simulate.py) documents the assumed acquisition, pricing, adoption and cancellation behavior. No actual employer or customer data appears here.

The [CrowdStrike FY2026 Form 10-K](https://www.sec.gov/Archives/edgar/data/1535527/000153552726000010/crwd-20260131.htm) describes a prior-year customer cohort approach to dollar-based net retention. This case uses its own monthly contract definitions, described in [methods](docs/methods.md). No public-company results were used as operating inputs.
