-- Author and portfolio owner - Divya Pradip Patil
-- Create tables for customers, monthly contracts, general ledger and budget
-- Primary keys prevent duplicate records and checks reject invalid inputs
PRAGMA foreign_keys = ON;
CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY NOT NULL,
    segment TEXT NOT NULL CHECK(segment IN ('Small business','Mid-market','Enterprise')),
    start_date TEXT NOT NULL,
    renewal_month INTEGER NOT NULL CHECK(renewal_month BETWEEN 1 AND 12),
    CHECK(strftime('%Y-%m-01',start_date) IS start_date),
    CHECK(renewal_month=CAST(strftime('%m',start_date) AS INTEGER))
) STRICT;

CREATE TABLE contracts (
    month TEXT NOT NULL, customer_id TEXT NOT NULL REFERENCES customers,
    mrr INTEGER NOT NULL CHECK(mrr>=0),
    utilization_pct INTEGER NOT NULL CHECK(utilization_pct BETWEEN 0 AND 100),
    PRIMARY KEY (month,customer_id)
) STRICT;
CREATE UNIQUE INDEX account_path ON contracts(customer_id,month);

CREATE TABLE ledger (
    month TEXT NOT NULL, segment TEXT NOT NULL,
    gl_account TEXT NOT NULL CHECK(gl_account IN ('4000','4090','4200')),
    amount INTEGER NOT NULL CHECK(CASE gl_account WHEN '4090' THEN amount<=0 ELSE amount>=0 END),
    PRIMARY KEY (month,segment,gl_account)
) STRICT;

-- Contraction and churn are entered as positive losses and deducted in the calculation
CREATE TABLE budget (
    month TEXT NOT NULL, segment TEXT NOT NULL, opening INTEGER NOT NULL,
    new INTEGER NOT NULL, expansion INTEGER NOT NULL, contraction INTEGER NOT NULL,
    churn INTEGER NOT NULL, ending INTEGER NOT NULL,
    CHECK(min(opening,new,expansion,contraction,churn,ending)>=0),
    CHECK(opening+new+expansion-contraction-churn=ending),
    PRIMARY KEY (month,segment)
) STRICT;

-- Create the monthly calendar and mark which months have actuals
CREATE TABLE calendar(month TEXT PRIMARY KEY, closed INTEGER) STRICT;
WITH RECURSIVE months(m) AS (
    VALUES('2024-01-01')
    UNION ALL SELECT date(m,'+1 month') FROM months WHERE m<'2026-12-01'
)
INSERT INTO calendar SELECT m, m<='2026-09-01' FROM months;
