import numpy as np
import pandas as pd
from pathlib import Path
root=Path(__file__).resolve().parent
rng=np.random.default_rng(774)
# This small sample lets me check the code without sharing the original SPX data
n = 2400
dates = np.repeat(pd.bdate_range("2024-01-02",periods=120).strftime("%Y%m%d"),20)
r = np.repeat(rng.normal(0,.01,120),20)
t = rng.uniform(.08,1,n)
d = rng.uniform(.1,.9,n)
y = (-.6 + .3*d) * r / np.sqrt(t) + rng.normal(0,.006,n)
pd.DataFrame({"Date":dates, "SPX Return":r, "Time to Maturity in Year":t,
              "Delta":d, "Implied Volatility Change":y}).to_csv(root/"simulated_spx_calls.csv",index=False)
