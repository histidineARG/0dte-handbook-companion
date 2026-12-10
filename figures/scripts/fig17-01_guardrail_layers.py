"""Fig 17-1 (2026 edition): layers of checks before a paper order (intended checks, not guarantees).

Pure matplotlib diagram: no data, no network, no broker connection.
Output: figures/out/fig17-01_guardrail_layers.png and .svg   (run: python figures/scripts/fig17-01_guardrail_layers.py)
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
f,a=setup('17-1  Layers before a paper order: intended checks, not guarantees')
rows=[('1  Configuration and permissions','Paper-only scope; separate session settings; broker-side permissions.'),('2  Invocation and human review','Dry-run first; reviewed send path requires explicit confirmation.'),('3  Session identity and routing','Match the exact expected paper account; route the order explicitly.'),('4  Contract, time, quote and risk checks','Validate expiry, timestamps, entry window, working orders and total risk.'),('5  Stop flag in participating paths','If set, block new entries; coverage must be verified in each path.')]
for i,(t,b) in enumerate(rows):
 y=6.15-i*1.1;box(a,.45,y,10.05,.83,t,b)
 if i<4:a.annotate('',xy=(5.5,y-.2),xytext=(5.5,y-.06),arrowprops={'arrowstyle':'->','lw':1.2})
a.text(.55,.93,'Then: reviewed PAPER order request; reconcile acknowledgments, fills and cancellations.',fontsize=11,weight='bold')
a.text(.55,.48,'A stop flag does not cancel orders, flatten positions or block manual actions.',fontsize=11)
a.text(.55,.12,'No layer proves correctness. Static checks and clean paper sessions do not certify live readiness.',fontsize=10)
save(f,'fig17-01_guardrail_layers')
print('saved', OUT / 'fig17-01_guardrail_layers.png')
