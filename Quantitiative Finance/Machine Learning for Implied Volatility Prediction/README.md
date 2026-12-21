# Machine Learning for Implied Volatility Prediction

This project evaluates two feedforward neural networks for predicting changes in the implied volatility (IV) of S&P 500 (SPX) call options. It combines financial theory, feature engineering and PyTorch to investigate whether nonlinear relationships improve prediction relative to a linear regression benchmark.

The analysis compares engineered financial features against a combination of engineered and raw market inputs, evaluates nine neural network configurations, and examines prediction errors across option maturities and delta ranges.

## Project Files

| File | Description |
|---|---|
| [Model 1 - Implied Volatility Prediction - Engineered Financial Features.ipynb](Model%201%20-%20Implied%20Volatility%20Prediction%20-%20Engineered%20Financial%20Features.ipynb) | Neural network using three theory-based features; includes preprocessing, four training configurations, benchmark evaluation and financial error analysis. |
| [Model 2 - Implied Volatility Prediction - Engineered and Raw Features.ipynb](Model%202%20-%20Implied%20Volatility%20Prediction%20-%20Engineered%20and%20Raw%20Features.ipynb) | Neural network combining three engineered features and three raw inputs; includes five configurations and comparative performance analysis. |
| [Machine Learning for Implied Volatility Prediction.docx](Machine%20Learning%20for%20Implied%20Volatility%20Prediction.docx) | Detailed technical report covering feature construction, architecture, optimization, results, learning curves and model limitations. |

## Data and Feature Engineering

The historical dataset contains 125,700 SPX call-option observations from June 30, 2014 through June 26, 2019.

| Variable | Description |
|---|---|
| SPX return | Change in the underlying index, expressed as a return |
| Time to maturity | Remaining option maturity in years |
| Delta | Sensitivity of the call price to the underlying index; used as a measure of moneyness |
| Implied volatility change | Prediction target, expressed in decimal volatility units |
| Date | Observation date |

The engineered features follow the financial relationship described in Hull and White (2017):

- **x₁ = R / √τ** — underlying return adjusted for remaining maturity.
- **x₂ = x₁ × Δ** — interaction between the maturity-adjusted return and delta.
- **x₃ = x₂ × Δ** — quadratic delta interaction.

Here, R is the SPX return, τ is time to maturity and Δ is option delta.

The benchmark linear regression uses the three standardized engineered features without an intercept. Model 1 learns nonlinear relationships from these same features. Model 2 retains the raw return, maturity and delta alongside the engineered inputs, allowing the network to distinguish observations that may otherwise share identical engineered values.

Because the engineered variables are derived from the raw inputs, they do not introduce independent market information.

## Methodology

1. **Data validation:** Check for missing values, duplicate observations, finite numerical inputs, positive maturities and valid call deltas.
2. **Data partition:** Apply the same fixed random seed of 100 and 60/20/20 split to both models: 75,420 training, 25,140 validation and 25,140 test observations.
3. **Preprocessing:** Standardize features using statistics estimated exclusively from the training subset.
4. **Benchmark:** Fit a linear regression model on the engineered features.
5. **Neural network training:** Test candidate architectures using Tanh and GELU activations, different hidden-layer configurations, learning rates, batch sizes and dropout.
6. **Optimization:** Use Adam and mean squared error (MSE), with learning-rate reductions and early stopping based on validation performance.
7. **Model selection:** Retain the checkpoint with the lowest validation MSE rather than selecting on the test set.
8. **Evaluation:** Compare MSE, root mean squared error (RMSE), relative gain, training histories and performance across maturity and delta intervals.

## Selected Model Specifications

| Specification | Model 1 | Model 2 |
|---|---:|---:|
| Input features | 3 engineered | 3 engineered + 3 raw |
| Hidden layers | 2 | 4 |
| Neurons per hidden layer | 48 | 48 |
| Activation function | Tanh | GELU |
| Output units | 1 | 1 |
| Initial learning rate | 0.0015 | 0.0007 |
| Batch size | 1,024 | 1,024 |
| Dropout | 2% | 0% |
| Trainable parameters | 2,593 | 7,441 |
| Candidate configurations tested | 4 | 5 |
| Best validation epoch | 3,347 | 492 |
| Completed epochs for selected trial | 3,847 | 992 |

Both models use a maximum of 10,000 epochs, learning-rate scheduler patience of 150 and early-stopping patience of 500. A linear output layer accommodates positive and negative implied volatility changes.

## Performance Comparison

| Metric | Model 1 | Model 2 |
|---|---:|---:|
| Training MSE | 0.000071353978 | 0.000063554413 |
| Validation MSE | 0.000074305295 | 0.000066969587 |
| Linear regression test MSE | 0.000074231675 | 0.000074231675 |
| Neural network test MSE | 0.000068463327 | **0.000063718086** |
| MSE reduction vs. linear regression | 7.7707% | **14.1632%** |
| Test RMSE (volatility basis points) | 82.74 | 79.82 |

Relative gain is calculated as:

**Gain = 1 − (neural network test MSE / linear regression test MSE)**

A positive gain indicates improved prediction relative to the benchmark. It does not represent investment returns or hedging profits.

### Performance Across Option Maturities

| Maturity | Test observations | Model 1 gain | Model 2 gain |
|---|---:|---:|---:|
| Up to 3 months | 10,037 | 10.6588% | 16.6937% |
| 3–12 months | 9,347 | 4.4627% | 12.4768% |
| Over 1 year | 5,756 | −3.4258% | 1.5424% |

### Performance Across Delta Ranges

| Call delta | Test observations | Model 1 gain | Model 2 gain |
|---|---:|---:|---:|
| Low (Δ ≤ 0.3) | 4,798 | 14.0562% | 21.9486% |
| Middle (0.3 < Δ ≤ 0.7) | 7,442 | 3.1492% | 5.4271% |
| High (Δ > 0.7) | 12,900 | 8.0176% | 14.8444% |

## Key Findings

- Model 2 achieves approximately 6.93% lower test MSE than Model 1 and improves on linear regression across every examined maturity and delta interval.
- The addition of raw inputs is useful in the matched-configuration comparison: Model 2 Trial E achieves approximately 7.55% lower validation MSE than Model 1 Trial D, although the number of input-layer weights differs.
- Model 1 underperforms the regression benchmark for options with maturity exceeding one year, while Model 2 retains a positive gain in this interval.
- Low-delta options show the largest percentage MSE reduction, whereas high-delta options exhibit the largest absolute MSE. Relative gains and absolute error levels provide complementary information.
- The recorded raw-input neural network reference has a gain of approximately 14.18%. Model 2 approaches but does not outperform that reference. More engineered features and parameters do not necessarily lead to better predictions.
- The learning curves illustrate why the minimum-validation-error checkpoint is retained, particularly when training loss continues to decrease while validation loss rises.

## Tools and Technologies

- Python
- PyTorch — neural network implementation, training and checkpoint management
- NumPy and pandas — numerical calculations and data preparation
- scikit-learn — standardization, data partitioning, linear regression and MSE evaluation
- Matplotlib — learning curves and performance visualization
- Jupyter Notebook / Google Colab — notebook execution
- python-docx (optional) — automated Word comparison report generation

## Running the Notebooks

The notebooks include saved training results and plots for review without retraining. Reproducing the models requires the original historical input dataset, **Implied_Volatility_Data_vFinal.csv**, which is not included among the three project files listed above.

1. Install the required packages for local execution:

   ```bash
   pip install numpy pandas matplotlib scikit-learn torch jupyter python-docx
   ```

2. For local Jupyter execution, place the input CSV in the notebooks' working directory. For Google Colab, mount Google Drive and place the CSV in the configured data folder:

   ```text
   MyDrive/Colab Notebooks/ML Application/
   ```

3. Open and run Model 1, then Model 2, from top to bottom. Use the same dataset and base directory for both notebooks.

4. The implementations save model weights, training histories, feature-scaling parameters and evaluation summaries in a common Results directory. The cross-model comparison is generated once both model summaries are available.

The original training configurations are preserved. Retraining may take considerable time, and exact results can vary across CPU/GPU environments, software versions and random-number implementations. The original runs used a CPU for Model 1 and a Tesla T4 GPU for Model 2.

## Limitations

The evaluation uses a random row-level split, so observations from the same trading date may occur in training, validation and test subsets. The test split was also examined during earlier runs. Results therefore describe historical predictive performance under the specified split, rather than demonstrating generalization to unseen future trading dates.

The selected architectures differ in depth, activation, dropout and input dimension, meaning their performance difference cannot be attributed exclusively to feature engineering. Training times are not directly comparable because the models used different hardware.

A chronological holdout or date-grouped validation, repeated random seeds, matched architectures and additional independent market periods would strengthen the evaluation. A lower IV-change prediction error alone does not establish better option valuation, hedging performance or trading profitability.

## Reference

Hull and White (2017), financial relationship following Equation (5), used as the basis for the maturity-adjusted return and delta-interaction features.
