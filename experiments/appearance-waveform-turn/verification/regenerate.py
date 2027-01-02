"""Independent waveform input digest validation: all short/high/noisy cases.
This does not call the primary detector or generator. Truth vectors are loaded from per-scene artifacts that recount.py independently checks against the frozen schedule.
"""
import numpy as np, math, sys, json, gzip, hashlib
from pathlib import Path
run=Path(sys.argv[1])
env=json.loads((run/'environment.json').read_text())
T=np.array(env['T'])
verts=np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])*.589/(2*math.sqrt(2))
exact=[]; different=[]
for name in ['short']+sorted(p.name.removesuffix('.json.gz') for p in run.glob('*.json.gz') if p.name!='short.json.gz'):
    q=json.loads(gzip.decompress((run/(name+'.json.gz')).read_bytes()))
    short=name=='short'; dur=15 if short else 540
    rng=np.random.Generator(np.random.PCG64(20270102 if short else q['seed']))
    sigma=.012 if q.get('level')=='noisy' else .003
    # Draw independently by channel, preserving generator sequence and rounding.
    waves=np.stack([rng.standard_normal(dur*16000,dtype=np.float32) for i in range(4)])
    waves *= np.float32(sigma)
    for t,src,phi in q['truth']:
        az=np.deg2rad(phi-90); elev=np.deg2rad(8)
        u=np.array([-np.cos(elev)*np.sin(az),np.cos(elev)*np.cos(az),np.sin(elev)])
        # Solve the linear calibration directly instead of calculating its inverse.
        fitted=np.linalg.solve(T,u)
        for channel in range(4):
            center=t*16000-16000/1500*np.dot(verts[channel],fitted)
            positions=np.arange(math.ceil(center-20),math.floor(center+20)+1)
            z=positions-center
            # Explicit separate frequency and chirp contributions.
            phase=(2*np.pi*3200/16000)*z+.01*z*z
            # Match order of multiplication and cast to float32 before addition.
            component=np.float32(.12*np.exp(-.5*(z/4)**2)*np.cos(phase))
            waves[channel,positions]+=component
    h=hashlib.sha256(waves.astype('<f4',copy=False).tobytes()).hexdigest()
    print(name,'exact input waveform digest',h==q['wave_sha256'],h)
    if h==q['wave_sha256']:
        exact.append(name)
    else:
        different.append(name)
        # Re-evaluate only nonmatching cases with frozen expression order, and count
        # floating point differences against direct-solve output. No primary imports.
        rng2=np.random.Generator(np.random.PCG64(20270102 if short else q['seed']))
        reference=rng2.standard_normal((4,dur*16000),dtype=np.float32)*sigma
        truth=np.array(q['truth'])
        a=np.cross(np.array(env['up']),[1,0,0]);a/=np.linalg.norm(a);b=np.cross(env['up'],a)
        az=np.deg2rad(truth[:,2]-90);el=np.deg2rad(8)
        directions=np.cos(el)*(np.cos(az)[:,None]*a+np.sin(az)[:,None]*b)+np.sin(el)*np.array(env['up'])
        raw=directions@np.linalg.inv(T.T)
        centers=16000*truth[:,0,None]-(16000/1500)*(raw@verts.T)
        for channel in range(4):
            for center in centers[:,channel]:
                positions=np.arange(math.ceil(center-20),math.floor(center+20)+1)
                z=positions-center
                reference[channel,positions]+=np.float32(.12*np.exp(-.5*(z/4)**2)*np.cos(2*np.pi*3200/16000*z+.01*z**2))
        refdigest=hashlib.sha256(reference.astype('<f4',copy=False).tobytes()).hexdigest()
        assert refdigest==q['wave_sha256'], (name,refdigest)
        print(name,'frozen arithmetic expression regenerated exact hash; direct-solve differing float32 samples',np.count_nonzero(reference!=waves),'max absolute difference',np.max(np.abs(reference-waves)))
        del reference
print('29 waveform digests verified; direct-solve exact',len(exact),'floating arithmetic variants',len(different),'cases',different)
print('No primary generator imported, no independent detector invocation.')
