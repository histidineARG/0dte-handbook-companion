"""Fig 16-C (2026 edition): fictional stock-instruction preview (invented values, no broker connection).

Pure matplotlib diagram: no data, no network, no broker connection.
Output: figures/out/fig16-c_synthetic_stock_preview.png and .svg   (run: python figures/scripts/fig16-c_synthetic_stock_preview.py)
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
f,a=setup('Figure 16-C  Fictional stock-instruction preview')
a.text(.5,5.85,'SYNTHETIC TEACHING PREVIEW — NO BROKER CONNECTION',fontsize=12,weight='bold',color='#9b4c25')
fields=[('Side / instrument','BUY / AAPL'),('Quantity','10 shares'),('Order type / limit','LIMIT / USD 150.00 per share'),('Time-in-force','DAY'),('Estimated value','10 × USD 150.00 = USD 1,500.00 before fees')]
for i,(k,v) in enumerate(fields):
 y=5.12-i*.6;a.text(.6,y,k,fontsize=12,weight='bold');a.text(3.25,y,v,fontsize=12)
box(a,.5,1.25,8.9,.9,'State: PREVIEW ONLY','No IBKR instruction created. No order submitted. No trade filled.')
a.text(.5,.68,'Prices and quantities are invented, not current quotes or a recommendation.',fontsize=10)
a.text(.5,.27,'Not a broker ticket or plugin capture. Review & Submit is explained separately from documentation.',fontsize=10)
save(f,'fig16-c_synthetic_stock_preview')
print('saved', OUT / 'fig16-c_synthetic_stock_preview.png')
