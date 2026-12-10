"""Fig 14-1 (2026 edition): teaching architecture of the code / observation / human-action workflow.

Pure matplotlib diagram: no data, no network, no broker connection.
Output: figures/out/fig14-01_teaching_architecture.png and .svg   (run: python figures/scripts/fig14-01_teaching_architecture.py)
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
fig,ax=setup('14-1  Teaching architecture: code, observation and human action')
box(ax,.4,4.3,2.5,1.45,'AI coding assistant','Public research; masked logs\nDraft code and offline tests')
box(ax,3.8,4.3,2.5,1.45,'Development / paper','Reviewed repository\nDry-run; confirmed paper tests')
box(ax,7.2,4.3,2.3,1.45,'Broker platform','TWS or IB Gateway\nSeparate account permissions')
box(ax,3.8,1.8,2.5,1.4,'Read-only jobs','Calendar and account checks\nRisk measures; reconciliation')
box(ax,.4,1.8,2.5,1.4,'Journal / alerts','Masked records; dashboard\nIndependent missing-run check')
box(ax,7.2,1.8,2.3,1.4,'Trader','Review changes and alerts\nSubmit each live order')
arrow(ax,(2.98,5),(3.7,5),'code',(0,.28))
arrow(ax,(6.38,5),(7.1,5),'paper only',(0,.28))
arrow(ax,(8.1,4.2),(6.4,3.15),'read data',(.45,0))
arrow(ax,(3.7,2.5),(3,2.5),'records',(0,.28))
arrow(ax,(2.9,1.72),(7.15,1.72),'alerts to trader',(0,-.27))
arrow(ax,(8.5,3.3),(8.5,4.2),'live order',(.55,0))
ax.text(.4,.65,'Local workflow shown; the official ChatGPT plugin is a separate instruction-and-review path.',fontsize=10)
ax.text(.4,.3,'No direct live order path from the assistant or scheduler. Controls require implementation and testing.',fontsize=10)
save(fig,'fig14-01_teaching_architecture')
print('saved', OUT / 'fig14-01_teaching_architecture.png')
