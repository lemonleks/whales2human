"""Full numerical replay from pinned files in a clean, fresh output directory."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

HERE=Path(__file__).resolve().parent


def execute(args):
    root,late,early,raw,out=(x.resolve() for x in (args.root,args.late,args.early,args.osf,args.out))
    if any((p/'.git').exists() for p in out.parents) or out.is_relative_to(HERE) or out.is_relative_to(root):
        raise ValueError('Use a new directory outside the checkout')
    out.mkdir(mode=0o700)
    log=out/'steps.log'
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',
             MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
    py=[sys.executable,'-IB','-Werror']
    all_start=time.monotonic()
    with tempfile.TemporaryDirectory(prefix='cue-audit-',dir=out) as temp:
        tmp=Path(temp)
        def cmd(key,argv,dst=None,src=None):
            start=time.monotonic()
            with log.open('ab') as err:
                err.write(('--- '+key+' ---\n').encode())
                err.flush()
                stdout=dst.open('xb') if dst else err
                stdin=src.open('rb') if src else subprocess.DEVNULL
                try:
                    subprocess.run(argv,cwd=HERE,env=env,stdin=stdin,stdout=stdout,stderr=err,check=True)
                finally:
                    if dst:stdout.close()
                    if src:stdin.close()
            print(key,round(time.monotonic()-start,2),'s',flush=True)
        def run(name,script,*paths):
            cmd(name,[*py,script+'.py',*paths],out/(name+'.json'))
        cmd('tests',[*py,'-m','unittest','discover','-s','.','-p','test_*.py','-v'])
        run('primary','study',root,late)
        run('placements','placements',root,late)
        if args.quick:
            print('Primary replay only. Full-grid and transport checks not requested.')
            return
        run('transport','transport',root,late,early)
        run('clocks','clock_data',root,late,early,raw)
        for name in ('grid','drop','cross','continuous'):
            cmd('build '+name,[args.compiler,'-std=c++17','-O3','-ffp-contract=off',
                               '-Wall','-Wextra','-Werror',name+'.cpp','-o',tmp/name])
        for name,path,flags in [('original',late,[]),('late',late,['--codes']),
                                ('early',early,['--earlier'])]:
            cmd('read '+name,[*py,'prepare.py',root,path,*flags],tmp/name)
        cmd('grid',[tmp/'grid','30000','90000'],out/'grid.csv',tmp/'original')
        for name,old,new,lo,hi in [('deletion',44140,44140,30000,90000),
                                   ('deletion2',44022,44022,80459,81179),
                                   ('deletion3',44022,44140,80459,81179)]:
            cmd(name,[tmp/'drop',str(lo),str(hi),str(old),str(new)],out/(name+'.csv'),tmp/'late')
        for name,program,flags in [('cross','cross',[]),('continuum','continuous',[]),
                                   ('blind','cross',['--no-lag'])]:
            cmd(name,[tmp/program,'30000','90000',tmp/'early',tmp/'late',*flags],out/(name+'.csv'))
        run('curve','inspect_grid',out/'grid.csv','--check',root,late)
        run('grid-audit','verify_grid',late,early,raw,out)
        run('subms','submillisecond',late,early,raw,out)
        run('diagnostics','diagnostics',root,late,early,out)
        run('sensitivity','sensitivity',root,late)
        run('clock-joint','clocks_joint',root,late,raw)
        cmd('score checks',[*py,'validate.py',out])
    print('All steps passed in',round(time.monotonic()-all_start,2),'s')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('root','late','early','osf','out'):ap.add_argument(name,type=Path)
    ap.add_argument('--compiler',default='c++')
    ap.add_argument('--quick',action='store_true')
    os.umask(0o077)
    execute(ap.parse_args())
