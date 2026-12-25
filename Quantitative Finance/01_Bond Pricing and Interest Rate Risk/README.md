# Treasury curve and bond risk

A bond with 25% of the face amount accounted for 46.6% of the portfolio DV01. I checked whether its longer cash flows explained that difference.

[Word report](Bond%20Sensitivity%20to%20Yield%20Curve%20Shifts.docx) · [Excel workbook](Discount%20Factors%20and%20Bond%20Cash%20Flows.xlsx) · [Python analysis](price_bonds_and_measure_dv01.py) · [Dollar sensitivity by maturity](results/key_rate_dv01.csv)

I used yield curve bootstrapping to derive spot rates from Treasury par yields. I calculated yield to maturity (YTM), modified duration, convexity and DV01, then tested parallel and nonparallel curve shifts. The three key rate buckets add up to about $434 per basis point.

FRED Treasury yields for December 31, 2024 and three hypothetical bonds. [DGS6MO](https://fred.stlouisfed.org/series/DGS6MO) [DGS1](https://fred.stlouisfed.org/series/DGS1) [DGS2](https://fred.stlouisfed.org/series/DGS2) [DGS3](https://fred.stlouisfed.org/series/DGS3) [DGS5](https://fred.stlouisfed.org/series/DGS5) [DGS7](https://fred.stlouisfed.org/series/DGS7) [DGS10](https://fred.stlouisfed.org/series/DGS10)

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python price_bonds_and_measure_dv01.py
```
