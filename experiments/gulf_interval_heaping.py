import csv, math, random, statistics
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def load(name):
    with (ROOT/name).open(newline='',encoding='utf-8-sig') as f: return list(csv.DictReader(f))

def key(r): return (r['hour'],f"{float(r['start']):.4f}",int(r['clicks']))

def motif(r):
    if int(r['clicks'])!=4:return 0
    g=[float(x) for x in r['gaps_ms'].split()]
    return int(len(g)==3 and 36<=g[0]<=65 and 215<=g[1]<=300 and 170<=g[2]<=290)

def match():
    table=load('gulf-codas.csv'); cards=load('gulf-codas-second.csv'); hours={r['hour']:r['encounter'] for r in load('gulf-codas-hours.csv')}
    ix=defaultdict(list)
    for r in table: ix[key(r)].append(r)
    duplicates=[k for k,v in ix.items() if len(v)!=1]
    if duplicates: raise ValueError(f'duplicate detector keys: {duplicates[:5]} ({len(duplicates)})')
    selected=[]; bad=[]
    for c in cards:
        if c['what']!='loud' or int(c['clicks']) not in (4,5) or int(c['yes']) not in (0,2):continue
        s=float(c['start'])
        if not 120<=s<3480 or c['hour'].startswith('2018-07-07'):continue
        m=ix.get(key(c),[])
        if len(m)!=1:bad.append((c['card'],len(m)));continue
        r=m[0]
        if r['kind']!='coda':continue
        selected.append(dict(card=c['card'],vote=int(c['yes']),hour=c['hour'],enc=hours[c['hour']],clicks=int(c['clicks']),level=float(r['level_db']),motif=motif(r),gaps=[float(x) for x in r['gaps_ms'].split()]))
    if len({(r['hour'],f"{float(r['start']):.4f}",int(r['clicks'])) for r in cards if r['what']=='loud' and int(r['clicks']) in (4,5) and int(r['yes']) in (0,2) and 120<=float(r['start'])<3480 and not r['hour'].startswith('2018-07-07')}) != sum(1 for r in cards if r['what']=='loud' and int(r['clicks']) in (4,5) and int(r['yes']) in (0,2) and 120<=float(r['start'])<3480 and not r['hour'].startswith('2018-07-07')): raise ValueError('duplicate candidate card key')
    if bad: raise ValueError(f'bad joins: {bad[:5]} ({len(bad)})')
    strata=defaultdict(lambda:[[],[]])
    for r in selected:
        strata[(r['hour'],r['clicks'],math.floor(r['level']/3),r['motif'])][0 if r['vote']==0 else 1].append(r)
    pairs=[]
    for k,(neg,pos) in strata.items():
        candidates=sorted((abs(a['level']-b['level']),a['card'],b['card'],a,b) for a in neg for b in pos)
        useda=set();usedb=set()
        for _,_,_,a,b in candidates:
            if a['card'] not in useda and b['card'] not in usedb:
                useda.add(a['card']);usedb.add(b['card']);pairs.append((a,b))
    pairs.sort(key=lambda p:(p[0]['hour'],p[0]['card'],p[1]['card']))
    return selected,pairs

def q(r): return sum(abs(x-round(x))<1e-9 for x in r['gaps'])/len(r['gaps'])


def review_counts(rows, pairs, used):
    """Describe the exported gaps without changing the frozen paired comparison."""
    for scope, records in (("all_eligible", rows),
                           ("unmatched_only", [r for r in rows if r["card"] not in used])):
        for vote, label in ((0, "rejected"), (2, "positive")):
            selected = [row for row in records if row["vote"] == vote]
            gaps = [gap for row in selected for gap in row["gaps"]]
            whole = sum(gap.is_integer() for gap in gaps)
            print(f"{scope} {label} calls={len(selected)} whole_ms={whole}/{len(gaps)}")

    short_codas = [row for row in load("gulf-codas.csv")
                   if row["kind"] == "coda" and int(row["clicks"]) in (4, 5)]
    gaps = [float(gap) for row in short_codas for gap in row["gaps_ms"].split()]
    whole = sum(gap.is_integer() for gap in gaps)
    print(f"all_four_five_click_codas calls={len(short_codas)} whole_ms={whole}/{len(gaps)}")
    for pair in pairs:
        for row in pair:
            integers = [f"{gap:.1f}" for gap in row["gaps"] if gap.is_integer()]
            if integers:
                print(f"matched_whole_ms card={row['card']} gaps_ms=" + ",".join(integers))


def main():
    rows,pairs=match(); print('eligible',len(rows),'positive',sum(r['vote']==2 for r in rows),'rejected',sum(r['vote']==0 for r in rows),'pairs',len(pairs))
    if not pairs: print('under-supported'); return
    dif=[q(a)-q(b) for a,b in pairs]
    hrs=defaultdict(list); dates=defaultdict(list); enc=defaultdict(list)
    for (a,b),d in zip(pairs,dif): hrs[a['hour']].append(d); dates[a['hour'][:10]].append(d); enc[a['enc']].append(d)
    mean=statistics.mean(dif)
    rng=random.Random(20261223); ids=list(enc); boot=[]
    for _ in range(10000):
        sampled=[rng.choice(ids) for _ in ids]
        vals=[v for i in sampled for v in enc[i]]
        boot.append(statistics.mean(vals))
    boot.sort(); ci=(boot[249],boot[9749])
    print(f'Q positive={statistics.mean(q(b) for a,b in pairs):.6f} rejected={statistics.mean(q(a) for a,b in pairs):.6f} difference={mean:.6f} CI95={ci[0]:.6f},{ci[1]:.6f}')
    print('dates',len(dates),'hours',len(hrs),'encounters',len(enc),'date diffs',','.join(f'{k}:{statistics.mean(v):+.4f}/{len(v)}' for k,v in sorted(dates.items())))
    for hour, values in sorted(hrs.items()):
        print(f"hour {hour} pairs={len(values)} difference={statistics.mean(values):+.6f}")
    top=max(hrs,key=lambda k:len(hrs[k])); left=[d for (a,b),d in zip(pairs,dif) if a['hour']!=top]
    print('largest_hour',top,len(hrs[top]),'leaveout',statistics.mean(left) if left else float('nan'))
    used={r['card'] for p in pairs for r in p}
    print('unmatched',len(rows)-2*len(pairs),','.join(r['card'] for r in rows if r['card'] not in used))
    print('pairs (rejected positive d)')
    for (a,b),d in zip(pairs,dif): print(a['card'],b['card'],a['hour'],f'{q(a):.3f}',f'{q(b):.3f}',f'{d:+.3f}')
    review_counts(rows, pairs, used)
    if len(pairs)<15 or len(hrs)<5 or len(dates)<3: print('VERDICT under-supported')
    elif ci[0]>0 and mean>=.10: print('VERDICT candidate coarse heaping signature supported in selected calls')
    elif ci[1]<=0: print('VERDICT predicted signature not observed')
    else: print('VERDICT inconclusive')
if __name__=='__main__':main()
