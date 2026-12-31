"""T-5118. Generate paired windows, check both readers and store synthetic decisions locally."""
import os
for variable in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[variable]='1'

from hashlib import sha256
from multiprocessing import Pool
from pathlib import Path
import sys
import time

import numpy as np
import scipy
import scenes
import estimate
import cross_reader

CUTS=(9.578217818093421,4.067604818211759,3.0497654088313206)


def unit():
    # Exhaustive scan on endpoints chosen for boundary spans and ties.
    sample=np.random.default_rng(115177)
    x=sample.normal(size=(6,5,231))
    y=sample.normal(size=(6,5,359))
    rms=np.ones((6,5))
    for j,(b,start,span) in enumerate([(0,620,3072),(4,722,3328),(2,850,3200),(1,700,3153)]):
        x[j,b,start-620]=20
        y[j,b,start+span-3692]=20
    x[4]=0
    y[4]=0
    _,b,s,tie=estimate.choose(x,y,rms)
    b2,s2,t2=cross_reader._choose(x,y,rms)
    assert np.array_equal(b,b2) and np.array_equal(s,s2) and np.array_equal(tie,t2)
    assert s[:4].tolist()==[3072,3328,3200,3153] and tie[4] and s[4]==3072
    for i in range(len(x)):
        z=x[i,:,:,None]+y[i,:,None,:]
        lengths=3072+np.arange(359)-np.arange(231)[:,None]
        z[:,(lengths<3072)|(lengths>3328)]=-np.inf
        index=np.unravel_index(z.argmax(),z.shape)
        assert b[i]==index[0] and s[i]==lengths[index[1:]]
        assert tie[i]==((z==z[index]).sum()>1)
    # Check every possible graph and normalized template against an independent construction.
    for span in range(3072,3329):
        d,g,support,den=estimate.graph(span)
        d2,g2,sizes,_,_,norm=cross_reader._graph(span)
        assert np.array_equal(d,d2) and np.array_equal(support,sizes[g2])
        mapping=np.empty(g.max()+1,int)
        mapping[g]=g2
        assert np.array_equal(mapping[g],g2) and len(np.unique(mapping))==len(mapping)
        np.testing.assert_allclose(den,norm[7:-7],rtol=1.e-12,atol=1.e-12)
    print('Passed duration boundaries, exact ties, exhaustive endpoint tests and all 257 graph checks.',flush=True)

def compare(first,second):
    used=first['label'][:,0]>=0
    for field in second:
        ix=used if field in ('time','num') else slice(None)
        if not np.array_equal(first[field][ix],second[field][ix]):
            raise AssertionError(('reader disagreement',field,np.count_nonzero(first[field][ix]!=second[field][ix])))
    assert np.array_equal(first['label'][:,1]>=0,first['why']==0)


def measure(raw):
    _,beam,span,tie=estimate.choose(*estimate.endpoints(raw))
    result=estimate.read_at(raw,CUTS,beam,span,tie)
    result.update(span=span,beam=beam,tie=tie)
    compare(result,cross_reader.read(raw,CUTS))
    result['adapt']=result['label'][:,0]
    result['label']=result['label'][:,1]
    result['span']=span.astype('i2')
    result['beam']=beam.astype('i1')
    return result


def task(job):
    split,i=job
    base,pulse,truth,rng=scenes.background(split,i)
    # Blind both readers to conditions and scene ordering. Reassemble only after reading.
    records={}
    for index in rng.permutation(36):
        d,j=divmod(index,12)
        raw=scenes.windows(base[j],pulse,truth[d],split=='dev')
        perm=rng.permutation(30)
        answers=measure(raw[perm])
        if split=='dev' and index==i:
            single=[measure(raw[[m]]) for m in range(30)]
            for name in answers:
                assert np.array_equal(np.concatenate([s[name] for s in single]),answers[name][np.argsort(perm)])
        for name,val in answers.items():
            if name not in records:
                records[name]=np.empty((3,12)+val.shape,dtype=val.dtype)
            records[name][d,j,perm]=val
    records['truth']=truth.astype('i2')
    return records


def inputs():
    files=('study.py','estimate.py','cross_reader.py','scenes.py','plan.md')
    return ''.join(sha256(Path(f).read_bytes()).hexdigest()+'  '+f+'\n' for f in files)


def run(split):
    frozen=inputs()
    print(sys.version, 'numpy',np.__version__,'scipy',scipy.__version__,flush=True)
    if split=='dev':
        unit()
    else:
        assert Path('dev.sha256').read_text()==frozen
    start=time.monotonic()
    records=[]
    n=scenes.N[split]
    with Pool(min(5,os.cpu_count() or 1)) as pool:
        for i,rec in enumerate(pool.imap(task,[(split,j) for j in range(n)]),1):
            records.append(rec)
            if i%50==0 or i==n:
                print(split,i,1080*i,'windows matched in',round(time.monotonic()-start,1),'s',flush=True)
    assert frozen==inputs() and len(records)==n
    data={name:np.stack([r[name] for r in records]) for name in records[0]}
    assert data['label'].shape==(n,3,12,30)
    assert not np.any(data['tie'] & (data['label']>=0))
    assert np.array_equal(data['why']==0,data['label']>=0)
    assert np.all(data['num'][data['label']>=0]==1)
    print('Eligible time vectors and map counts checked',int((data['adapt']>=0).sum()))
    np.savez_compressed(split+'.npz',**data)
    if split=='dev':
        Path('dev.sha256').write_text(frozen)


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2 or sys.argv[1] not in scenes.N:
        raise SystemExit('Run python -B study.py dev then python -B study.py test')
    run(sys.argv[1])
