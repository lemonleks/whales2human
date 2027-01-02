"""Run from the package root with paths to garpos/sample and GNSS-A_data_200820."""
import configparser,csv,sys,subprocess,tempfile
from pathlib import Path
from statistics import median
import numpy as np
from scipy.spatial.transform import Rotation

HERE=Path(__file__).resolve().parent
BIN=HERE.parents[1]/'target/release/echo-forensics'
def table(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(l for l in f if l.strip() and not l.lstrip().startswith('#')))

def prepare(path):
    opts=configparser.ConfigParser(interpolation=None)
    opts.read(path)
    model=opts['Model-parameter']
    vec=lambda key:np.array(model[key].split()[:3],float)
    base=path.parents[2]
    prof=table(base/opts['Obs-parameter']['SoundSpeed'])
    rows=table(base/opts['Data-file']['datacsv'])
    original=len(rows)
    rows=[r for r in rows if r['flag'].lower() in ('false','0')]
    flagged=original-len(rows)
    col=lambda k:np.array([float(r[k]) for r in rows])
    mt=np.stack([vec(r['MT']+'_dPos') for r in rows])+vec('dCentPos')
    def vessel(i):
        a=np.column_stack([col('ant_'+c+i) for c in 'enu'])
        angles=np.column_stack([col(k+i) for k in ['head','pitch','roll']])
        offset=Rotation.from_euler('ZYX',angles,degrees=True).apply(vec('ATDoffset'))
        return a+offset[:,[1,0,2]]*[1,1,-1]
    tx,rx=vessel('0'),vessel('1')
    dist=lambda a:np.linalg.norm(a[:,:2]-mt[:,:2],axis=1)
    v=np.column_stack([col('ST'),col('TT'),-tx[:,2],-mt[:,2],dist(tx),-rx[:,2],dist(rx)])
    depths=np.array([float(r['depth']) for r in prof])
    # A multi-node profile must cover every submerged endpoint.
    z=v[:,[2,3,5]]
    ok=(np.isfinite(v).all(1)&(v[:,1]>0)&(z.min(1)>=max(0,depths.min()))&(z.max(1)<=depths.max()))
    v=v[ok]
    assert len(v)>=40, path
    order=v[:,0].argsort(kind='stable')
    v=v[order]
    n=np.searchsorted(v[:,0],v[len(v)//4,0],side='left')
    assert 3<=n and v[n-1,0]<v[n,0]
    return opts,prof,original,flagged,v,n,tx[ok][order],rx[ok][order],mt[ok][order]

def campaign(path):
    opts,prof,original,flagged,v,n,*_=prepare(path)
    train=''.join(' '.join(map(str,r))+'\n' for r in v[:n,1:])
    geometry=''.join(' '.join(map(str,r))+'\n' for r in v[n:,2:])
    result=dict(site=path.parent.name,campaign=opts['Obs-parameter']['Campaign'],total=original,flagged=flagged,
                invalid=original-flagged-len(v),calibration=n,test=len(v)-n)
    def run(source,predict):
        p=subprocess.run([BIN,'calibrate',source,'predict='+str(int(predict))],input=geometry if predict else train,
                         capture_output=True,text=True)
        if p.returncode: raise RuntimeError(f'{path}: {p.stderr}')
        return p.stdout
    with tempfile.TemporaryDirectory() as tmp:
        profile=Path(tmp)/'initial'
        profile.write_text(''.join(r['depth']+' '+r['speed']+'\n' for r in prof))
        for name,source in [('constant','speed=1500'),('profile','water='+str(profile))]:
            calibrated=Path(tmp)/'corrected'
            calibrated.write_text(run(source,False))
            ratio=float(calibrated.read_text().split()[1])/(1500 if name=='constant' else float(prof[0]['speed']))
            result[name+'_factor']=round(ratio,10)
            for key,param in [(name,source),(name+'_fit','water='+str(calibrated))]:
                pred=np.fromstring(run(param,True),sep=' ')
                assert len(pred)==len(v)-n and np.isfinite(pred).all()
                err=abs(pred-v[n:,1])*1000
                for q in [50,90]:
                    result[key+'_p'+str(q)+'_ms']=round(float(np.percentile(err,q)),7)
    return result

if __name__=='__main__':
    scores=[]
    for folder in sys.argv[1:]:
        for p in sorted((Path(folder)/'initcfg').glob('*/*.ini')):
            scores.append(campaign(p))
    assert len(scores)==66
    with (HERE/'campaigns.csv').open('w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=scores[0],lineterminator="\n")
        w.writeheader()
        w.writerows(scores)
    for site in ['MYGI','TOS2','SAGA','all']:
        batch=[r for r in scores if r['site']==site or site=='all']
        print(site,len(batch),'campaigns',sum(r['test'] for r in batch),'test shots',sum(r['invalid'] for r in batch),'invalid')
        for name in ['constant','constant_fit','profile','profile_fit']:
            print(name,*(round(median(r[f'{name}_p{q}_ms'] for r in batch),4) for q in [50,90]))
        print('improved',sum(r['profile_fit_p50_ms']<r['profile_p50_ms'] for r in batch))
