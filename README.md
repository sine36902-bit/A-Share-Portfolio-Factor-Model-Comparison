# A-share Portfolio Asset Pricing — ICBC & NAURA

**從投資組合優化到多因子定價：以工商銀行與北方華創為例**

A reproducible course research project comparing CAPM, Fama–French three-factor (FF3F), Carhart four-factor (FF4F), and Fama–French five-factor (FF5F) models against a historical-mean forecast baseline. Markowitz supplies the fixed portfolio weights; it is not a separate return-prediction regression.

## Quick start / 一鍵復現

Tested on Python 3.13.5 with the versions in `requirements.txt`. Use Python 3.13 for closest environment matching. No network is needed after dependencies are installed and the two input files are present.

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analysis.py
```

Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe analysis.py
```

Run from the extracted project folder. `analysis.py` reads the two files under `data/` (see `data/README.md`) and creates `results/` automatically. Paths resolve relative to the script, not the shell. To use another directory: `python analysis.py --data-dir /path/to/data --output-dir /path/to/results`.

The plots default to Chinese when a supported CJK font is available, otherwise English. `python analysis.py --lang zh` forces Chinese and reports a missing-font error if needed; `--lang en` forces English. No font files are bundled. Install a CJK font on your own system if necessary. Figure layout and fonts can vary slightly across platforms; the plotted values, order and series match the report.

## Method / 研究設計

| Setting | Specification |
|---|---|
| Assets | ICBC (601398), NAURA (002371) |
| ICBC weights | Equal weight 0.50; minimum variance 0.9331; maximum utility (A=2) 0.4457 |
| Portfolio construction | Fixed weights restored monthly, no transaction costs; weights from earlier coursework |
| Returns | Last observed adjusted close per calendar month, simple monthly return |
| In-sample | 2014–2023, 115 observations |
| Out-of-sample | 2024–2025, 24 observations |
| Exclusions | 2014-01 (no previous month close); 2015-10 to 2016-01 (suspension/resumption) |
| OLS | Excess portfolio return on factors plus intercept; HC3 standard errors for initial fit |
| Factors | CAPM: MKT; FF3F: MKT, SMB, HML; FF4F: FF3F + UMD; FF5F: FF3F + RMW, CMA |
| Forecast | Expanding window through t−2; intercept set to zero for prediction, past mean factor premiums, latest eligible RF as proxy |
| Baseline | Historical arithmetic mean of portfolio returns, same window |
| Metrics | Adjusted R², monthly alpha, MAE, RMSE and relative MAE improvement |
| Sensitivity | Forward-fill month-end prices during suspension; separately shorten information lag to t−1 |

For each test month, no observed return or factor from month t enters its prediction. The original database's historical release vintages cannot be traced: this is a retrospective out-of-sample exercise, not a live point-in-time backtest. The historical price selection and weights are case-specific. The database uses shared SMB/HML series across model specifications. No significance test for MAE differences is performed.

Formulas (returns in decimal units):

- Regression: `R_p,t − RF_t = alpha + sum(beta_k * F_k,t) + epsilon_t`.
- Forecast: `RF_(t−2) + sum(beta_hat_k * historical_mean(F_k))`, with expected alpha = 0.
- MAE: `mean(abs(actual − forecast))`; multiply by 100 for percentage points in output.

## Outputs / 結果對照

| File under `results/` | Meaning |
|---|---|
| `figure_1_adjusted_r2.{png,pdf,svg}` | Paper Figure 1; adjusted R² × 100 |
| `figure_2_mae.{png,pdf,svg}` | Paper Figure 2; MAE in percentage points |
| `table_A1.csv` | Paper Appendix Table A1, long format, four decimals |
| `model_metrics.csv` | All 15 model/portfolio combinations; alpha, p-value, MAE, RMSE, mean predictions, relative improvement |
| `monthly_data.csv` | 139 matched months of stock/factor/portfolio returns (decimal) |
| `monthly_predictions.csv` | 360 forecasts; actual/pred/abs_err in decimal, sq_err in squared decimal units, n = historical observations |
| `factor_loadings.csv` | Regression coefficients, HC3 p-values; `const` beta in decimal units |
| `factor_period_means.csv` | Full 120/24-month factor means in percent, not restricted to valid stock months |
| `sensitivity_stale_prices.csv` | Forward-fill sensitivity results |
| `sensitivity_previous_month.csv` | t−1 lag sensitivity results |
| `paper_verification.csv` | Calculated vs. paper values |
| `verification.txt` | PASS checks |
| `run_metadata.json` | Python/package versions, input hashes, exclusions, sample sizes |

`improve_pct = 100 × (1 − model MAE / baseline MAE)`; negative values mean worse forecast error. In `model_metrics.csv`, alpha and mean returns are in percent, MAE/RMSE in percentage points, adjusted R² in decimal. Carhart 4F corresponds to FF4F in the report. Historical mean has no pricing-regression adjusted R² or alpha.

## Verification / 自動校驗

The reference file `expected/paper_table_A1.csv` is transcribed from the final report's appendix, solely for verification. It is **not** an input to fitting or plotting. The script fails explicitly if the 12 adjusted R² or 15 MAE values do not match to four decimals, or if the two reported FF5F alphas, p-values, relative MAE increases or main sensitivity rankings fail. It also checks sample counts and forecast rows. To reproduce the paper precisely, use the original input snapshot, not newly downloaded revised data. `run_metadata.json` lets readers check input identity.

## Sources and publication

- AKShare stock interface: https://akshare.akfamily.xyz/data/stock/stock.html
- Central University of Finance and Economics, China Asset Management Research Center: https://sf.cufe.edu.cn/kydt/kyjg/zgzcglyjzx/xzzq.htm (underlying CSMAR data)
- Markowitz (1952), https://doi.org/10.1111/j.1540-6261.1952.tb01525.x
- Sharpe (1964), https://doi.org/10.1111/j.1540-6261.1964.tb02865.x
- Fama & French (1993), https://doi.org/10.1016/0304-405X(93)90023-5
- Carhart (1997), https://doi.org/10.1111/j.1540-6261.1997.tb03808.x
- Fama & French (2015), https://doi.org/10.1016/j.jfineco.2014.10.010

For public GitHub, use the code-only release; do not publish third-party raw files or detailed transformed observations unless redistribution is permitted. The full local package is for reproduction with the supplied input files. Student IDs and the report cover are excluded from both archives. No license is imposed on third-party data. Select a code license yourself if you intend to grant reuse rights.
