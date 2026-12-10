"""Fig 15-A (2026 edition): reference network diagram for a remote read-only query (topology illustration, not a captured UI or runtime certification).

Pure matplotlib diagram: no data, no network, no broker connection.
Output: figures/out/fig15-a_readonly_network.png   (run: python figures/scripts/fig15-a_readonly_network.py)
"""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
OUT = Path(__file__).resolve().parents[1] / 'out'; OUT.mkdir(parents=True, exist_ok=True)   # figures/out/ (git-ignored)
fig,ax=plt.subplots(figsize=(7,6.2));ax.set(xlim=(0,10),ylim=(0,10));ax.axis('off')
def box(x,y,w,h,title,body):
 ax.add_patch(Rectangle((x,y),w,h,facecolor='white',edgecolor='black',linewidth=1))
 ax.text(x+w/2,y+h*.69,title,ha='center',va='center',fontsize=12,weight='bold')
 ax.text(x+w/2,y+h*.30,body,ha='center',va='center',fontsize=10)
def arrow(a,b,label,tx,ty):
 ax.annotate('',xy=b,xytext=a,arrowprops={'arrowstyle':'<->','color':'black','lw':1});ax.text(tx,ty,label,ha='center',va='center',fontsize=9)
ax.text(5,9.7,'Reference network: remote read-only query',ha='center',fontsize=15,weight='bold')
box(2.5,7.6,5,1.3,'Author workstation','Launch / inspect query;\nreceive masked result')
ax.add_patch(Rectangle((.4,3.5),9.2,2.8,facecolor='.95',edgecolor='.5',linewidth=.8))
ax.text(.65,6.05,'Paper host',fontsize=11,weight='bold')
box(.8,4.0,3.5,1.5,'Python data probe','No order requests\nNo balance / position reads')
box(5.7,4.0,3.5,1.5,'Paper TWS','Check Read-Only API\nbefore each query')
arrow((3.4,7.6),(2.5,5.5),'Encrypted SSH channel',1.8,6.95)
arrow((4.3,4.75),(5.7,4.75),'Local socket',5,5.1)
ax.text(5,4.35,'Loopback only',ha='center',fontsize=9)
box(4.95,1.0,4.4,1.3,'Broker data service','Contract definitions\nPermitted market data')
arrow((7.45,4.0),(7.15,2.3),'Requests /\ncallbacks',8.5,3.05)
ax.text(.65,.35,'Topology illustration only. Verify the actual session, permissions,\nreturned data type and completeness for every real query.',fontsize=10,va='center')
fig.tight_layout();fig.savefig(OUT/'fig15-a_readonly_network.png',dpi=220,bbox_inches='tight')
print('saved', OUT / 'fig15-a_readonly_network.png')
