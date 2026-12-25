"""Divya Pradip Patil | Auto ABS"""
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

pool = 10_000_000
senior_share = .90
term = 36
loan_rate = .085 / 12
note_rates = np.array([.045, .065]) / 12
discount_rates = np.array([.05, .09]) / 12

def waterfall(cpr, cdr, recovery):
    balance = pool
    notes = pool * np.array([senior_share, 1 - senior_share])
    result = []
    for month in range(1, term + 1):
        # Convert annual CDR to a monthly default fraction before interest
        default = balance * (1 - (1 - cdr)**(1 / 12))
        performing = balance - default
        remaining = term - month + 1
        # The surviving loans still have the original remaining term
        payment = performing * loan_rate / (1 - (1 + loan_rate)**(-remaining))
        scheduled = min(performing, payment - performing * loan_rate)
        prepay = (performing - scheduled) * (1 - (1 - cpr)**(1 / 12))
        closing = max(0, performing - scheduled - prepay)
        principal = scheduled + prepay + default * recovery
        loss = default * (1 - recovery)

        # Apply the tranche waterfall with losses to B first and principal to A first
        loss_b = min(notes[1], loss)
        losses = np.array([loss - loss_b, loss_b])
        paid_a = min(notes[0] - losses[0], principal)
        paid = np.array([paid_a, principal - paid_a])
        due = notes * note_rates
        available = max(0, performing * loan_rate - balance * .005 / 12)
        interest_a = min(due[0], available)
        interest = np.array([interest_a, min(due[1], available - interest_a)])
        # Excess spread is released and unpaid interest is not carried forward
        # Discount each class at its own rate
        pv = (paid + interest) / (1 + discount_rates)**month
        notes = np.maximum(0, notes - paid - losses)
        assert np.all(notes >= 0) and np.all(paid >= -1e-7)
        excess = available - interest.sum()
        assert excess >= -1e-7
        assert abs(principal + available - paid.sum() - interest.sum() - excess) < .001
        assert abs(notes.sum() - closing) < .001
        assert abs(balance - closing - principal - loss) < .001
        result.append([month, balance, default, scheduled, prepay, principal, loss,
                       *paid, *losses, *interest, *(due-interest), *notes, *pv])
        balance = closing
    assert balance < .001
    names = "month opening default scheduled prepay principal loss paid_A paid_B loss_A loss_B int_A int_B short_A short_B end_A end_B pv_A pv_B"
    return pd.DataFrame(result, columns=names.split())

rows = []
for case in pd.read_csv(folder / "loan_pool_assumptions.csv").itertuples():
    table = waterfall(case.cpr, case.cdr, case.recovery)
    table.to_csv(out / (case.name + ".csv"), index=False)
    for note in ["A", "B"]:
        principal = table["paid_" + note]
        # Calculate weighted average life (WAL) from principal actually returned
        life = (table.month * principal).sum() / (12 * principal.sum()) if principal.sum() > .005 else np.nan
        rows.append([case.name, note, principal.sum(), table["loss_" + note].sum(),
                     table["short_" + note].sum(), life, table["pv_" + note].sum()])
summary = pd.DataFrame(rows, columns="case note paid loss shortfall life value".split())
assert waterfall(0, 0, 0).loss.sum() == 0
for name in ["Base", "Fast", "Combined"]:
    t = pd.read_csv(out / (name + ".csv"))
    plt.plot(t.month, t.end_A / 1e6, label=name)
plt.ylabel("Class A outstanding ($ millions)")
plt.xlabel("Month")
plt.legend(frameon=False)
plt.tight_layout()
plt.savefig(out / "senior_balance_by_scenario.png", dpi=180)
plt.close()
print(summary.round(5).to_string(index=False))
summary.to_csv(out / "tranche_scenario_results.csv", index=False)

# Find the default rate that first uses up the junior protection
limits = []
for recovery in [.20, .35, .45, .55, .65]:
    low, high = 0., .99
    for _ in range(28):
        mid = (low + high) / 2
        if waterfall(.10, mid, recovery).loss_A.sum() > .005:
            high = mid
        else:
            low = mid
    # Check the senior loss one basis point either side of the cutoff
    before = waterfall(.10, low - .0001, recovery).loss_A.sum()
    after = waterfall(.10, high + .0001, recovery).loss_A.sum()
    assert before < .01 < after
    limits.append([recovery, high, before, after])
pd.DataFrame(limits, columns=["recovery", "cdr", "below", "above"]).to_csv(
    out / "senior_loss_threshold.csv", index=False)
