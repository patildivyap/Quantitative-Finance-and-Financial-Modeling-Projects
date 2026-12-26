-- Author and portfolio owner - Divya Pradip Patil
-- List the active contracts that are due to renew in the next 3 months
-- Use only information known at the start of that quarter for predictions
CREATE TEMP TABLE renewals AS
WITH offsets(n) AS (VALUES(1),(2),(3)), due AS (
    SELECT s.month AS origin, date(s.month,'+'||n||' months') AS due_month,
           s.customer_id, d.segment, s.mrr AS due_mrr, s.utilization_pct,
           CASE WHEN s.utilization_pct<50 THEN 'Low'
                WHEN s.utilization_pct<75 THEN 'Medium' ELSE 'High' END AS usage_band
    FROM contracts s JOIN customers d USING(customer_id) CROSS JOIN offsets
    WHERE s.mrr>0 AND strftime('%m',s.month) IN ('03','06','09','12')
      AND CAST(strftime('%m',date(s.month,'+'||n||' months')) AS INTEGER)=d.renewal_month
)
SELECT d.*, o.mrr AS renewed_mrr,
       CASE WHEN o.mrr=0 THEN due_mrr WHEN o.mrr>0 THEN 0 END AS lost_mrr
FROM due d LEFT JOIN contracts o
  ON o.customer_id=d.customer_id AND o.month=d.due_month;

-- At each quarter-end use only renewal results known at that date
-- Dollar-weighted loss rate = cancelled MRR / MRR due for renewal
-- For small groups, include $25,000 of MRR at the overall loss rate for the same usage group
-- This makes the estimate less dependent on a few accounts
CREATE TEMP TABLE rates AS
WITH origins AS (
    SELECT DISTINCT origin FROM renewals WHERE origin>='2025-12-01'
), history AS (
    SELECT o.origin, h.segment,h.usage_band,count(*) AS observations,
           sum(h.due_mrr) AS exposure,sum(h.lost_mrr) AS lost,
           sum(h.renewed_mrr-h.due_mrr) AS net_change
    FROM origins o JOIN renewals h ON h.due_month<=o.origin
    GROUP BY o.origin,h.segment,h.usage_band
), pooled AS (
    SELECT origin, usage_band, 1.0*sum(lost)/sum(exposure) AS loss_rate,
           1.0*sum(net_change)/sum(exposure) AS net_rate
    FROM history GROUP BY origin,usage_band
), required AS (
    SELECT DISTINCT origin,segment,usage_band FROM renewals WHERE origin>='2025-12-01'
)
SELECT k.*,coalesce(observations,0) AS observations,coalesce(exposure,0) AS history_mrr,
       (coalesce(lost,0)+25000*p.loss_rate)/(coalesce(exposure,0)+25000) AS churn_rate,
       (coalesce(net_change,0)+25000*p.net_rate)/(coalesce(exposure,0)+25000) AS net_rate
FROM required k LEFT JOIN history h USING(origin,segment,usage_band)
LEFT JOIN pooled p USING(origin,usage_band);

-- Estimate dollars at risk by multiplying due MRR by the loss rate
-- Net renewal change is used separately for the forecast
CREATE TEMP TABLE scored AS
SELECT origin, due_month, segment, customer_id, usage_band, utilization_pct, due_mrr,
       observations, churn_rate, due_mrr*churn_rate AS expected_loss,
       due_mrr*net_rate AS expected_net_change
FROM renewals JOIN rates USING(origin,segment,usage_band);

-- Compare two forecasts for the next 3 months
-- Trend repeats the previous quarter net increase in MRR
-- Renewal model adds 3 months of average new MRR and estimated net renewal changes
CREATE TEMP TABLE forecast AS
WITH due AS (
    SELECT origin,segment,sum(due_mrr) AS book, sum(expected_net_change) AS renewal_change
    FROM scored GROUP BY origin,segment
), acquisitions AS (
    SELECT d.origin,d.segment,avg(m.new)*3 AS wins
    FROM due d JOIN monthly m ON m.segment=d.segment
        AND m.month BETWEEN date(d.origin,'-5 months') AND d.origin
    GROUP BY d.origin,d.segment
)
SELECT d.origin,date(d.origin,'+3 months') AS target,d.segment,
       s.ending*12 AS start_arr,d.book*12 AS due_arr,
       round(a.wins*12) AS new_arr,round(d.renewal_change*12) AS renewal_change_arr,
       round(12*(s.ending+a.wins+d.renewal_change)) AS driver_arr,
       (2*s.ending-prev.ending)*12 AS benchmark_arr,
       b.ending*12 AS planned_arr, actual.ending*12 AS actual_arr
FROM due d JOIN acquisitions a USING(origin,segment)
JOIN monthly s ON s.month=d.origin AND s.segment=d.segment
JOIN monthly prev ON prev.month=date(d.origin,'-3 months') AND prev.segment=d.segment
JOIN budget b ON b.month=date(d.origin,'+3 months') AND b.segment=d.segment
LEFT JOIN monthly actual ON actual.month=b.month AND actual.segment=d.segment;

-- Optional supporting check of the original ranking analysis
-- Compare the top 15 estimated exposure accounts with the 15 largest accounts
-- Rank before joining the future results to avoid using future information
-- Measure how much later churn each ranking identified, not savings
CREATE TEMP TABLE screening_test AS
WITH ranked AS (
    SELECT origin,customer_id,due_month,
           row_number() OVER (PARTITION BY origin ORDER BY expected_loss DESC,customer_id) AS risk_rank,
           row_number() OVER (PARTITION BY origin ORDER BY due_mrr DESC,customer_id) AS size_rank
    FROM scored
)
SELECT date(k.origin,'+3 months') AS quarter_end, count(*) AS renewals_due,
       sum(r.lost_mrr)*12 AS churn_arr,
       sum(CASE WHEN risk_rank<=15 THEN r.lost_mrr ELSE 0 END)*12 AS risk_top15_arr,
       sum(CASE WHEN size_rank<=15 THEN r.lost_mrr ELSE 0 END)*12 AS size_top15_arr,
       sum(CASE WHEN risk_rank<=15 AND r.lost_mrr>0 THEN 1 ELSE 0 END) AS risk_top15_churns,
       sum(CASE WHEN size_rank<=15 AND r.lost_mrr>0 THEN 1 ELSE 0 END) AS size_top15_churns
FROM ranked k JOIN renewals r USING(origin,customer_id,due_month)
WHERE r.renewed_mrr IS NOT NULL GROUP BY k.origin;
