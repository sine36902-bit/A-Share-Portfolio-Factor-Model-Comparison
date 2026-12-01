"""Generate Figures 1 and 2 from model_metrics, matching the report's series/order."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np


def make_figures(metrics, out, lang='auto'):
    candidates = ['PMingLiU','MingLiU','Songti TC','PingFang TC','Noto Serif CJK TC','Noto Sans CJK TC','Microsoft JhengHei','SimSun','Arial Unicode MS','AR PL UMing TW','Noto Serif CJK JP','Noto Sans CJK JP','AR PL UMing CN']
    installed = {f.name for f in font_manager.fontManager.ttflist}
    font = next((x for x in candidates if x in installed),None)
    if lang == 'zh' and font is None:
        raise RuntimeError('No CJK font found. Install a CJK font or rerun with --lang en.')
    zh = lang != 'en' and font is not None
    plt.rcParams.update({'font.family': [font,'DejaVu Serif'] if zh else ['DejaVu Serif'], 'font.size': 10,'axes.unicode_minus':False,'pdf.fonttype':42,'svg.fonttype':'path'})
    ports = ['等权重','最小方差','最大效用']
    labels = ['等權重','最小方差','最大效用'] if zh else ['Equal weight','Minimum variance','Maximum utility']
    colors = ['#45627e','#aab6c2','#828282']; hatches=['','///','...']
    order = ['CAPM','FF3F','Carhart 4F','FF5F']
    for key, models, stem, ylab, ylim, decimals in [
        ('adjR2',order,'figure_1_adjusted_r2','調整後 R² (%)' if zh else 'Adjusted R² (%)',(0,52),1),
        ('MAE',['历史均值']+order,'figure_2_mae','MAE（百分點）' if zh else 'MAE (percentage points)',(0,6),2)]:
        fig, ax=plt.subplots(figsize=(8.4,3.45)); x=np.arange(len(models)); width=.23
        grid=metrics.pivot(index='model',columns='portfolio',values=key).reindex(models)
        if key=='adjR2': grid=grid*100
        for i,(p,label,c,h) in enumerate(zip(ports,labels,colors,hatches)):
            bars=ax.bar(x+(i-1)*width,grid[p],width,color=c,hatch=h,edgecolor='#444444',linewidth=.45,label=label,zorder=3)
            ax.bar_label(bars,fmt=f'%.{decimals}f',padding=3,fontsize=9)
        ax.set_xticks(x,['FF4F' if m=='Carhart 4F' else ('歷史均值' if zh else 'Historical mean') if m=='历史均值' else m for m in models]);ax.set_ylabel(ylab);ax.set_ylim(*ylim)
        ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',color='#dedede',linewidth=.6,zorder=0);ax.set_axisbelow(True)
        ax.legend(loc='upper center',bbox_to_anchor=(.5,1.16),ncol=3,frameon=False,fontsize=9)
        fig.tight_layout(pad=1.2)
        for ext in ['png','pdf','svg']: fig.savefig(out/f'{stem}.{ext}',dpi=300,bbox_inches='tight')
        plt.close(fig)
