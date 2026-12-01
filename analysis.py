# Run: python analysis.py [--data-dir data] [--output-dir results] [--lang auto]
# Input files are resolved relative to this script; outputs go to results/.
# Dependencies: pandas, numpy, openpyxl, statsmodels
import argparse
import json
import hashlib
import platform
import importlib.metadata as md
import pandas as pd
import numpy as np
import statsmodels.api as sm
from pathlib import Path
BASE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description="Reproduce the ICBC–NAURA portfolio report.")
parser.add_argument('--data-dir', type=Path, default=BASE / 'data')
parser.add_argument('--output-dir', type=Path, default=BASE / 'results')
parser.add_argument('--lang', choices=['auto','zh','en'], default='auto')
args = parser.parse_args()
DATA = args.data_dir.resolve()
OUT = args.output_dir.resolve()
OUT.mkdir(parents=True, exist_ok=True)
PRICE = DATA / 'A股历史行情_20140101_20251231_日线.xlsx'
FACTOR = DATA / 'fivefactor_monthly.csv'
for path in (PRICE, FACTOR):
    if not path.is_file():
        parser.error(f'Missing input: {path}. See README.md for data placement.')

xl = pd.ExcelFile(PRICE)
prices = []
for sheet in ["股票_601398_工商银行", "股票_002371_北方华创"]:
    a = pd.read_excel(xl, sheet_name=sheet)
    a["日期"] = pd.to_datetime(a["日期"])
    a = a.set_index("日期").sort_index()["收盘价（元）"]
    a = pd.to_numeric(a, errors='raise')
    if not a.index.is_unique or a.isna().any() or (a <= 0).any():
        raise ValueError(f'Invalid prices or duplicate dates: {sheet}')
    prices.append(a.groupby(a.index.to_period("M")).last())
m = pd.concat(prices, axis=1)
m.columns = ["ICBC", "NAURA"]
m = m.reindex(pd.period_range("2014-01", "2025-12", freq="M"))
f = pd.read_csv(FACTOR)
f["month"] = pd.PeriodIndex(f.trdmn.astype(str).str.strip().str.replace(r"^(\d{4})(\d{2})$", r"\1-\2", regex=True), freq="M")
f = f.set_index("month").sort_index()

cols=['mkt_rf', 'smb', 'hml', 'umd', 'rmw', 'cma', 'rf']
weights={'等权重': 0.5, '最小方差': 0.9331, '最大效用': 0.4457}
models={'CAPM': ['mkt_rf'], 'FF3F': ['mkt_rf', 'smb', 'hml'], 'Carhart 4F': ['mkt_rf', 'smb', 'hml', 'umd'], 'FF5F': ['mkt_rf', 'smb', 'hml', 'rmw', 'cma']}

def data(stale=False):
    r=(m.ffill() if stale else m).pct_change(fill_method=None)
    d=r.join(f[cols],how='inner').dropna()
    if not stale:
        # Preserve the published report's explicit exclusion policy.
        d = d.drop(pd.period_range('2015-10','2016-01',freq='M'), errors='ignore')
    for k,w in weights.items(): d[k]=w*d.ICBC+(1-w)*d.NAURA
    return d


def run(d,lag=2):
    train=d.loc[:'2023-12']; test=d.loc['2024-01':'2025-12']
    rows=[]; coefs=[]; pred=[]
    for name in weights:
        for mod,fs in models.items():
            fit=sm.OLS(train[name]-train.rf,sm.add_constant(train[fs])).fit(cov_type='HC3')
            rows.append({'portfolio':name,'model':mod,'adjR2':fit.rsquared_adj,'alpha':fit.params['const']*100,'alpha_p':fit.pvalues['const']})
            for c in fit.params.index: coefs.append({'portfolio':name,'model':mod,'factor':c,'beta':fit.params[c],'p':fit.pvalues[c]})
        for t,row in test.iterrows():
            hist=d.loc[:t-lag]
            assert hist.index.max() <= t-lag
            pred.append({'month':str(t),'portfolio':name,'model':'历史均值','actual':row[name],'pred':hist[name].mean(),'n':len(hist)})
            for mod,fs in models.items():
                fit=sm.OLS(hist[name]-hist.rf,sm.add_constant(hist[fs])).fit()
                est=hist.rf.iloc[-1]+fit.params[fs]@hist[fs].mean()
                pred.append({'month':str(t),'portfolio':name,'model':mod,'actual':row[name],'pred':est,'n':len(hist)})
    pr=pd.DataFrame(pred);pr['abs_err']=(pr.actual-pr.pred).abs()
    pr['sq_err']=(pr.actual-pr.pred)**2
    met=pr.groupby(['portfolio','model'],sort=False).agg(MAE=('abs_err','mean'),MSE=('sq_err','mean'),mean_pred=('pred','mean'),mean_actual=('actual','mean')).reset_index()
    met['RMSE']=np.sqrt(met.pop('MSE'))
    met[['MAE','RMSE','mean_pred','mean_actual']]*=100
    baseline=met.loc[met.model.eq('历史均值')].set_index('portfolio').MAE
    met['improve_pct']=100*(1-met.MAE/met.portfolio.map(baseline))
    return pd.DataFrame(rows).merge(met,how='outer',on=['portfolio','model']),pd.DataFrame(coefs),pr

d = data()
res, coef, pred = run(d)
d.to_csv(OUT / "monthly_data.csv", encoding="utf-8-sig", index_label="month")
res.to_csv(OUT / "model_metrics.csv", encoding="utf-8-sig", index=False)
coef.to_csv(OUT / "factor_loadings.csv", encoding="utf-8-sig", index=False)
pred.to_csv(OUT / "monthly_predictions.csv", encoding="utf-8-sig", index=False)
stale_res = run(data(True))[0]
lag1_res = run(d,1)[0]
stale_res.to_csv(OUT / "sensitivity_stale_prices.csv", encoding="utf-8-sig", index=False)
lag1_res.to_csv(OUT / "sensitivity_previous_month.csv", encoding="utf-8-sig", index=False)

# Factor descriptive statistics use the full 120/24-month factor sample.
periods = {"2014-2023": f.loc["2014-01":"2023-12", cols], "2024-2025": f.loc["2024-01":"2025-12", cols]}
assert [len(x) for x in periods.values()] == [120, 24]
assert not any(x.isna().any().any() for x in periods.values())
assert f.index.is_unique
assert len(d.loc[:"2023-12"]) == 115 and len(d.loc["2024-01":"2025-12"]) == 24
assert len(pred) == 360
stats = pd.DataFrame({k: v.mean()*100 for k,v in periods.items()})
stats.to_csv(OUT / "factor_period_means.csv", encoding="utf-8-sig", index_label="factor")
print(res.to_string(index=False))
print("Factor monthly means (%):\n", stats)
# Figures are always calculated from the newly fitted metrics, never from the reference table.
from plot_results import make_figures
make_figures(res, OUT, args.lang)
from verify_results import verify
verify(res, stale_res, lag1_res, OUT, BASE / 'expected' / 'paper_table_A1.csv')
metadata = {
    'python': platform.python_version(),
    'dependencies': {name: md.version(name) for name in ['pandas','numpy','scipy','statsmodels','openpyxl','matplotlib']},
    'input_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in [PRICE,FACTOR]},
    'train_n':len(d.loc[:'2023-12']), 'test_n':len(d.loc['2024-01':'2025-12']),
    'excluded_months': [str(x) for x in m.index.difference(d.index)],
    'prediction_rows':len(pred), 'weights_ICBC':weights, 'lag_months':2,
}
(OUT/'run_metadata.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
print("Done. Results:", OUT)
