import csv, math, random, statistics
from decimal import Decimal
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parent
with open(ROOT/'gulf-codas.csv',newline='',encoding='utf-8-sig') as f: sound=list(csv.DictReader(f))
with open(ROOT/'gulf-codas-second.csv',newline='',encoding='utf-8-sig') as f: cards=list(csv.DictReader(f))
with open(ROOT/'gulf-codas-hours.csv',newline='',encoding='utf-8-sig') as f: encounter={r['hour']:r['encounter'] for r in csv.DictReader(f)}
bykey={}
for r in sound:
    k=(r['hour'],format(float(r['start']),'.4f'),int(r['clicks']))
    if k in bykey: raise SystemExit('duplicate sound key '+str(k))
    bykey[k]=r
eligible=[]
for c in cards:
    if c['what']!='loud' or int(c['clicks']) not in [4,5] or int(c['yes']) not in [0,2]: continue
    t=float(c['start'])
    if t<120 or t>=3480 or c['hour'].startswith('2018-07-07'): continue
    k=(c['hour'],format(t,'.4f'),int(c['clicks']))
    if k not in bykey: raise SystemExit('missing card key '+str(k))
    r=bykey[k]
    if r['kind']!='coda': continue
    tokens = r['gaps_ms'].split()
    gaps=tuple(map(float,tokens))
    motif=(len(gaps)==3 and 36<=gaps[0]<=65 and 215<=gaps[1]<=300 and 170<=gaps[2]<=290)
    eligible.append({'id':c['card'],'v':int(c['yes']),'h':c['hour'],'e':encounter[c['hour']], 'n':int(c['clicks']), 'lev':float(r['level_db']), 'm':motif,'g':gaps,'tokens':tokens})
strata=defaultdict(lambda:{0:[],2:[]})
for r in eligible:strata[(r['h'],r['n'],int(r['lev']//3),r['m'])][r['v']].append(r)
pairs=[]
for group in strata.values():
    candidates=[]
    for a in group[0]:
        for b in group[2]: candidates.append((abs(a['lev']-b['lev']),a['id'],b['id'],a,b))
    candidates.sort(key=lambda z:z[:3]); ua=set();ub=set()
    for _,ai,bi,a,b in candidates:
        if ai not in ua and bi not in ub: pairs.append((a,b));ua.add(ai);ub.add(bi)
pairs.sort(key=lambda p:(p[0]['h'],p[0]['id'],p[1]['id']))
def score(r): return sum(round(x)==x for x in r['g'])/len(r['g'])
vals=[score(a)-score(b) for a,b in pairs]
print('independent pairs',len(pairs),'eligible',len(eligible))
if not pairs: raise SystemExit('no pairs')
byenc=defaultdict(list); byhour=defaultdict(list); bydate=defaultdict(list)
for (a,b),d in zip(pairs,vals):byenc[a['e']].append(d);byhour[a['h']].append(d);bydate[a['h'][:10]].append(d)
mean=statistics.mean(vals); rnd=random.Random(20261223); ids=list(byenc); boot=[]
for _ in range(10000):
    z=[]
    for j in range(len(ids)): z.extend(byenc[rnd.choice(ids)])
    boot.append(statistics.mean(z))
boot.sort()
print(f'independent diff={mean:.6f} CI95={boot[249]:.6f},{boot[9749]:.6f}')
print('per-hour counts',[(h,len(v)) for h,v in sorted(byhour.items())])
print('largest-hour omitted',statistics.mean(d for a,b in pairs if a['h']!=max(byhour,key=lambda h:len(byhour[h])) for d in [score(a)-score(b)]))
used={r['id'] for p in pairs for r in p}
print('unmatched',len(eligible)-2*len(pairs),','.join(r['id'] for r in eligible if r['id'] not in used))
for a,b in pairs: print('pair',a['id'],b['id'],a['h'],f'{score(a)-score(b):+.6f}')

for key, groups in (("hour", byhour), ("date", bydate)):
    for group, differences in sorted(groups.items()):
        print(f"{key} {group} pairs={len(differences)} difference={statistics.mean(differences):+.6f}")


def integer_milliseconds(token):
    value = Decimal(token)
    return value == value.to_integral_value()


counts = defaultdict(lambda: [0, 0, 0])
for row in eligible:
    integer = sum(integer_milliseconds(token) for token in row["tokens"])
    scopes = ["all_eligible"]
    if row["id"] not in used:
        scopes.append("unmatched_only")
    for scope in scopes:
        total = counts[scope, row["v"]]
        total[0] += 1
        total[1] += integer
        total[2] += len(row["tokens"])
for scope in ("all_eligible", "unmatched_only"):
    for vote, label in ((0, "rejected"), (2, "positive")):
        calls, whole, gaps = counts[scope, vote]
        print(f"{scope} {label} calls={calls} whole_ms={whole}/{gaps}")

short = 0
whole = 0
gaps = 0
for row in sound:
    if row["kind"] != "coda" or row["clicks"] not in ("4", "5"):
        continue
    short += 1
    for token in row["gaps_ms"].split():
        whole += integer_milliseconds(token)
        gaps += 1
print(f"all_four_five_click_codas calls={short} whole_ms={whole}/{gaps}")
for pair in pairs:
    for row in pair:
        matches = [token for token in row["tokens"] if integer_milliseconds(token)]
        if matches:
            print(f"matched_whole_ms card={row['id']} gaps_ms=" + ",".join(matches))
