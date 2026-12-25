# Loan default model review

The model estimated about 131 defaults on 2,000 later loans. The simulated outcome was 174.

[Word report](Default%20Risk%20Ranking%20and%20Calibration.docx) · [Excel workbook](Loan%20Scores%20and%20Review%20Thresholds.xlsx) · [Python analysis](estimate_default_probabilities.py) · [Review volumes and missed defaults](results/review_thresholds.csv)

I used [SQL](select_eligible_loans.sql) to select loans with a full year of follow up. I estimated twelve month probability of default (PD) with logistic regression. I evaluated later loans using ROC AUC, Gini, KS, Brier score, calibration and precision and recall across six cutoffs.

6,000 synthetic loans. The 2024 group has higher underlying risk by design. No lending decisions are involved.

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python estimate_default_probabilities.py
```

Running `generate_sample_loans.py` separately replaces the simulated inputs.
