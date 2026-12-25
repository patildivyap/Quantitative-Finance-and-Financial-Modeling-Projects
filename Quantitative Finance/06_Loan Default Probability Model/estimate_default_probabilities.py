"""Divya Pradip Patil | Default Risk"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sqlite3
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve, brier_score_loss, confusion_matrix

folder = Path(__file__).resolve().parent
out = folder / "results"
out.mkdir(exist_ok=True)
plt.rcParams.update({"figure.figsize": (8, 3.45), "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.prop_cycle": plt.cycler(color=["#22516b", "#b4592c", "#46856e", "#876795"])})

with sqlite3.connect(":memory:") as db:
    pd.read_csv(folder / "sample_loan_records.csv").to_sql("loans", db, index=False)
    data = pd.read_sql_query((folder / "select_eligible_loans.sql").read_text(), db)

# These four fields were known at origination
features = ["dti", "utilization", "late_count", "years_on_file"]
train = data[data.year <= 2022]
test = data[data.year == 2024].copy()
# Leave time for the 2022 loans to complete a full year of follow up
model = LogisticRegression(max_iter=1000)
model.fit(train[features], train.default12)
# Column 1 gives the probability of a default, coded as 1
test["pd12"] = model.predict_proba(test[features])[:, 1]
assert train.loan_id.is_unique and test.loan_id.is_unique
assert test.pd12.between(0, 1).all()
test.to_csv(out / "loan_default_scores.csv", index=False)
pd.DataFrame({"term": ["intercept"] + features,
              "coefficient": np.r_[model.intercept_, model.coef_[0]]}).to_csv(out / "logistic_coefficients.csv", index=False)

actual, score = test.default12, test.pd12
# AUC measures ranking. The groups below check the estimated probabilities
auc = roc_auc_score(actual, score)
# KS is the widest gap between the true and false positive rates
fpr, tpr, thresholds = roc_curve(actual, score)
# Use a 12% cutoff for the initial review list
tn, fp, fn, tp = confusion_matrix(actual, score >= .12).ravel()
summary = pd.DataFrame([dict(n=len(test), defaults=actual.sum(), predicted=score.mean(),
                            observed=actual.mean(), auc=auc, gini=2*auc-1, ks=max(tpr-fpr),
                            brier=brier_score_loss(actual, score), tn=tn, fp=fp, fn=fn, tp=tp)])
assert tn + fp + fn + tp == len(test)
# Group loans from lowest to highest predicted risk
test["band"] = pd.qcut(score, 5, labels=False) + 1
bands = test.groupby("band").agg(loans=("loan_id","size"), predicted=("pd12","mean"),
                                 observed=("default12","mean"))
bands.to_csv(out / "calibration_by_risk_group.csv")
plt.plot(bands.index, bands.predicted * 100, "o-", label="Predicted")
plt.plot(bands.index, bands.observed * 100, "o-", label="Observed")
plt.xticks(bands.index)
plt.ylabel("12 month default rate (%)")
plt.xlabel("Risk group from lowest to highest")
plt.legend(frameon=False)
plt.tight_layout()
plt.savefig(out / "predicted_vs_observed_defaults.png", dpi=180)
plt.close()
print(summary.round(5).to_string(index=False))
summary.to_csv(out / "default_model_metrics.csv", index=False)

# These are alternative review volumes on the same loans, not optimized lending rules
rows = []
for cutoff in [.05, .08, .10, .12, .15, .20]:
    tn, fp, fn, tp = confusion_matrix(actual, score >= cutoff).ravel()
    assert tp + fn == actual.sum()
    rows.append([cutoff, tp + fp, tp, fp, fn, tp/(tp + fp), tp/(tp + fn)])
pd.DataFrame(rows, columns="cutoff reviews caught false_flags missed precision recall".split()).to_csv(
    out / "review_thresholds.csv", index=False)
# Compare the model with assigning the same training default rate to everyone
baseline = train.default12.mean()
# Smaller squared errors mean the probabilities are closer to the outcomes
brier = ((score - actual)**2).mean()
constant = ((baseline - actual)**2).mean()
pd.DataFrame([dict(train_rate=baseline, constant=constant, model=brier,
                   improvement=1-brier/constant)]).to_csv(out / "constant_pd_comparison.csv", index=False)
