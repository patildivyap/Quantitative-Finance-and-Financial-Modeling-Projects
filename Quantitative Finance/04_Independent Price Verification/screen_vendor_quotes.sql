-- I kept quotes available at the cut off and counted duplicate timestamps
WITH eligible AS (
    SELECT *, DENSE_RANK() OVER (
        PARTITION BY security, vendor ORDER BY quote_time DESC
    ) AS recency
    FROM quotes WHERE quote_time <= '2025-06-30 16:00'
),
latest AS (
    SELECT security, vendor, MAX(quote_time) AS last_seen,
           COUNT(*) AS copies, MAX(price) AS price, MAX(units) AS units
    FROM eligible WHERE recency = 1
    GROUP BY security, vendor
),
screen AS (
    SELECT p.*, v.vendor, q.last_seen, q.price,
           CASE WHEN q.security IS NULL THEN 'Missing'
                WHEN q.copies > 1 THEN 'Duplicate'
                WHEN q.units <> 'per100' THEN 'Units'
                WHEN q.last_seen < '2025-06-30 09:00' THEN 'Stale'
                WHEN q.price IS NULL OR q.price <= 0 THEN 'Invalid'
                ELSE 'Usable' END AS status
    FROM positions p CROSS JOIN vendors v
    LEFT JOIN latest q ON p.security = q.security AND v.vendor = q.vendor
)
SELECT * FROM screen ORDER BY security, vendor;
