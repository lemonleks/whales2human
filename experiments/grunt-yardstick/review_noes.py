"""Reviewer: what the 24 whale tests of noes.csv counted themselves. Yes-counts with the cue read by hand from their pages.
python -I review_noes.py noes.csv     needs scipy"""
import csv,sys,math
import numpy as np
from scipy.stats import fisher_exact
yes={'T-368':30,'F05':0,'T-131':192,'T-11':12,'T-179':85,'T-53':24,'T-420':93,'T-38':20,'T-403':11,'T-51':29,'T-156':94,'T-372':44,'T-191':4,'T-31':148,'T-335':14,'T-386':32,'T-426':7,'T-500':3,'T-641':65,'T-211':8,'T-1317':48,'T-1832':7,'T-2637':492,'T01':0}
T=list(csv.DictReader(open(sys.argv[1])))
o0=0
for x in T:
    a,n,b,m=yes[x['test']],int(x['with_cue']),int(x['without_cue_yes']),int(x['without_cue'])
    up=fisher_exact([[a,n-a],[b,m-b]],'greater')[1]; dn=fisher_exact([[a,n-a],[b,m-b]],'less')[1]
    f=(a+b)/(n+m); z=(a/n-b/m)/math.sqrt(f*(1-f)*(1/n+1/m))
    lo=math.log((a+.5)*(m-b+.5)/((n-a+.5)*(b+.5))); se=math.sqrt(1/(a+.5)+1/(n-a+.5)+1/(b+.5)+1/(m-b+.5))
    ci=(math.exp(lo-1.96*se),math.exp(lo+1.96*se))
    print(f"{x['test']:7s}{x['page']:22s} units {x['units']:>3s} {a}/{n} v {b}/{m} odds {math.exp(lo):.2f} ({ci[0]:.2f}-{ci[1]:.2f}) z {z:+.2f} fisher up {up:.4f} down {dn:.4f}", 'NOTICED' if abs(z)>1.645 else '', 'excl4.53' if ci[1]<4.53 else 'NOT excl 4.53', 'excl .30' if ci[0]>.30 else 'NOT excl .30', 'FEW' if int(x['units'])<=4 else '')
few=[x['test'] for x in T if int(x['units'])<=4]
print('smallest possible one-sided p when the signs of whole dates or tag pairs are flipped is 1 in 2^units: above .05 for', len(few), few)
