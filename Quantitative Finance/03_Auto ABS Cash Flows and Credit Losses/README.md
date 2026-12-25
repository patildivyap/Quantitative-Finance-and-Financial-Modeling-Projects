# Auto loan ABS cash flows

How far can defaults rise before the senior note loses principal? With 45% recovery and 10% annual prepayments the boundary was about 13.38% annual defaults.

[Word report](When%20Senior%20Auto%20ABS%20Notes%20Take%20Losses.docx) · [Excel workbook](Monthly%20Waterfall%20and%20Tranche%20Balances.xlsx) · [Python analysis](simulate_auto_loan_waterfall.py) · [Senior loss thresholds](results/senior_loss_threshold.csv)

I modeled an ABS cash flow waterfall with senior and junior tranches. I varied conditional prepayment rate (CPR), conditional default rate (CDR) and recovery (which determines loss given default) in five scenarios. Python also calculates interest, weighted average life (WAL) and present value.

Illustrative $10 million pool with a 36 month term, immediate recoveries and no reserve.

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python simulate_auto_loan_waterfall.py
```
