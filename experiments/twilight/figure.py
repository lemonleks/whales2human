"""figure.py five.npz results/bydepth.txt results/atlantic.txt out.png"""
import sys,re,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
npz,byd,atl,out=sys.argv[1:5]; sys.argv=['gulf.py',npz]; import gulf
INK,GR,BL,OR='#222222','#8a8a86','#2a78d6','#d95926'
plt.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','text.color':INK,'axes.labelcolor':INK,'xtick.color':INK,'ytick.color':INK})
f,(a,b)=plt.subplots(1,2,figsize=(9.6,5.0),gridspec_kw=dict(width_ratios=(1,1.25),wspace=.12))
for k,c,nm in (('MC',BL,'MC, 980 m'),('GC','#1baf7a','GC, 1,100 m')):
    z=gulf.z[k]; ok=np.isfinite(z[:,1])&(z[:,0]>=240); pos=np.where(z[:,1]>0,1.,0.); x,p,n=gulf.prof(gulf.t%24-gulf.sun(k)[0],pos,ok,.25); m=abs(x)<4.1; y=100*(p/pos[ok].mean()-1); a.plot(x[m],y[m],color=c,lw=2); a.text(-3.9,-24 if k=='MC' else -28,nm,color=INK,va='center'); a.plot([-4.5,-4.05],[-24 if k=='MC' else -28]*2,color=c,lw=2)
a.axvline(0,color=GR,lw=.8); a.axhline(0,color=GR,lw=.8); a.set_xlim(-4.6,4.1); a.set_ylim(-32,32); a.set_xlabel('hours from sunrise'); a.set_ylabel('time with clicks, % from the usual'); a.set_title('Two recorders, 2010 to 2017',loc='left',fontsize=10)
R=[]
for l in open(byd):
    if l.startswith('all'): continue
    m=re.match(r'(.*?)\s+([+-]\d+)% \(([+-]\d+) to ([+-]\d+)\)',l); d=int(re.search(r'(\d+) m',l)[1]); R.append((d,m[1].split(',')[0].replace(' m','').split()[0],*map(int,m.groups()[1:]),'first' in l,0))
for l in open(atl):
    m=re.match(r'  ([A-Z]+), (\d+) m\s+([+-]\d+)% \(([+-]\d+) to ([+-]\d+)\)',l)
    if l.startswith('SUNSET') or 'with 1 clicks' in l: break
    if m and int(m[5])-int(m[4])<30: R.append((int(m[2]),m[1],int(m[3]),int(m[4]),int(m[5]),0,1))
G=sorted(r for r in R if not r[6]); A=sorted(r for r in R if r[6]); y=0; T=[]
for S,c,nm in ((G,OR,'Gulf of Mexico'),(A,GR,'Atlantic, off the US coast')):
    b.text(-72,y,nm,fontweight='bold',va='center'); y+=1
    for d,n,v,lo,hi,seen,_ in S:
        b.plot([lo,hi],[y,y],color=c,lw=1.6); b.plot(v,y,'o',ms=7,color=c if not seen else 'white',mec=c,mew=1.6); b.text(-72,y,'%s m   %s'%(format(d,',').rjust(5),n),va='center'); y+=1
    y+=.5
b.axvline(0,color=GR,lw=.8); b.set_ylim(y,-.8); b.set_xlim(-73,28); b.set_yticks([]); b.set_xticks([-40,-20,0,20]); b.set_xlabel('change in the half hour before sunrise, %'); b.set_title('By depth of the bottom',loc='left',fontsize=10)
for q in (a,b): q.spines[['top','right']].set_visible(False)
b.spines['left'].set_visible(False); f.savefig(out,dpi=140,bbox_inches='tight',facecolor='white')
