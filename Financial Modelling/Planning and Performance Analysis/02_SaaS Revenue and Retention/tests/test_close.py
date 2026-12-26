# Author and portfolio owner - Divya Pradip Patil
"""Regression checks plus corrupt extract and temporal leakage tests."""
import csv
import shutil
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from revenue_analysis import DATA, ROOT, build, tables, query, publish


class CloseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = sqlite3.connect(':memory:')
        build(cls.db)
        cls.result = tables(cls.db)

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def test_combined_bridge(self):
        rows = self.result['arr_bridge']
        self.assertEqual(len(rows), 3)
        self.assertEqual(sum(r['sep_actual'] for r in rows), 19_051_236)
        self.assertEqual(sum(r['variance'] for r in rows), -1_374_036)
        self.assertTrue(all(r['residual']==0 for r in rows))

    def test_revenue_scope(self):
        gl = self.result['ledger_reconciliation']
        self.assertEqual(len(gl), 99)
        self.assertTrue(all(r['residual']==0 for r in gl))
        sep = [r for r in gl if r['month']=='2026-09-01']
        self.assertEqual(sum(r['reported_revenue'] for r in sep), 1_633_214)
        self.assertEqual(sum(r['contract_mrr'] for r in sep), 1_587_603)

    def test_fixed_cohort_by_independent_lookup(self):
        old = dict(self.db.execute("SELECT customer_id,mrr FROM contracts WHERE month='2025-09-01' AND mrr>0"))
        new = dict(self.db.execute("SELECT customer_id,mrr FROM contracts WHERE month='2026-09-01'"))
        sep = [r for r in self.result['retention'] if r['month']=='2026-09-01']
        self.assertEqual(sum(r['cohort_mrr'] for r in sep), sum(old.values()))
        self.assertEqual(sum(r['retained_mrr'] for r in sep), sum(new[k] for k in old))
        self.assertEqual(sum(r['gross_retained_mrr'] for r in sep),
                         sum(min(new[k], v) for k, v in old.items()))

    def test_holdout_and_queue(self):
        self.assertEqual(len(self.result['backtest']), 9)
        self.assertEqual(len(self.result['renewal_queue']), 216)
        self.assertEqual(len({r['customer_id'] for r in self.result['renewal_queue']}),216)
        self.assertEqual(sum(r['due_arr'] for r in self.result['renewal_queue']),4_871_388)
        future = [r for r in self.result['quarterly_outlook'] if r['target']=='2026-12-01']
        self.assertTrue(all(r['actual_arr'] is None for r in future))
        self.assertEqual(sum(r['benchmark_arr'] for r in future),19_700_856)

    def test_priority_coverage(self):
        quarters = self.result['screening_test']
        self.assertEqual(len(quarters),3)
        self.assertEqual(sum(r['renewals_due'] for r in quarters),619)
        self.assertEqual(sum(r['churn_arr'] for r in quarters),1_938_996)
        self.assertEqual(sum(r['risk_top15_arr'] for r in quarters),414_972)
        self.assertEqual(sum(r['size_top15_arr'] for r in quarters),186_312)

    def test_future_values_cannot_change_first_forecast(self):
        # Alter all post-origin predictor inputs and re-run just the modeling SQL.
        # The training set and the first Q1 prediction must remain unchanged.
        sql = """SELECT segment,driver_arr,benchmark_arr FROM forecast
                 WHERE origin='2025-12-01' ORDER BY segment"""
        with closing(sqlite3.connect(':memory:')) as db:
            build(db)
            before = query(db,sql)
            db.executescript("""
                DROP TABLE forecast;
                DROP TABLE screening_test;
                DROP TABLE rates;
                DROP TABLE renewals;
                DROP TABLE scored;
                UPDATE contracts SET mrr=mrr*2,utilization_pct=1 WHERE month>'2025-12-01';
                UPDATE monthly SET new=new*2,ending=ending*2 WHERE month>'2025-12-01';
            """)
            db.executescript((ROOT / 'sql/03_outlook.sql').read_text(encoding='utf-8'))
            self.assertEqual(before, query(db,sql))

    def test_published_html_and_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            publish(self.result,folder)
            html = (folder/'Revenue_Review.html').read_text(encoding='utf-8')
            self.assertIn('$1,374,036',html)
            self.assertEqual(html.count('type="radio"'),4)
            self.assertEqual(len(list(folder.glob('*.csv'))),10)

    def reject(self, file, edit, error, message):
        with tempfile.TemporaryDirectory() as tmp, closing(sqlite3.connect(':memory:')) as db:
            folder = Path(tmp) / 'test_data'
            shutil.copytree(DATA,folder)
            path = folder / file
            with path.open(newline='',encoding='utf-8') as f:
                rows = list(csv.reader(f))
            edit(rows)
            with path.open('w',newline='',encoding='utf-8') as f:
                csv.writer(f).writerows(rows)
            with self.assertRaisesRegex(error,message):
                build(db,folder)

    def test_missing_customer_month(self):
        self.reject('contracts.csv', lambda r: r.pop(1000), ValueError, 'Customer calendar')

    def test_duplicate_customer_month(self):
        self.reject('contracts.csv', lambda r: r.append(r[2]), sqlite3.IntegrityError, 'UNIQUE')

    def test_missing_credit_account(self):
        self.reject('ledger.csv', lambda r: r.pop(2), ValueError, 'GL calendar')

    def test_one_dollar_gl_error(self):
        def edit(rows):
            rows[1][3] = str(int(rows[1][3])+1)
        self.reject('ledger.csv', edit, ValueError, 'Contract to GL')

    def test_unbalanced_budget(self):
        self.reject('budget.csv', lambda r: r[1].__setitem__(-1,'1'), sqlite3.IntegrityError, 'CHECK')

    def test_wrong_plan_opening(self):
        def edit(rows):
            for i in (2,7):
                rows[1][i] = str(int(rows[1][i])+1)
        self.reject('budget.csv', edit, ValueError, 'Plan carry-forward')


if __name__ == '__main__':
    unittest.main()
