# Author and portfolio owner - Divya Pradip Patil
"""Load the sample data, run SQL and save reports. Python 3.11+."""
import csv
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
REPORTS = ROOT / 'reports'


def query(db, sql):
    # Read the SQL results as rows with named columns
    return [dict(row) for row in db.execute(sql)]


def check(db, name, sql):
    """Stop if a check finds an incorrect or missing record."""
    issue = db.execute(sql).fetchone()
    if issue is not None:
        raise ValueError(f'{name} failed: {dict(issue)}')


def load(db, folder):
    db.row_factory = sqlite3.Row
    # Create empty tables before loading the sample data
    db.executescript((ROOT / 'sql/01_schema.sql').read_text(encoding='utf-8'))
    # Load each CSV into the matching SQLite table
    for table in ('customers', 'contracts', 'budget', 'ledger'):
        fields = [r['name'] for r in db.execute(f'PRAGMA table_info({table})')]
        with (folder / f'{table}.csv').open(newline='', encoding='utf-8-sig') as stream:
            rows = csv.reader(stream)
            if next(rows, []) != fields:
                raise ValueError(f'Unexpected columns in {table}')
            placeholders = ','.join('?' for _ in fields)
            db.executemany(f'INSERT INTO {table} VALUES ({placeholders})', rows)

    # Check all required customer months so a missing row is not treated as churn
    check(db, 'Customer calendar', """
        WITH expected AS (
            SELECT customer_id,month FROM customers CROSS JOIN calendar
            WHERE closed=1 AND month>=start_date
        )
        SELECT * FROM (SELECT * FROM expected EXCEPT SELECT customer_id,month FROM contracts)
        UNION ALL
        SELECT * FROM (SELECT customer_id,month FROM contracts EXCEPT SELECT * FROM expected)
    """)
    check(db, 'Starting balance', """
        SELECT d.customer_id,d.start_date FROM customers d LEFT JOIN contracts c
          ON c.customer_id=d.customer_id AND c.month=max(d.start_date,'2024-01-01')
        WHERE d.start_date>='2024-01-01' AND coalesce(c.mrr,0)=0
    """)
    check(db, 'GL calendar', """
        WITH expected AS (
            SELECT month, segment, column1 AS gl_account FROM calendar
            CROSS JOIN (SELECT DISTINCT segment FROM customers)
            CROSS JOIN (VALUES('4000'),('4090'),('4200')) WHERE closed=1
        )
        SELECT * FROM (SELECT * FROM expected EXCEPT SELECT month,segment,gl_account FROM ledger)
        UNION ALL
        SELECT * FROM (SELECT month,segment,gl_account FROM ledger EXCEPT SELECT * FROM expected)
    """)
    check(db, 'Plan calendar', """
        WITH expected AS (
            SELECT month,segment FROM calendar CROSS JOIN (SELECT DISTINCT segment FROM customers)
            WHERE month>='2026-01-01'
        )
        SELECT * FROM (SELECT * FROM expected EXCEPT SELECT month,segment FROM budget)
        UNION ALL
        SELECT * FROM (SELECT month,segment FROM budget EXCEPT SELECT * FROM expected)
    """)


def build(db, folder=DATA):
    load(db, folder)
    # Calculate MRR movements, retention, reconciliation and ARR variance
    db.executescript((ROOT / 'sql/02_close.sql').read_text(encoding='utf-8'))
    check(db, 'Contract terms', """
        SELECT month,customer_id FROM movement
        WHERE (opening=0 AND ending>0 AND month<>start_date) OR
              (opening>0 AND ending<>opening AND CAST(strftime('%m',month) AS INTEGER)<>renewal_month)
    """)
    check(db, 'Plan carry-forward', """
        SELECT p.month,p.segment FROM budget p
        LEFT JOIN budget b ON b.month=date(p.month,'-1 month') AND b.segment=p.segment
        JOIN monthly d ON d.month='2025-12-01' AND d.segment=p.segment
        WHERE p.opening<>coalesce(b.ending,d.ending)
    """)
    # Check that the contract records match the recurring revenue ledger
    check(db, 'Contract to GL', 'SELECT * FROM close_check WHERE residual<>0')
    check(db, 'MRR bridge', """
        SELECT * FROM monthly WHERE opening+new+expansion-contraction-churn<>ending
    """)
    check(db, 'ARR bridge', 'SELECT * FROM arr_bridge WHERE residual<>0')
    # Calculate renewal exposure and compare forecasts
    db.executescript((ROOT / 'sql/03_outlook.sql').read_text(encoding='utf-8'))
    # Only historical quarters should have actual renewal outcomes
    check(db, 'Available outcomes', """
        SELECT * FROM renewals WHERE (due_month<='2026-09-01')<>(renewed_mrr IS NOT NULL)
    """)
    check(db, 'Forecast coverage', """
        SELECT count(*) AS windows, count(actual_arr) AS closed FROM forecast
        HAVING count(*)<>12 OR count(actual_arr)<>9 OR count(driver_arr)<>12
    """)
    check(db, 'Risk calibration', """
        SELECT * FROM rates WHERE churn_rate IS NULL OR churn_rate NOT BETWEEN 0 AND 1
    """)


def tables(db):
    return {
        'plan_mrr': query(db, 'SELECT * FROM budget ORDER BY month,segment'),
        'monthly_mrr': query(db, 'SELECT * FROM monthly ORDER BY month,segment'),
        'ledger_reconciliation': query(db, 'SELECT * FROM close_check ORDER BY month,segment'),
        'retention': query(db, 'SELECT * FROM retention ORDER BY month,segment'),
        'arr_bridge': query(db, 'SELECT * FROM arr_bridge ORDER BY segment'),
        'model_rates': query(db, 'SELECT * FROM rates ORDER BY origin,segment,usage_band'),
        'quarterly_outlook': query(db, 'SELECT * FROM forecast ORDER BY target,segment'),
        # Keep this original secondary ranking check as a supporting CSV only
        'screening_test': query(db, 'SELECT * FROM screening_test ORDER BY quarter_end'),
        'backtest': query(db, """
            SELECT target,segment,actual_arr,driver_arr,benchmark_arr,
                   abs(driver_arr-actual_arr) AS driver_error,
                   abs(benchmark_arr-actual_arr) AS benchmark_error
            FROM forecast WHERE actual_arr IS NOT NULL ORDER BY target,segment
        """),
        'renewal_queue': query(db, """
            SELECT row_number() OVER (ORDER BY expected_loss DESC, customer_id) AS priority,
                   customer_id,segment,due_month,utilization_pct,usage_band,due_mrr*12 AS due_arr,
                   observations,round(churn_rate*100,2) AS loss_rate_pct,
                   round(expected_loss*12,2) AS exposure_arr
            FROM scored WHERE origin='2026-09-01' ORDER BY priority
        """)
    }


def publish(results, output=REPORTS):
    from revenue_dashboard import render
    output.mkdir(parents=True, exist_ok=True)
    # Write all reports before replacing the old files
    with TemporaryDirectory(dir=output) as tmp:
        for name, rows in results.items():
            with (Path(tmp) / f'{name}.csv').open('w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
                writer.writeheader()
                writer.writerows(rows)
        (Path(tmp) / 'Revenue_Review.html').write_text(render(results), encoding='utf-8')
        for path in Path(tmp).iterdir():
            path.replace(output / path.name)


if __name__ == '__main__':
    with closing(sqlite3.connect(':memory:')) as connection:
        build(connection)
        results = tables(connection)
        publish(results)
        print(f"Reconciled {len(results['ledger_reconciliation'])} segment-months. Reports in {REPORTS}")
