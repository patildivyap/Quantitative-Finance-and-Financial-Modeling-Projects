# SPY trading volume forecasts

Can a small neural network improve on a rolling average? On 502 later sessions it did, though linear regression had the smallest average miss.

[Word report](Can%20a%20Neural%20Network%20Improve%20Volume%20Forecasts.docx) · [Excel workbook](Volume%20Forecasts%20and%20Training%20Errors.xlsx) · [Python analysis](forecast_spy_volume.py) · [Test errors by activity level](results/volume_errors_by_activity.csv)

For next session time series forecasting I compared a moving average baseline with linear regression and a small PyTorch feedforward neural network. I used five lagged features, a chronological split, training only standardization and early stopping. Average absolute errors were 16.07 million shares for the moving average, 15.23 million for regression and 15.38 million for the network.

[SPY daily history](https://finance.yahoo.com/quote/SPY/history/) from 2016 through 2025. The [prepared data](lagged_volume_features.csv) contain the forecast date, prior inputs and actual volume in millions.

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python forecast_spy_volume.py
```

The [training record](results/epoch_errors.csv) shows why I used epoch 3. The optional command `python build_volume_features.py daily.csv` replaces lagged_volume_features.csv using a local file with Date, High, Low, Close and Volume for the same 2,514 sessions.
