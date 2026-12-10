"""Fig 15-1 (2026 edition): advanced local paper workflow (teaching architecture).

Pure matplotlib diagram: no data, no network, no broker connection.
Output: figures/out/fig15-01_paper_architecture.png and .svg   (run: python figures/scripts/fig15-01_paper_architecture.py)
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
f,a=setup('15-1  Advanced local paper workflow')
box(a,.5,4.55,4.1,1.2,'AI + reviewed repository','Draft code; offline tests; masked diagnostics\nTools named in the text are examples.')
box(a,5.3,4.55,4.1,1.2,'Trader','Review code, account and proposed order\nProvide explicit paper-send confirmation')
box(a,.5,2.15,4.1,1.3,'Python / ib_async','Contracts, prices, units and risk checks\nDry-run restored after reviewed calls\nScheduler: read and alert only')
box(a,5.3,2.15,4.1,1.3,'Verified paper platform','Exact expected account; explicit routing\nBroker-side API permissions\nOptional login helper; human authentication')
arrow(a,2.5,4.45,2.5,3.55);arrow(a,7.3,4.45,7.3,3.55)
arrow(a,4.7,2.8,5.2,2.8)
a.text(.5,1.4,'Reviewed paper-order path only; standalone legacy snippets need separate verification.',fontsize=10)
a.text(.5,.95,'Default ports and an account prefix do not prove the intended account. No live activation path shown.',fontsize=10)
a.text(.5,.5,'Teaching architecture, not a screenshot, deployed-system audit or claim of a broker test.',fontsize=10)
save(f,'fig15-01_paper_architecture')
print('saved', OUT / 'fig15-01_paper_architecture.png')
