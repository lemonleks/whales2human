"""Second program for the main row, written from plan.md, sharing no code with loss.py.
Usage: python3 -I recount.py PHOTOS.xlsx report.txt"""
import re, sys, zipfile
from statistics import mean, stdev
z = zipfile.ZipFile(sys.argv[1])
text = [''.join(re.findall(r'<t[^>]*>([^<]*)</t>', x)) for x in re.findall(r'<si>(.*?)</si>', z.read('xl/sharedStrings.xml').decode(), re.S)]
meet = {}
for row in re.findall(r'<row [^>]*>(.*?)</row>', z.read('xl/worksheets/sheet1.xml').decode(), re.S)[1:]:
    c = {a: (text[int(v)] if 't="s"' in rest else v) for a, rest, v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*)><v>([^<]*)</v>', row)}
    meet.setdefault((c['A'], int(float(c['B'])), c['E']), set()).add(c['C'])
fam = {}
page = open(sys.argv[2], encoding='utf-8').read()
page = page[page.index('Summary table of the 23'):]
for line in page.splitlines():
    w = line.split()
    if len(w) > 5 and re.fullmatch(r'CR\d+(/CR\d+)?', w[0]) and re.fullmatch(r'20\d\d-20\d\d', w[1]):
        fam[w[0]] = {x.strip(',') for x in w[3:-2]} - {'CR124'}
        if len(fam) == 23:
            break
home = {i: f for f, m in fam.items() for i in m}
movers = {'CR116', 'CR154', 'CR207'}
seen = {i: sorted({d for (_, d, _), w in meet.items() if i in w}) for i in home}
lost = {f: [] for f in fam}
for f, m in fam.items():
    for i in m - movers:
        if not seen[i]:
            continue
        first, last = seen[i][0], seen[i][-1]
        rest = {d for j in m if j != i for d in seen[j]}
        k = sum(d > last for d in rest)
        while_alive = {d for d in rest if first <= d <= last}
        p = len(while_alive & set(seen[i])) / len(while_alive) if while_alive else 0
        if k >= 5 and (1 - p) ** k < .01 and last - first >= 365:
            lost[f].append(last)
def days(f, who, lo, hi, place):
    d = {}
    for (_, t, pl), w in meet.items():
        if pl == place and lo < t <= hi and w & who:
            d.setdefault(t, []).append(len({home[i] for i in w if i in home} - {f}))
    return [mean(x) for x in d.values()]
def sides(f, a, b):
    who = {i for i in fam[f] - movers if seen[i] and any(a - 730 < d <= a for d in seen[i]) and seen[i][-1] > b}
    return {p: (days(f, who, a - 730, a, p), days(f, who, b, b + 730, p)) for p in ('Vessel', 'Shore')}
enough = lambda x: all(sum(len(x[p][k]) for p in x) >= 8 for k in (0, 1))
votes = []
for f in fam:
    ep = []
    for t in sorted(lost[f]):
        if ep and t - ep[-1][1] <= 730: ep[-1][1] = t
        else: ep.append([t, t])
    v = []
    for a, b in ep:
        me = sides(f, a, b)
        if not enough(me): continue
        them = [x for x in (sides(g, a, b) for g in fam if g != f and not any(a - 730 < t <= b + 730 for t in lost[g])) if enough(x)]
        if len(them) < 3: continue
        up = down = 0
        for p in me:
            step = lambda x: mean(x[p][1]) - mean(x[p][0])
            ok = [x for x in them if min(map(len, x[p])) >= 3]
            if min(map(len, me[p])) >= 3 and len(ok) >= 3:
                w = 1 / (1 / len(me[p][0]) + 1 / len(me[p][1]))
                up += w * (step(me) - mean(map(step, ok))); down += w
        if down: v.append(up / down)
    if v:
        votes.append(mean(v)); print(f, len(v), '%+.4f' % mean(v))
half = max(1.645 * .22, 1.25 * 1.782 * stdev(votes) / len(votes) ** .5)
print(len(votes), 'families, plain %+.4f, corrected %+.4f (%+.4f to %+.4f)' % (mean(votes), mean(votes) - .08, mean(votes) - .08 - half, mean(votes) - .08 + half))
