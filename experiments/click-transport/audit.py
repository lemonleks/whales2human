"""T-5049. Run private copies of the nine pinned parent programs, without editing the parents."""
import csv
import io
import sys
import json
import runpy
from contextlib import redirect_stdout
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from traceback import extract_tb

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from transport import panels, transfer, PINS

STUDIES=['direct-coverage','ray-curvature','clock-free-ray','smooth-source','direct-worlds',
         'emission-schedule','attached-source','focal-radius','axis-tolerance']


def attempt(title,fn,*args):
    # Supply a failed check's source line, never a source reading.
    try:
        with redirect_stdout(io.StringIO()):
            fn(*args)
    except AssertionError as e:
        frame=extract_tb(e.__traceback__)[-1]
        print(title,'stopped',Path(frame.filename).name,frame.lineno)
    else:
        print(title,'verified')


def read(folder,file):
    return json.loads((folder/(file+'.json')).read_text())


def run(root):
    for line in (HERE/'parents.sha256').read_text().splitlines():
        h,path=line.split()
        assert sha256((root/path).read_bytes()).hexdigest()==h,path
    for name,mode,data,links,rows,hist,sets in panels(root,controls=False):
        m,pool,s=sets[1]
        if name=='original':
            base=m
        mapping,_=transfer(base,m,1)
        size=len(m)
        count=s['links']
        focal=70 if name=='original' else 71
        print('===',name,'series',count,'pairs',size,'focal',focal)
        with TemporaryDirectory() as tmp:
            d=Path(tmp)
            (d/'s19a.csv').write_text(data)
            with (d/'pairs.csv').open('w') as f:
                print('table,tag,line,other_tag,other_line',file=f)
                for a,b in links:
                    print(f'S19A,sw090a,{a},sw090b,{b}',file=f)
            for mat in ('sw15_090aprh10.mat','sw15_090bprh10.mat'):
                (d/mat).symlink_to((root/mat).resolve())
            for study in STUDIES:
                source=root/'experiments'/study
                folder=d/study
                folder.mkdir()
                for line in (HERE/'parents.sha256').read_text().splitlines():
                    rel=Path(line.split()[1])
                    if rel.parent.name!=study or rel.suffix!='.py':
                        continue
                    file=rel.name
                    code=(root/rel).read_text()
                    if file in ('sample.py','marks.py'):
                        for ident in ('s19a.csv','pairs.csv'):
                            code=code.replace(PINS[ident],sha256((d/ident).read_bytes()).hexdigest())
                        code=code.replace('42, 226',f'{count}, {size}').replace('p.marks) == 70',f'p.marks) == {focal}')
                    if study=='attached-source' and file=='verify.py':
                        code=code.replace('== 226 and len(signs) == 70',f'== {size} and len(signs) == {focal}')
                    if study=='axis-tolerance':
                        if file=='inputs.py':
                            code=code.replace('057628b6cb74bec979dd2ea1502aefc3b7a6ac8cb202ad96fe4cd23a3cebdc89',
                                  sha256((d/'attached-source/sample.py').read_bytes()).hexdigest())
                        code=code.replace('len(errors)==70 and len(times)==226',f'len(errors)=={focal} and len(times)=={size}')
                    (folder/file).write_text(code)
                for key in ('sample','model','geometry','obstruction'):
                    sys.modules.pop(key,None)
                sys.path.insert(0,str(folder))
                load=lambda p:runpy.run_path(str(folder/(p+'.py')))
                if study in STUDIES[:3]:
                    both=list(load('marks')['rebuild'](d))
                    assert all(a[:2]==b[:2] for a,b in zip(both,sets,strict=True))
                    if study=='direct-coverage':
                        mod=load('coverage')
                        states=mod['states_for'](m,pool,mod['pressure'](d),5,0,False)[1]
                        bad=mod['conflicts'](states,5)
                        impossible=sum((len(states[i])-1,len(states[j])-1) in v for (i,j),v in bad.items())
                        print(study,'full-window obstructions',impossible)
                        if not impossible:
                            sol,_=mod['solve'](states,bad)
                            assert all((sol[i],sol[j]) not in b for (i,j),b in bad.items())
                            print('minimum',sum(x[k][0] for k,x in zip(sol,states)))
                    if study=='ray-curvature':
                        mod=load('exclude')
                        t,y,u=mod['coordinates'](m)
                        L,_=mod['limits'](5,2)
                        print(study,'speed edges',sum(abs(y[i]-y[j])*L.denominator>
                              L.numerator*abs(t[i]-t[j])+2*u*L.denominator for i,j in combinations(range(size),2)))
                    if study=='clock-free-ray':
                        mod=load('speed')
                        a,b,u,*_=mod['lists'](m)
                        x,y,*_=mod['profile'](a,b,u)
                        print(study,'no loss m/s',mod['speed'](mod['score'](x,y,True)))
                    continue
                if study=='axis-tolerance':
                    for sign in (-1,1):
                        attempt(study+' '+str(sign),load('verify')['check'],d,source/f'cert{sign}.json')
                    continue
                mod=load('sample')
                p=list(mod['samples'](d))[-1]
                if study=='emission-schedule':
                    assert [((a,i,b,j),x,y) for z in p.events for (a,i),(b,j) in [z.row] for x,y in [z.t]]==m
                    ver=load('verify')
                    problem=ver['Problem'](p.events)
                    for use in ('counts','mapped'):
                        z=read(source,'schedules')[2]
                        if use=='mapped':
                            for side in 'AB':
                                z[side]=[mapping[k] for k in z[side]]
                        attempt(study+' '+use,ver['verify'],problem,z)
                    continue
                assert [((a,i,b,j),x,y) for (x,a,i),(y,b,j) in p.marks]==m
                if study in ('direct-worlds','smooth-source'):
                    for use in ('counts','mapped'):
                        if study=='smooth-source':
                            fn=load('verify')['certify']
                            tests=[('2173-14',(5,2)),('2173-15',(5,2))]
                        else:
                            fn=load('proof')['verify']
                            tests=[('2173',()),('2173-third',())]
                        for file,args in tests:
                            w=read(source,file)
                            if use=='mapped':
                                w['returns']=[[mapping[i] for i in side] for side in w['returns']]
                            attempt(' '.join([study,file,use]),fn,p,w,*args)
                else:
                    p,positive=mod['selected'](d)
                    fn=load('verify')['verify']
                    for file,r in [('direct',5),('echo',3)]:
                        w=read(source,file)
                        args=(r,) if study=='attached-source' else ()
                        attempt(study+' '+file,fn,p,positive,w,*args)


if __name__=='__main__':
    if not __debug__: raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
