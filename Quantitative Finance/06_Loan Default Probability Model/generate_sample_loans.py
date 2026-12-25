import numpy as np
import pandas as pd
from pathlib import Path
root=Path(__file__).resolve().parent
rng=np.random.default_rng(774)
# The last cohort has a higher underlying default rate to test calibration
n = 6000
year = np.repeat([2021, 2022, 2024], 2000)
dti = rng.uniform(.1, .65, n).round(3)
util = rng.beta(2, 3, n).round(3)
late = rng.poisson(.45, n)
history = rng.integers(1, 21, n)
log_odds = -4.7 + 3*dti + 2*util + .7*late - .045*history + .38*(year == 2024)
default = rng.binomial(1, 1/(1+np.exp(-log_odds)))
pd.DataFrame(dict(loan_id=np.arange(1,n+1), year=year, dti=dti, utilization=util,
                  late_count=late, years_on_file=history, followup_months=12,
                  default12=default)).to_csv(root/"sample_loan_records.csv",index=False)
