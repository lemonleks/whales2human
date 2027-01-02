"""Exploratory known-depth trilateration. Reference horizontal coordinates used only after solving."""
from surveys import prepare,BIN,HERE
import numpy as np
from scipy.optimize import least_squares
from pathlib import Path
import sys,csv,subprocess

def solve(tx,rx,z,tt,c):
    mid=(tx+rx)/2
    A=2*(mid[1:,:2]-mid[0,:2])
    if np.linalg.cond(A)>100: return ''
    b=(mid[:,:2]**2).sum(1)+(mid[:,2]-z)**2-(tt*c/2)**2
    start=np.linalg.solve(A,b[1:]-b[0])
    def residual(xy):
        point=np.r_[xy,z]
        return np.linalg.norm(tx-point,axis=1)+np.linalg.norm(rx-point,axis=1)-tt*c
    fit=least_squares(residual,start)
    return fit.x if fit.success else ''

import tempfile
def calibrated(source,data):
    return subprocess.run([BIN,'calibrate',source],input=data,text=True,
                          capture_output=True,check=True).stdout

def profile_fit(tx,rx,z,tt,start,sources):
    # Update each shot's effective speed from the ray at the current solution.
    # Use the same starting point for both profiles, with no station XY input.
    pts=np.repeat(start[None,:],2,axis=0)
    for _ in range(6):
        p=np.column_stack([pts,[z,z]])
        ranges=lambda a:np.linalg.norm(a[None,:,:2]-pts[:,None,:],axis=2)
        lengths=lambda a:np.linalg.norm(a[None,:,:]-p[:,None,:],axis=2)
        rows=np.stack([np.broadcast_to(-tx[:,2],(2,3)),np.full((2,3),-z),ranges(tx),
                       np.broadcast_to(-rx[:,2],(2,3)),ranges(rx)],axis=2)
        data=''.join(' '.join(map(str,r))+'\n' for r in rows.reshape(-1,5))
        native=np.fromstring(subprocess.check_output([BIN,'calibrate',sources[0],'predict=1'],
                             input=data,text=True),sep=' ').reshape(2,3)
        speeds=(lengths(tx)+lengths(rx))/native*np.array([1,sources[1]])[:,None]
        new=[solve(tx,rx,z,tt,c) for c in speeds]
        if any(isinstance(x,str) for x in new): break
        if np.max(np.abs(new-pts))<1e-4: return new
        pts=np.array(new)
    return ['','']

def run(path):
    opts,prof,_,_,v,n,tx,rx,mt=prepare(path)
    with tempfile.TemporaryDirectory() as tmp:
        file=Path(tmp)/'native'
        file.write_text(''.join(r['depth']+' '+r['speed']+'\n' for r in prof))
        yield from stations(path,opts,v,n,tx,rx,mt,'water='+str(file),float(prof[0]['speed']))

def stations(path,opts,v,n,tx,rx,mt,source,first):
    for j,point in enumerate(np.unique(mt,axis=0)):
        same=(mt==point).all(1)
        train=v[:n][~same[:n],1:]
        if len(train)<3: raise ValueError(path)
        data=''.join(' '.join(map(str,r))+'\n' for r in train)
        speed=float(calibrated('speed=1500',data).split()[1])
        factor=float(calibrated(source,data).split()[1])/first
        idx=np.flatnonzero(same & (np.arange(len(v))>=n))
        # Five disjoint triples spread across the later observations.
        assert len(idx)>=15
        for k,i in enumerate(idx[np.linspace(0,len(idx)-1,15,dtype=int)].reshape(3,5).T):
            row=[path.parent.name,opts['Obs-parameter']['Campaign'],j,k,round(speed,5)]
            args=tx[i],rx[i],point[2],v[i,1]
            fixed,fit=[solve(*args,c) for c in [1500,speed]]
            profiles=['',''] if isinstance(fit,str) else profile_fit(*args,fit,(source,factor))
            for xy in [fixed,fit,*profiles]:
                row.append('' if isinstance(xy,str) else round(float(np.linalg.norm(xy-point[:2])),5))
            yield row

if __name__=='__main__':
    rows=[r for arg in sys.argv[1:] for p in sorted((Path(arg)/'initcfg').glob('*/*.ini')) for r in run(p)]
    with (HERE/'regional.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow('site campaign station triple speed fixed_m fitted_m profile_m profile_fit_m'.split())
        w.writerows(rows)
    for site in ['MYGI','TOS2','SAGA','all']:
        group=[r for r in rows if r[0]==site or site=='all']
        errors=np.array([r[-4:] for r in group if '' not in r[-4:]])
        print(site,len(group),len(errors),np.percentile(errors,[50,90],axis=0))
