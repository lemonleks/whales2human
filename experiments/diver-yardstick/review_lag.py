"""Reviewer: does the planned rule find groups in step if they move closer together than the plan supposed (up to 2 minutes)? 24 made-up seas each.

    python -I review_lag.py INPUTS
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, yardstick as y, warnings; warnings.filterwarnings("ignore")
Z,X=y.ziphius(sys.argv[1]); y.window(Z,48)
F=y.prepare([w for w in Z if w.group in y.FRESH])
for lag in (0,1,2):
    P=[]
    for i in range(24):
        rng=np.random.default_rng(1000*lag+i)
        V=y.couple(y.world(F,rng),rng,1.0,48,lag)
        try: r=y.measure(V,rng,99,200,150.0); P.append((r["cases"],r["gain"],r["p"]))
        except Exception as e: P.append((0,np.nan,1)); print(lag,i,repr(e)[:80])
    P=np.array(P,float); print("all in step, ends moved by up to",lag,"min: mean cases %.0f, gain median %.1f, passes p<=.025 and gain>=10: %.0f%% of %d"%(P[:,0].mean(),np.nanmedian(P[:,1]),100*np.mean((P[:,2]<=.025)&(P[:,1]>=10)),len(P)),flush=True)
