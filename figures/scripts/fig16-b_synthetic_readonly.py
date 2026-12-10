"""Fig 16-B (2026 edition): synthetic read-only query layout (invented fields, not connected).

Pure matplotlib diagram: no data, no network, no broker connection.
Output: figures/out/fig16-b_synthetic_readonly.png and .svg   (run: python figures/scripts/fig16-b_synthetic_readonly.py)
"""
from pathlib import Path
import matplotlib
import textwrap
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
OUT = Path(__file__).resolve().parents[1] / 'out'; OUT.mkdir(parents=True, exist_ok=True)   # figures/out/ (git-ignored)
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','text.parse_math':False})
def setup(title):
 f,a=plt.subplots(figsize=(10,7));a.set(xlim=(0,10),ylim=(0,7));a.axis('off');a.text(.35,6.65,title,fontsize=14,weight='bold',va='top');return f,a
def box(a,x,y,w,h,title,body):
 a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.06',fc='#eff4f8',ec='#526476'))
 a.text(x+.16,y+h-.16,title,va='top',fontsize=11,weight='bold')
 body='\n'.join(textwrap.fill(line,width=int(w*11)) for line in body.split('\n'))
 a.text(x+.16,y+h-.51,body,va='top',fontsize=9,linespacing=1.2)
def arrow(a,x,y,xx,yy):a.annotate('',xy=(xx,yy),xytext=(x,y),arrowprops={'arrowstyle':'->','lw':1.5,'color':'#486579'})
def save(f,n):
 for ext in ['png','svg']:f.savefig(OUT/f'{n}.{ext}',dpi=200,bbox_inches='tight',facecolor='white')
 plt.close(f)
f,a=setup('16-B  Read-only query — SYNTHETIC / NOT CONNECTED')
box(a,.5,4.55,8.9,1.2,'Teaching request','Show stock holdings and open orders. Include data time and currency.\nDo not create instructions or orders.')
box(a,.5,2.35,4.25,1.6,'Invented holdings field','Instrument: TEACH-A (fictional)\nQuantity: 100 shares\nCurrency: USD\nNo account identifier or balance shown')
box(a,5.15,2.35,4.25,1.6,'Invented status fields','Open orders: 0 (fictional)\nData time: 14:00 ET (fictional)\nSource: synthetic teaching input\nConnection: NONE')
a.text(.5,1.55,'The timestamp is invented; it does not establish freshness of any actual account data.',fontsize=10)
a.text(.5,1.05,'No plugin query was executed. This is neither a ChatGPT screenshot nor an IBKR response.',fontsize=10,weight='bold')
a.text(.5,.6,'A genuine capture would require verified read-only tools, account mode and complete masking.',fontsize=10)
save(f,'fig16-b_synthetic_readonly')
print('saved', OUT / 'fig16-b_synthetic_readonly.png')
