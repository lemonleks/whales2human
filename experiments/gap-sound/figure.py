"""Draw the primary and supplementary counts from the released tables."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from score import load, fractions
from count_directions import read

cases, marks, hits = load(HERE)
sel = [i for i,p in enumerate(marks) if p['kind']=='gap']
by_gap = fractions(sel, marks, hits)
rates = np.mean(list(by_gap.values()),axis=0)*100
data = [r for r in read(HERE,'angles') if r['kind']=='gap' and r['hit']=='1']
usable = [r for r in data if int(r['stage'])>=4]
within = [r for r in usable if r['stage']=='5']
new = [r for r in within if r['listed']=='0' and not r['near_angle']]
steps = list(map(len,[sel,data,usable,within,new]))
ink, grey, teal, gold, line = '#152f42','#4b6270','#006e68','#a74b17','#dae2e7'
plt.rcParams.update({'font.size':11.5,'text.color':ink,'font.family':'DejaVu Sans',
                     'xtick.color':grey, 'ytick.color':ink})
fig=plt.figure(figsize=(11.6,5.9),facecolor='white')
fig.text(.039,.921,'Finding a pulse and checking its direction are separate tests',weight='bold',size=18)
fig.text(.04,.86,'40 four-second gaps on recorder 705. Recorder 384 supplied a search time in 22 of them.',
         size=12,color=grey)
fig.text(.04,.752,'Which search finds a pulse?',size=13.2,weight='bold')
fig.text(.04,.693,'Mean hit rate, one vote per gap with a prediction',color=grey,size=10.8)
fig.text(.563,.752,'How many predictions remain?',size=13.2,weight='bold')
fig.text(.563,.693,'Additional check on the transferred times',color=grey,size=10.8)
a=fig.add_axes([.191,.237,.29,.405])
a.set_axisbelow(True)
a.set(xlim=(0,106),xticks=[0,25,50,75,100],ylim=(-.6,6.6))
a.set_xticklabels(['0','25','50','75','100%'])
a.grid(axis='x',color=line,lw=.7)
order=[0,5,6,4,1,2,3]
labels=['From recorder 384','Bearing −15°','Earlier pace','Bearing +15°','120 ms earlier','120 ms later','Opposite direction']
a.set_yticks(range(6,-1,-1),labels)
a.tick_params(axis='both',length=0,pad=7)
for i,j in enumerate(order):
    col=teal if i==0 else ink
    a.barh(6-i,rates[j],height=.47,color=col)
    a.text(rates[j]+2.8,6-i,f'{rates[j]:.1f}%',ha='left',va='center',weight='bold' if i==0 else 'normal',
           size=11.1,color=col)
for s in a.spines.values():
    s.set_visible(False)
b=fig.add_axes([.56,.195,.405,.465])
b.set_xlim(0,1)
b.set_ylim(0,5)
b.axis('off')
steps_text=['Predicted times','Waveform hits','Passed signal quality checks','Inside the earlier 3° sector','Also absent from the full list']
for j,(v,label) in enumerate(zip(steps,steps_text)):
    y=4.55-j
    col=teal if j==1 else gold if j>=3 else ink
    b.text(.12,y,str(v),color=col,weight='bold',ha='right',va='center',size=18)
    b.text(.17,y,label,va='center',weight='bold' if j in (1,4) else 'normal',size=11.3,color=col)
    if j<4:
        b.hlines(y-.5,.02,.984,color=line,lw=.8)
fig.text(.04,.105,'The two unlisted candidates both fail the direction check if the analysis window moves 62.5 µs later.',
         color=ink,size=11.25)
fig.text(.04,.047,'A match cannot identify a whale. Only one prediction came from a gap around a coda.',color=grey,size=10.8)
fig.savefig(HERE/'pulse.png', dpi=144)
