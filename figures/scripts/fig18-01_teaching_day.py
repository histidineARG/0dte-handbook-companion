"""Fig 18-1 (2026 edition): teaching day, ET schedule with Central Time reference.

Pure matplotlib diagram: no data, no network, no broker connection.
Output: figures/out/fig18-01_teaching_day.png and .svg   (run: python figures/scripts/fig18-01_teaching_day.py)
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
f,a=setup('18-1  Teaching day: ET schedule with Central Time reference')
rows=[('07:30 / 06:30','Pre-open','Verify system, calendar and prior published VIX1D timestamp.'),('09:30 / 08:30','Open','Inspect quote quality; VIX1D publication begins at 09:31 ET.'),('09:45–10:15 / 08:45–09:15','Fictional entry window','Start inclusive, end exclusive; no automatic second stage.'),('10:15 onward / 09:15 onward','Monitor only for this example','The later general cutoff does not reopen the strategy window.'),('15:35 / 14:35','Example pre-close check','Review existing positions, orders and actual last trading time.'),('15:45 / 14:45','General entry cutoff example','No new entries at or after cutoff; monitor existing exposure.'),('15:50 / 14:50','Example pre-close check','Reconcile status; a cancel request is not confirmation.'),('16:00 / 15:00','Expiring PM SPXW / XSP stop','Normal-session reference; use the actual contract calendar.'),('After session','Reconcile and journal','Compare orders, executions, positions, alerts and decisions.')]
for i,(time,t,b) in enumerate(rows):
 y=6.95-i*.59
 a.text(.4,y,time,fontsize=10,va='top',weight='bold')
 a.text(3.8,y,t,fontsize=11,va='top',weight='bold')
 a.text(3.8,y-.25,b,fontsize=9,va='top')
a.text(.4,1.1,'Event days: pause entries | reduce risk budget | wait and reassess after publication.',fontsize=10,weight='bold')
a.text(.4,.66,'No preferred choice is claimed. Event rules and early closes may narrow or remove the entry window.',fontsize=10)
a.text(.4,.25,'All times are teaching examples. ET and U.S. Central Time use their named time zones, including DST.',fontsize=10)
save(f,'fig18-01_teaching_day')
print('saved', OUT / 'fig18-01_teaching_day.png')
