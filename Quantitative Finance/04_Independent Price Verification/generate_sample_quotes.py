import numpy as np
import pandas as pd
from pathlib import Path
root=Path(__file__).resolve().parent
rng=np.random.default_rng(774)
# Each price is per $100 face unless the vendor indicates otherwise
vendors = ["North","East","West"]
positions, quotes = [], []
for i in range(1,61):
    code = f"ABS{i:03}"
    price = rng.uniform(85, 105)
    desk = round(price + rng.normal(0,.11) + (i % 6 == 0)*.77, 3)
    face = int(rng.choice([250000,500000,1200000,2000000]))
    positions.append([code, face if i%4 else -face, desk, .5])
    for j, vendor in enumerate(vendors):
        if i%11 == 0 and j != 0:
            continue
        stamp = "2025-06-30 15:00"
        value = round(price + rng.normal(0,.09), 3)
        units = "per100"
        if i%7 == 0 and j == 0:
            stamp = "2025-06-27 15:00"
        if i%8 == 0 and j == 1:
            units = "per1"
            value /= 100
        if i%10 == 0 and j == 2:
            value += 1.2
        quotes.append([code, vendor, stamp, value, units])
        if i%9 == 0 and j == 2:
            quotes.append([code, vendor, stamp, value+.01, units])
        if j == 0:
            quotes.append([code, vendor, "2025-06-30 16:30", value+.5, units])
pd.DataFrame(positions, columns=["security","face","desk","limit_points"]).to_csv(root/"positions.csv", index=False)
pd.DataFrame(quotes, columns=["security","vendor","quote_time","price","units"]).to_csv(root/"quotes.csv", index=False)
pd.DataFrame({"vendor":vendors}).to_csv(root/"vendors.csv", index=False)
