"""Fig 18-2 (2026 edition): synthetic teaching dashboard. All values are invented; nothing is connected.

Pure matplotlib diagram: no data, no network, no broker connection.
Output: figures/out/fig18-02_synthetic_dashboard.png and .svg   (run: python figures/scripts/fig18-02_synthetic_dashboard.py)
"""
from pathlib import Path
import json
import textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
OUT = Path(__file__).resolve().parents[1] / 'out'; OUT.mkdir(parents=True, exist_ok=True)   # figures/out/ (git-ignored)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'none','text.parse_math':False})
def setup(title):
 f,a=plt.subplots(figsize=(11,8));a.set(xlim=(0,11),ylim=(0,8));a.axis('off');a.text(.3,7.72,title,fontsize=17,weight='bold',va='top');return f,a
def box(a,x,y,w,h,title,body,fc='#f1f5f8'):
 a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.07',fc=fc,ec='#526476',lw=1.2))
 a.text(x+.18,y+h-.18,title,va='top',weight='bold',fontsize=12)
 body='\n'.join(textwrap.fill(line,width=int(w*12)) for line in body.split('\n'))
 a.text(x+.18,y+h-.55,body,va='top',fontsize=9,linespacing=1.2)
def save(f,name):
 for ext in ['png','svg']:f.savefig(OUT/f'{name}.{ext}',dpi=200,bbox_inches='tight',facecolor='white')
 plt.close(f)
d={'net_liquidation':250000,'delta_dollars_per_1pct_spy':750,'theta_dollars_per_model_business_day':500,'stress_1sigma':{'down':-900,'up':-700},'stress_2sigma':{'down':-2200,'up':-1800},'open_defined_expiry_risk':3000,'working_order_risk':1000,'D_pct':.5,'G_pct':1,'K_pct':2,'snapshot_et':'15:40','strategy_entry_end_et':'10:15','final_cutoff_et':'15:45','normal_contract_end_et':'16:00','minutes_remaining':20,'pending_orders':1,'connected':False,'synthetic':True}
assert d['open_defined_expiry_risk']+d['working_order_risk']==4000
assert d['net_liquidation']*d['D_pct']/100==1250
assert d['net_liquidation']*d['G_pct']/100==2500
assert d['net_liquidation']*d['K_pct']/100==5000
(OUT/'fig18-02_synthetic_dashboard_values.json').write_text(json.dumps(d,indent=2)+'\n')
f,a=setup('18-2  SYNTHETIC TEACHING DASHBOARD — NOT CONNECTED')
a.text(.4,7.05,'Invented snapshot 15:40 ET | normal-session example | fictional net liquidation $250,000',fontsize=11)
box(a,.4,5.25,4.9,1.35,'Delta and Theta','Beta-weighted delta: $750 per 1% SPY move\nD example: $1,250; absolute sensitivity within example cap\nNet Theta: +$500 per specified model business day')
box(a,5.65,5.25,4.9,1.35,'Instantaneous stress P/L','Fixed time and volatility; full-repricing display example\n−1σ: −$900 | +1σ: −$700; G example cap $2,500\n−2σ: −$2,200 | +2σ: −$1,800; inspect separately')
box(a,.4,3.35,4.9,1.4,'Defined expiry risk and working orders','Open defined expiry risk: $3,000\nOne working order: additional risk reserve $1,000\nAggregate $4,000 / K example cap $5,000')
box(a,5.65,3.35,4.9,1.4,'Entry and session state','Strategy window CLOSED since 10:15 ET\nGeneral cutoff: 15:45 ET; it does not reopen entry\n20 minutes to example contract end at 16:00 ET')
box(a,.4,1.55,10.15,1.15,'Illustrative alert / journal','Working-order status requires reconciliation; cancellation is not yet confirmed.\nCount its reserved risk until broker records establish the outcome. No automatic adjustment or send.',fc='#fff4df')
a.text(.4,1,'All values are invented for field and unit illustration; no contracts, prices or risk model were evaluated.',fontsize=10)
a.text(.4,.58,'Theta is a local sensitivity, not remaining-session income. K is not a daily stop. No order controls.',fontsize=10)
a.text(.4,.16,'This is not TWS, not an IBKR response, not a paper-session capture and not author performance.',fontsize=10,weight='bold')
save(f,'fig18-02_synthetic_dashboard')
print('saved', OUT / 'fig18-02_synthetic_dashboard.png')
