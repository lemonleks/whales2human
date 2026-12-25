import pandas as pd,glob
P={'a2':-.0050589,'a6':-.020231,'b1':-4.866237}
for t in('a2','a6','b1','b1stop','b1cap'):
    for c in('zero','q1m1','q.5m1','q1m4','real'):
        try:d=pd.read_csv(f'{t}-{c}.csv')
        except FileNotFoundError: continue
        q=d.stat.quantile([.025,.975]).round(4).tolist()
        print(f"{t:7}{c:6} n{len(d)} pass {d['pass'].mean():.3f} alt {d.alt.mean():.3f} surv {d.survive.mean():.3f} s2 {d.survive2.mean():.3f} core {d.core.mean():.3f} <=pub {(d.stat<=P[t[:2]]+5e-9).mean():.3f} med {d.stat.median():.5f} {q} chg {d.chg.mean():.4f} chg2 {d.chg2.mean():.4f} touch {d.touched.mean():.3f} sup {d.support.mean():.3f} n {d.n.mean():.0f} cue {d.cuen.mean():.0f} dup {d.draw.duplicated().sum()}")
