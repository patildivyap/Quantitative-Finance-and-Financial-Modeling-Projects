# Independent price verification

Of 60 positions, eight needed a closer look at the desk mark and twelve needed better quote evidence.

[Word report](ABS%20Pricing%20Exceptions%20and%20Review%20Priorities.docx) · [Excel workbook](Desk%20Marks%20and%20Vendor%20Price%20Checks.xlsx) · [Python analysis](flag_mark_differences.py) · [Review decisions](results/positions_reviewed.csv)

I used [SQL](screen_vendor_quotes.sql) for the quote quality checks in this independent price verification (IPV) exercise. Python calculates the independent reference price, signed valuation difference and tolerance based exceptions. The largest mark exception was $18,840 on ABS042.

Fictional ABS positions, vendors and thresholds. Prices are per $100 of face amount.

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python flag_mark_differences.py
```

Running `generate_sample_quotes.py` separately replaces the simulated inputs.
