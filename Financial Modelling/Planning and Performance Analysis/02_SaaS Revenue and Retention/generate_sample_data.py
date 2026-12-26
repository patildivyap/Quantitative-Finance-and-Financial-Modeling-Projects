# Author and portfolio owner - Divya Pradip Patil
"""Generate the fictional customer, contract, ledger and budget CSV files."""
from pathlib import Path
import csv
import random
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
SEGMENTS = ('Small business', 'Mid-market', 'Enterprise')
MONTHS = [f'{2024 + i // 12}-{1 + i % 12:02d}-01' for i in range(36)]


def write(folder, name, fields, rows):
    with (folder / name).open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(fields.split())
        writer.writerows(rows)


def simulate(folder=ROOT / 'data', seed=31028):
    rng = random.Random(seed)
    folder.mkdir(parents=True, exist_ok=True)
    accounts, snapshots, ledger, plan = [], [], [], []
    # Store a hidden usage tendency for the simulated customers
    # The forecasting model only sees the actual usage snapshots
    states = {}
    renewal_book = defaultdict(int)

    # Create a customer with a starting subscription and annual renewal month
    def add(i, seg, opening=False):
        key = f'PW-{len(accounts)+1:05d}'
        start = -rng.randint(1, 35) if opening else i
        rate = round(rng.lognormvariate(0, .36) * [395, 1690, 5520][seg] / 5) * 5
        adopted = rng.betavariate(4.5, 2.3)
        states[key] = [seg, rate, adopted, start]
        start_date = f'{2024 + start//12}-{start%12+1:02d}-01'
        accounts.append([key, SEGMENTS[seg], start_date, start % 12 + 1])

    # Starting customers before January 2024
    for segment, count in enumerate([295, 145, 58]):
        for _ in range(count):
            add(0, segment, True)
    # Generate 33 months of new subscriptions, renewals and monthly usage
    for i, date in enumerate(MONTHS[:33]):
        wins = [14, 6, 2] if i < 24 else [12, 5, 2]
        for segment, expected in enumerate(wins):
            n = max(0, round(rng.gauss(expected, [.2*expected, 1.3, .7][segment])))
            if segment == 1 and i >= 28:
                n = max(0, n-2)
            for _ in range(n):
                add(i, segment)
        run_rate = [0]*3
        for key, (seg, mrr, health, start) in states.items():
            if mrr:
                # On the annual renewal date, simulate cancellation or a price change
                if i > start and (i-start) % 12 == 0:
                    risk = [.18, .11, .055][seg] * (2.5 if health<.5 else 1.05 if health<.75 else .34)
                    if i>=24 and seg==1:
                        risk *= 1.65
                    if rng.random() < risk:
                        mrr = 0
                    elif health < .51:
                        mrr = round(mrr*rng.uniform(.68,.97))
                    elif health > .71:
                        mrr = round(mrr*rng.uniform(1.06,1.33))
                    else:
                        mrr = round(mrr*rng.uniform(.97,1.14))
                if mrr:
                    health = min(.99, max(.08, .94*health+.06*[.65,.69,.77][seg]+rng.gauss(0,.048)))
                    if seg==1 and 19<=i<=28:
                        health = max(.09, health-.019)
            adoption = max(0,min(100,round(100*health+rng.gauss(0,3)))) if mrr else 0
            states[key] = [seg, mrr, health, start]
            snapshots.append([date, key, mrr, adoption])
            run_rate[seg]+=mrr
            if i==23 and mrr:
                renewal_book[seg, start%12]+=mrr
        for s, amount in enumerate(run_rate):
            # 4090 is a credit that reduces revenue and 4200 is a one-time service
            credit = -round(amount*rng.uniform(.001,.004))-(18500 if i==31 and s==1 else 0)
            services = round(rng.uniform(3500,16000)*(1+.5*s))
            for account, dollars in [('4000',amount),('4090',credit),('4200',services)]:
                ledger.append([date,SEGMENTS[s],account,dollars])
    # Start the 2026 budget with December 2025 MRR and planned new sales and renewals
    for s,segment in enumerate(SEGMENTS):
        opening=sum(renewal_book[s,m] for m in range(12))
        for m in range(12):
            due=renewal_book[s,m]
            new=round([6000,11000,12300][s]*[.85,.88,1.2,.95,1,1.14,.86,.95,1.12,1,1.03,1.32][m])
            expand=round(due*[.08,.10,.12][s])
            down=round(due*[.023,.017,.012][s])
            churn=round(due*[.15,.085,.046][s])
            end=opening+new+expand-down-churn
            plan.append([MONTHS[24+m],segment,opening,new,expand,down,churn,end])
            opening=end
    write(folder,'customers.csv','customer_id segment start_date renewal_month',accounts)
    write(folder,'contracts.csv','month customer_id mrr utilization_pct',snapshots)
    write(folder,'ledger.csv','month segment gl_account amount',ledger)
    write(folder,'budget.csv','month segment opening new expansion contraction churn ending',plan)


if __name__=='__main__':
    simulate()
