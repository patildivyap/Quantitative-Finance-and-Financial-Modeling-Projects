"""Divya Pradip Patil | Fuel Hedge"""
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

changes = pd.read_csv(folder / "fuel_price_changes.csv", parse_dates=["date"]).set_index("date")
assert len(changes) == 50 and changes.index.is_monotonic_increasing and changes.index.is_unique
assert changes.notna().all().all()
# Set aside 2019 before estimating either hedge
early = changes.iloc[:-12]
later = changes.iloc[-12:]
gallons = 2_200_000_000 * .5 / 12
size = 42_000

def ratio(data, proxy):
    # Minimum variance hedge ratio uses changes in dollars per gallon
    slope = data.jet.cov(data[proxy]) / data[proxy].var()
    check = np.polyfit(data[proxy], data.jet, 1)[0]
    assert np.isclose(check, slope)
    return slope

def reduction(data, proxy, h):
    # A gain on long futures offsets a higher purchase cost
    residual = data.jet - h * data[proxy]
    return 1 - residual.var() / data.jet.var()

monthly = later[["jet"]].copy()
rows = []
for proxy in ["heat", "crude"]:
    full = ratio(changes, proxy)
    h = ratio(early, proxy)
    contracts = round(h * gallons / size)
    # Whole contracts slightly change the hedge ratio
    effective = contracts * size / gallons
    monthly[proxy] = later.jet - effective * later[proxy]
    saved = reduction(later, proxy, effective)
    assert np.isclose(reduction(changes, proxy, full), changes.jet.corr(changes[proxy])**2)
    rows.append([proxy, full, reduction(changes, proxy, full), h, contracts,
                 effective, saved, reduction(later, proxy, 1.0)])
summary = pd.DataFrame(rows, columns="proxy full_ratio full_reduction fit_ratio contracts actual_ratio later_reduction one_for_one".split())
monthly.to_csv(out / "hedged_cost_changes.csv")
monthly.columns = ["No hedge", "Heating oil", "Crude"]
monthly.plot(ax=plt.gca(), marker="o", ms=3)
plt.axhline(0, color="grey", lw=.6)
plt.ylabel("Cost change ($ per gallon)")
plt.xlabel("2019 delivery month")
plt.tight_layout()
plt.savefig(out / "monthly_fuel_cost_changes.png", dpi=180)
plt.close()
print(summary.round(5).to_string(index=False))
summary.to_csv(out / "hedge_effectiveness.csv", index=False)
