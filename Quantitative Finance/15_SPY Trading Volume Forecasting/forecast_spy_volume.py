"""Divya Pradip Patil | Forecasting the next trading day's SPY volume"""
from pathlib import Path
from copy import deepcopy
import numpy as np
import pandas as pd
import torch
from torch import nn
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

folder = Path(__file__).resolve().parent
out = folder / "results"
out.mkdir(exist_ok=True)
torch.manual_seed(774)
torch.set_num_threads(1)

data = pd.read_csv(folder / "lagged_volume_features.csv", index_col="date", parse_dates=True)
assert data.index.is_unique and data.index.is_monotonic_increasing
assert data.notna().all().all()
features = ["volume", "avg5", "avg20", "abs_return", "range_pct"]

# Check that the latest volume input is from the previous session
assert np.allclose(data.volume.iloc[1:], data.actual.iloc[:-1])
for days in [5, 20]:
    prior = data.actual.shift(1).rolling(days).mean()
    assert np.allclose(prior.iloc[days:], data[f"avg{days}"].iloc[days:], atol=.0001)

train = data.loc[:"2022"]
valid = data.loc["2023"]
test = data.loc["2024":"2025"]
assert train.index.max() < valid.index.min() < test.index.min()

# Standardize using only training data to avoid leakage
scale = StandardScaler().fit(train[features])
mean = train.actual.mean()
sd = train.actual.std(ddof=0)

def inputs(frame):
    # Each row in this tensor holds the five inputs for one session
    return torch.tensor(scale.transform(frame[features]), dtype=torch.float32)

def target(frame):
    return torch.tensor(((frame.actual - mean) / sd).values, dtype=torch.float32)

x, y = inputs(train), target(train)
x_val, y_val = inputs(valid), target(valid)
regression = LinearRegression().fit(train[features], train.actual)

# Five inputs feed eight hidden units and the final layer returns one volume estimate
model = nn.Sequential(nn.Linear(5, 8), nn.ReLU(), nn.Linear(8, 1))
optimizer = torch.optim.Adam(model.parameters(), lr=.005)
loss = nn.MSELoss()
best = float("inf")
history = []

for epoch in range(1, 151):
    # Shuffle the training rows and update the weights in batches of 64
    for batch in torch.randperm(len(train)).split(64):
        # Clear the gradients from the last batch
        optimizer.zero_grad()
        prediction = model(x[batch]).flatten()
        error = loss(prediction, y[batch])
        # Work out how each weight affects the loss
        error.backward()
        # Adam uses those gradients to update the weights
        optimizer.step()

    # Use early stopping based on validation error without using the test dates
    with torch.no_grad():
        fit_error = loss(model(x).flatten(), y).item()
        val_error = loss(model(x_val).flatten(), y_val).item()
    history.append([epoch, sd*np.sqrt(fit_error), sd*np.sqrt(val_error)])
    if val_error < best:
        best = val_error
        best_epoch = epoch
        # Save a separate copy so later updates do not overwrite the best weights
        weights = deepcopy(model.state_dict())
    if epoch - best_epoch >= 12:
        break

model.load_state_dict(weights)
history = pd.DataFrame(history, columns=["epoch", "train_rmse", "validation_rmse"])
history.to_csv(out / "epoch_errors.csv", index=False)

# Convert the predictions back to millions of shares
model.eval()
forecast = test[["actual"]].copy()
forecast["average"] = test.avg20
forecast["linear"] = regression.predict(test[features])
with torch.no_grad():
    forecast["network"] = model(inputs(test)).flatten().numpy().astype(float)*sd + mean
assert (forecast > 0).all().all()

# Use the training period to set the busy day cutoff
cutoff = train.actual.quantile(.90)
forecast["busy"] = forecast.actual >= cutoff
forecast.to_csv(out / "daily_volume_forecasts.csv")
rows = []
for group, sample in [("All", forecast), ("Busy", forecast[forecast.busy]),
                      ("Other", forecast[~forecast.busy])]:
    for name in ["average", "linear", "network"]:
        # A negative error means the estimate was below actual volume
        diff = sample[name] - sample.actual
        mse = (diff**2).mean()
        rows.append([group, name, len(sample), diff.abs().mean(), mse, np.sqrt(mse), diff.mean()])
scores = pd.DataFrame(rows, columns="group model days mae mse rmse bias".split())
scores.to_csv(out / "volume_errors_by_activity.csv", index=False)
print("Best epoch", best_epoch, "Busy day cutoff", cutoff)
print(scores.round(3).to_string(index=False))

# Show one quarter so individual spikes are visible
last = forecast.loc["2025-10":]
fig, ax = plt.subplots(figsize=(8, 3.6))
for col, name, color in [("actual", "Actual", "#244B68"), ("linear", "Regression", "#438473"),
                         ("network", "Network", "#BE6529")]:
    ax.plot(last.index, last[col], label=name, lw=1.55, color=color)
ax.set_ylabel("Million shares")
ax.set_title("SPY trading volume, October to December 2025", loc="left")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, ncol=3, loc="upper left")
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(out / "quarterly_volume_forecasts.png", dpi=180)
plt.close(fig)
