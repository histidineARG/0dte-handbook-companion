"""Fig 14-2 (2026 edition): from research to a supervised live decision (validation stages and gates).

Pure matplotlib diagram: no data, no network, no broker connection.
Output: figures/out/fig14-02_validation_stages.png and .svg   (run: python figures/scripts/fig14-02_validation_stages.py)
"""
from pathlib import Path
import matplotlib
import textwrap
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
OUT = Path(__file__).resolve().parents[1] / 'out'; OUT.mkdir(parents=True, exist_ok=True)   # figures/out/ (git-ignored)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'none'})
def setup(title):
 fig,ax=plt.subplots(figsize=(10,7));ax.set(xlim=(0,10),ylim=(0,7));ax.axis('off')
 ax.text(.25,6.7,title,fontsize=15,weight='bold',va='top')
 return fig,ax
def box(ax,x,y,w,h,title,body):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.08',fc='#f2f5f8',ec='#526476',lw=1.2))
 ax.text(x+w/2,y+h-.18,title,ha='center',va='top',weight='bold')
 body='\n'.join(textwrap.fill(line, width=int(w*11)) for line in body.split('\n'))
 ax.text(x+w/2,y+h-.53,body,ha='center',va='top',fontsize=9,linespacing=1.25)
def arrow(ax,a,b,label='',offset=(0,0)):
 ax.annotate('',xy=b,xytext=a,arrowprops={'arrowstyle':'->','color':'#425b70','lw':1.5})
 if label: ax.text((a[0]+b[0])/2+offset[0],(a[1]+b[1])/2+offset[1],label,ha='center',va='center',fontsize=9,bbox={'facecolor':'white','edgecolor':'none','pad':2})
def save(fig,name):
 for ext in ['png','svg']:fig.savefig(OUT/f'{name}.{ext}',dpi=200,bbox_inches='tight',facecolor='white')
 plt.close(fig)
fig,ax=setup('14-2  From research to a supervised live decision')
stages=[('1  Research','Public data; reproducible analysis','Check sources, regimes and costs'),('2  Backtest','Explicit entry, size and exit rules','Unseen data, sensitivity and risk budget'),('3  Paper','Separate account; dry-run, then confirmation','Reconcile orders; exercise failure controls'),('4  Supervised live','Trader reviews and submits live orders','Read-only tools measure and alert')]
for i,(title,body,gate) in enumerate(stages):
 y=5.15-i*1.35
 box(ax,.5,y,3.5,1.0,title,body)
 ax.text(4.5,y+.65,('Gate to next stage' if i<3 else 'Return / stop condition'),weight='bold',fontsize=11)
 ax.text(4.5,y+.23,gate if i<3 else 'Limit breach, unexplained order or failed reconciliation:\nstop new entries and investigate.',fontsize=10,va='center')
 if i<3:arrow(ax,(2.25,y-.1),(2.25,y-.27))
ax.text(.5,.55,'A positive historical result or clean paper fills do not prove a live edge.',fontsize=10)
ax.text(.5,.2,'Return to any earlier stage when evidence or controls fail; no broker tests are claimed by this diagram.',fontsize=10)
save(fig,'fig14-02_validation_stages')
print('saved', OUT / 'fig14-02_validation_stages.png')
