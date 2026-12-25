# SPX implied volatility changes

**Two datasets are used here.** The default script runs on 2,400 simulated rows. The report and workbook use 125,700 historical SPX observations. Their numbers will differ.

[Word report](Explaining%20Changes%20in%20SPX%20Implied%20Volatility.docx) · [Excel workbook](Model%20Errors%20by%20Maturity%20and%20Delta.xlsx) · [Python analysis](compare_iv_models.py) · [Sample results by maturity and delta](results/model_errors_by_group.csv)

I used a chronological train, validation and test split for this supervised learning comparison to compare a no change baseline, linear regression and a shallow decision tree. I kept whole dates together to reduce data leakage. On the historical evaluation dates, regression and the tree had mean absolute errors of 0.535 and 0.537 volatility points. Same day returns make this a conditional estimate.

The private observations are excluded. [Historical aggregates](spx_results/model_error_comparison.csv) and [sample results](results/model_error_comparison.csv) are separate.

## Run locally

From this folder with Python 3.12

```bash
python -m pip install -r requirements.txt
python compare_iv_models.py
```

With access to the original data, run `python compare_iv_models.py "path/to/Implied_Volatility_Data_vFinal.csv"` to update only spx_results. The headers match [simulated_spx_calls.csv](simulated_spx_calls.csv). Use YYYYMMDD dates. The example dates are synthetic. Running `generate_sample_calls.py` separately replaces the simulated inputs.
