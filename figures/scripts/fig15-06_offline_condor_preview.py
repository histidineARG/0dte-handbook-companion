"""Fig 15-6 (2026 edition): offline iron-condor teaching preview (fictional inputs; not a broker or margin screenshot).

Reads the invented legs from figures/data/public/fig15-06_condor_inputs.json. No data download, no network, no broker connection.
Output: figures/out/fig15-06_offline_condor_preview.png   (run: python figures/scripts/fig15-06_offline_condor_preview.py)
"""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT = Path(__file__).resolve().parents[1] / 'out'; OUT.mkdir(parents=True, exist_ok=True)   # figures/out/ (git-ignored)
D = OUT.parent / 'data' / 'public'
x=json.loads((D/'fig15-06_condor_inputs.json').read_text())['payoff']
legs=x['legs']
def pnl(s):
 return sum(l['qty']*l['multiplier']*((max(s-l['strike'],0) if l['kind']=='C' else max(l['strike']-s,0))-l['entry']) for l in legs)
assert [pnl(s) for s in [80,90,93,95,100,105,107,110,120]]==[-300,-300,0,200,200,200,0,-300,-300]
assert x['max_profit_usd']==200 and x['max_loss_usd']==300 and x['breakevens']==[93,107]
fig,(a,b)=plt.subplots(2,1,figsize=(7,7),gridspec_kw={'height_ratios':[1,1.45]})
a.axis('off');a.set_xlim(0,1);a.set_ylim(0,1)
a.text(0,.96,'Offline iron-condor preview — fictional inputs',fontsize=14,weight='bold',va='top')
a.text(0,.80,'Action / option     Strike     Assumed premium per unit',fontsize=11,va='top',fontfamily='monospace')
for i,l in enumerate(legs):
 action='BUY ' if l['qty']>0 else 'SELL'
 a.text(0,.64-i*.14,f"{action} {l['kind']}             {l['strike']:3.0f}                   ${l['entry']:.2f}",fontsize=11,fontfamily='monospace',va='top')
a.text(0,.04,'One contract per leg | multiplier 100 | costs assumed $0',fontsize=10,va='top')
prices=[80+i*.1 for i in range(401)];b.plot(prices,[pnl(s) for s in prices],color='black',linewidth=1.8)
b.axhline(0,color='.6',linewidth=.7)
for k in [93,107]:b.axvline(k,color='.6',linestyle=':',linewidth=.8)
b.set(xlabel='Fictional underlying price at expiry (USD)',ylabel='Theoretical expiry P/L (USD)',title='Assumed credit USD 200 | maximum expiry loss USD 300 | breakevens 93 / 107',ylim=(-350,250))
b.grid(axis='y',color='.9');fig.text(.5,.02,'No broker connection, TWS screenshot, live quote or fill.\nTheoretical maximum loss is not a broker margin estimate; assignment / funding paths excluded.',ha='center',fontsize=9)
fig.tight_layout(rect=(0,.08,1,1));fig.savefig(OUT/'fig15-06_offline_condor_preview.png',dpi=220,bbox_inches='tight')
print('saved', OUT / 'fig15-06_offline_condor_preview.png')
