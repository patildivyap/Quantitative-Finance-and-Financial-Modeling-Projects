-- Author and portfolio owner - Divya Pradip Patil
-- January 2024 is a starting snapshot. Its opening movements are unobserved.
CREATE TEMP TABLE movement AS
WITH ordered AS (
    SELECT month, customer_id, segment, start_date, renewal_month, mrr,
           lag(mrr) OVER (PARTITION BY customer_id ORDER BY month) AS last_mrr
    FROM contracts JOIN customers USING(customer_id)
)
SELECT month, customer_id, segment, start_date, renewal_month,
       coalesce(last_mrr,0) AS opening,
       CASE WHEN month=start_date THEN mrr ELSE 0 END AS new,
       CASE WHEN last_mrr>0 AND mrr>last_mrr THEN mrr-last_mrr ELSE 0 END AS expansion,
       CASE WHEN mrr>0 AND mrr<last_mrr THEN last_mrr-mrr ELSE 0 END AS contraction,
       CASE WHEN mrr=0 AND last_mrr>0 THEN last_mrr ELSE 0 END AS churn,
       mrr AS ending
FROM ordered WHERE month>'2024-01-01';

CREATE TEMP TABLE monthly AS
SELECT month, segment, sum(opening) AS opening, sum(new) AS new,
       sum(expansion) AS expansion, sum(contraction) AS contraction,
       sum(churn) AS churn, sum(ending) AS ending
FROM movement GROUP BY month,segment;
CREATE UNIQUE INDEX monthly_key ON monthly(month,segment);

-- The denominator is locked at t-12. Gross retention caps each individual
-- account, so another customer's expansion cannot mask its contraction.
CREATE TEMP TABLE retention AS
SELECT c.month, d.segment, count(*) AS opening_customers, sum(p.mrr) AS cohort_mrr,
       sum(c.mrr) AS retained_mrr, sum(min(c.mrr,p.mrr)) AS gross_retained_mrr,
       round(100.0*sum(c.mrr)/sum(p.mrr),2) AS nrr_pct,
       round(100.0*sum(min(c.mrr,p.mrr))/sum(p.mrr),2) AS grr_pct
FROM contracts c JOIN customers d USING(customer_id)
JOIN contracts p ON p.customer_id=c.customer_id AND p.month=date(c.month,'-12 months')
WHERE p.mrr>0 GROUP BY c.month,d.segment;

-- This case has first-of-month starts and full months of service.
-- Account 4000 therefore ties to MRR. 4090 and 4200 do not enter ARR.
CREATE TEMP TABLE close_check AS
WITH book AS (
    SELECT month,segment,sum(mrr) AS contract_mrr
    FROM contracts JOIN customers USING(customer_id) GROUP BY month,segment
), gl AS (
    SELECT month, segment,
           sum(CASE WHEN gl_account='4000' THEN amount ELSE 0 END) AS recurring_gl,
           sum(CASE WHEN gl_account='4090' THEN amount ELSE 0 END) AS credits,
           sum(CASE WHEN gl_account='4200' THEN amount ELSE 0 END) AS services,
           sum(amount) AS reported_revenue
    FROM ledger GROUP BY month,segment
)
SELECT month,segment,contract_mrr,recurring_gl,credits,services,reported_revenue,
       contract_mrr-recurring_gl AS residual
FROM book JOIN gl USING(month,segment);

-- Compare YTD flows once, then reconcile the change in point-in-time ARR.
CREATE TEMP TABLE arr_bridge AS
WITH b AS (
    SELECT a.segment, 12*sum(a.new-p.new) AS new_sales,
           12*sum(a.expansion-p.expansion) AS expansion,
           12*sum(p.contraction-a.contraction) AS contraction,
           12*sum(p.churn-a.churn) AS churn,
           12*max(CASE WHEN a.month='2026-09-01' THEN p.ending END) AS sep_plan,
           12*max(CASE WHEN a.month='2026-09-01' THEN a.ending END) AS sep_actual
    FROM monthly a JOIN budget p USING(month,segment)
    GROUP BY a.segment
)
SELECT segment,sep_plan,new_sales,expansion,contraction,churn,sep_actual,
       sep_actual-sep_plan AS variance,
       sep_actual-sep_plan-new_sales-expansion-contraction-churn AS residual
FROM b;
