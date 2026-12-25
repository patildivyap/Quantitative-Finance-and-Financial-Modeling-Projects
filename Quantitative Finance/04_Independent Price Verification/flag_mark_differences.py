"""Divya Pradip Patil | Price Review"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sqlite3

folder = Path(__file__).resolve().parent
out = folder / "results"
out.mkdir(exist_ok=True)
plt.rcParams.update({"figure.figsize": (8, 3.45), "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.prop_cycle": plt.cycler(color=["#22516b", "#b4592c", "#46856e", "#876795"])})

with sqlite3.connect(":memory:") as db:
    for name in ["positions", "quotes", "vendors"]:
        frame = pd.read_csv(folder / (name + ".csv"))
        frame.to_sql(name, db, index=False)
    checks = pd.read_sql_query((folder / "screen_vendor_quotes.sql").read_text(), db)

checks.to_csv(out / "quote_checks.csv", index=False)
assert not checks.duplicated(["security", "vendor"]).any()
assert len(checks) == checks.security.nunique() * checks.vendor.nunique()
rows = []
for security, group in checks.groupby("security"):
    item = group.iloc[0]
    # Exclude a vendor when its latest timestamp has duplicate quotes
    prices = group.loc[group.status == "Usable", "price"]
    # Require two usable prices for the independent price verification (IPV) reference
    if len(prices) < 2:
        reference, gap, impact, decision = np.nan, np.nan, np.nan, "Get quotes"
    else:
        # With two quotes the median is their midpoint
        reference = prices.median()
        gap = item.desk - reference
        # Prices are points per $100 face. The sign changes for a short
        impact = item.face * gap / 100
        if prices.max() - prices.min() > .75:
            decision = "Wide range"
        elif round(abs(gap), 8) > item.limit_points or round(abs(impact), 2) > 5000:
            decision = "Review mark"
        else:
            decision = "Within limits"
    rows.append([security, item.face, item.desk, item.limit_points, len(prices),
                 reference, gap, impact, decision])

review = pd.DataFrame(rows, columns="security face desk tolerance sources median gap impact decision".split())
review.to_csv(out / "positions_reviewed.csv", index=False)
summary = review.groupby("decision").size().reset_index(name="positions")
assert summary.positions.sum() == len(review)
assert review.loc[review.sources < 2, "impact"].isna().all()
# Only the marks that passed the quote checks go into this chart
ranked = review[review.decision == "Review mark"].copy()
ranked = ranked.sort_values("impact", key=abs).tail(6)
plt.barh(ranked.security, ranked.impact)
plt.axvline(0, color="black", lw=.7)
plt.xlabel("Desk value less reference value (USD)")
plt.tight_layout()
plt.savefig(out / "largest_mark_differences.png", dpi=180)
plt.close()
print(summary.round(5).to_string(index=False))
summary.to_csv(out / "positions_by_decision.csv", index=False)

# Vary the dollar limit without changing the price rule
usable = review[review.decision.isin(["Review mark", "Within limits"])].copy()
price_flag = usable.gap.abs().round(8) > usable.tolerance
rows = []
for limit in [2500, 5000, 10000, 15000]:
    dollar_flag = usable.impact.abs().round(2) > limit
    flagged = usable[price_flag | dollar_flag]
    if limit == 5000:
        assert set(flagged.security) == set(review.loc[review.decision == "Review mark", "security"])
    rows.append([limit, len(usable), len(flagged), (price_flag & ~dollar_flag).sum(),
                 (~price_flag & dollar_flag).sum(), (price_flag & dollar_flag).sum(),
                 flagged.impact.abs().sum(), flagged.impact.sum()])
pd.DataFrame(rows, columns="limit eligible flagged price_only amount_only both gross signed".split()).to_csv(
    out / "tolerance_sensitivity.csv", index=False)
