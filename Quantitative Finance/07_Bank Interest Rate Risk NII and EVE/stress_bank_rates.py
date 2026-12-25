"""Divya Pradip Patil | Bank Rates"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

folder = Path(__file__).resolve().parent
out = folder / "results"
out.mkdir(exist_ok=True)
plt.rcParams.update({"figure.figsize": (8, 3.45), "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.prop_cycle": plt.cycler(color=["#22516b", "#b4592c", "#46856e", "#876795"])})

book = pd.read_csv(folder / "bank_positions.csv")
assert set(book.side) == {"Asset", "Funding"}
rows = []
detail = []
for bp in [-200, -100, 0, 100, 200]:
    shift = bp / 10000
    nii = eve = 0
    for line in book.itertuples():
        sign = 1 if line.side == "Asset" else -1
        # Apply repricing gaps to first year NII under each IRRBB rate shock
        months = np.arange(1, line.term + 1)
        # Beta tells me how much of the rate change passes through once the position resets
        coupon = line.rate + (months > line.reset) * line.beta * shift
        interest = line.balance * coupon / 12
        income = interest[:12].sum()
        # Income excludes principal, but present value includes repayment at maturity
        cash = interest.copy()
        cash[-1] += line.balance
        # Each instrument starts at par. Discount margins stay unchanged
        # Use the same discount rate for all payments on this position
        value = sum(cash / (1 + (line.rate + shift) / 12)**months)
        eve += sign * value
        nii += sign * income
        detail.append([bp, line.product, sign * income, sign * value])
    rows.append([bp, nii, eve])
summary = pd.DataFrame(rows, columns=["bp", "nii", "eve"])
summary["change_nii"] = summary.nii - summary.nii.iloc[2]
summary["change_eve"] = summary.eve - summary.eve.iloc[2]
# At the original rates each position should be worth its balance
gap = book.balance.where(book.side == "Asset", -book.balance).sum()
assert abs(gap - summary.eve.iloc[2]) < .01
pd.DataFrame(detail, columns=["bp", "product", "income", "pv"]).to_csv(out / "cash_flow_values_by_product.csv", index=False)
plt.bar(summary.bp - 18, summary.change_nii / 1000, width=36, label="One year NII")
plt.bar(summary.bp + 18, summary.change_eve / 1000, width=36, label="EVE")
plt.xlabel("Parallel rate change (basis points)")
plt.ylabel("Change ($ thousands)")
plt.xticks(summary.bp)
plt.legend(frameon=False)
plt.tight_layout()
plt.savefig(out / "income_vs_value_changes.png", dpi=180)
plt.close()
print(summary.round(5).to_string(index=False))
summary.to_csv(out / "nii_and_eve_scenarios.csv", index=False)

# Check how much of a 100 bp increase the bank can pass on to depositors
deposits = book.loc[book["product"] == "Retail deposits"].iloc[0]
loans = book.loc[book["product"] == "Floating loans"].iloc[0]
extra_income = loans.balance * .01 * loans.beta * (12-loans.reset)/12
full_cost = deposits.balance * .01 * (12-deposits.reset)/12
break_even = extra_income / full_cost
rows = []
for beta in sorted([0, .15, .30, .45, break_even, .60, .75, 1.]):
    rows.append([beta, extra_income, full_cost*beta, extra_income-full_cost*beta])
sensitivity = pd.DataFrame(rows, columns=["beta", "loan_income", "deposit_cost", "change"])
assert np.isclose(sensitivity.loc[sensitivity.beta == .3, "change"].iloc[0], summary.change_nii.iloc[3])
sensitivity.to_csv(out / "deposit_pass_through.csv", index=False)
