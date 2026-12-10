"""Fig 16-1 (2026 edition): paper confirmation and reconciliation flow.

Pure matplotlib diagram: no data, no network, no broker connection.
Output: figures/out/fig16-01_paper_confirmation.png and .svg   (run: python figures/scripts/fig16-01_paper_confirmation.py)
"""
from pathlib import Path
from matplotlib.transforms import Bbox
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
 # fixed crop of the book figure (inches), so the PNG keeps the book's 1612 x 1118 px size;
 # the SVG keeps the tight crop, as before
 png_bbox=Bbox([[1.15,0.67],[9.210625,6.26]])
 for ext in ['png','svg']:
  f.savefig(OUT/f'{n}.{ext}',dpi=200,bbox_inches=png_bbox if ext=='png' else 'tight',facecolor='white')
 plt.close(f)
f,a=setup('Figure 16-1  Paper confirmation and reconciliation')
rows=[('1  Deliberate send request','Dry-run remains the default; a connected paper session is required.'),('2  Exact account and routing','Match configured account and session; reject mixed/unexpected logins.'),('3  Data, calendar and risk','Validate contract, quote time/type, entry window, cutoff and aggregate exposure.'),('4  Human confirmation','Require SEND TO PAPER; recheck session identity before the request.')]
for i,(t,b) in enumerate(rows):
 y=5.05-i*1.08;box(a,.5,y,8.9,.83,t,b)
 if i<3:arrow(a,5,y-.08,5,y-.22)
a.text(.5,1.22,'After request: read broker status, executions, filled/remaining quantity and positions.',fontsize=10,weight='bold')
a.text(.5,.78,'On timeout: a cancellation request is not a confirmed cancellation; check for racing fills.',fontsize=10)
a.text(.5,.35,'Design requirements only; the archive tests ship in the offline download. No broker execution is certified.',fontsize=10)
save(f,'fig16-01_paper_confirmation')
print('saved', OUT / 'fig16-01_paper_confirmation.png')
