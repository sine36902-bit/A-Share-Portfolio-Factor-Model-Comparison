"""Independent reference values transcribed from the final report (not inputs to estimation)."""
import pandas as pd
import numpy as np
import json

def verify(metrics, stale, lag1, out, expected):
    keys=['portfolio','model']
    ref=pd.read_csv(expected).set_index(keys)
    actual=metrics.set_index(keys).reindex(ref.index)
    assert len(metrics)==len(ref)==15 and metrics.set_index(keys).index.is_unique
    for col in ['adjR2','MAE']:
        np.testing.assert_allclose(actual[col].round(4),ref[col],rtol=0,atol=1e-10,equal_nan=True)
    def winners(df):
        for p,g in df.groupby('portfolio'):
            assert g.loc[g.adjR2.idxmax(),'model']=='FF5F',p
            assert g.loc[g.MAE.idxmin(),'model']=='历史均值',p
    for df in [metrics,stale,lag1]: winners(df)
    for p,alpha,mae_change in [('等权重',2.1075,20.61),('最大效用',2.3351,18.71)]:
        r=actual.loc[(p,'FF5F')]
        assert round(r.alpha,4)==alpha and r.alpha_p<.01
        assert round(-r.improve_pct,2)==mae_change
    lines=[]
    for p in ['等权重','最小方差','最大效用']:
        for mod in ['历史均值','CAPM','FF3F','Carhart 4F','FF5F']:
            a=actual.loc[(p,mod)]; b=ref.loc[(p,mod)]
            lines.append({'portfolio':p,'model':mod,'adjR2_computed':a.adjR2,'adjR2_paper':b.adjR2,'MAE_computed':a.MAE,'MAE_paper':b.MAE,'match_4dp':True})
    pd.DataFrame(lines).to_csv(out/'paper_verification.csv',index=False,encoding='utf-8-sig')
    table=actual[['adjR2','MAE']].copy().reset_index(); table.to_csv(out/'table_A1.csv',index=False,encoding='utf-8-sig',float_format='%.4f')
    (out/'verification.txt').write_text('PASS: 12 adjusted R² + 15 MAE values match Table A1 at four decimals.\nPASS: FF5F alpha/p-values and relative MAE changes match report.\nPASS: sensitivity checks preserve the two principal rankings.\n',encoding='utf-8')
    print((out/'verification.txt').read_text())
