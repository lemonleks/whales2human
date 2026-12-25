"""Reviewer's own count, written from the text of plan.md. Shares no code with order.py or history.py.

  python3 -I check.py REPO [push-folder]      standard library only, a full clone, about a minute
"""
import collections
import hashlib
import json
import os
import posixpath
import random
import re
import subprocess
import sys

AT = 'b580d8eb2527f088c333d60c51e80f9ffa6bb1bc'
REPO = sys.argv[1]
TREES = ['experiments', 'theories', 'discoveries']
FOUR = {'experiments/README.md', 'theories/current/README.md', 'theories/failed/README.md', 'discoveries/README.md'}
GOOD = set('output outputs out result results score scores summary real decisions final verdict predictions contrasts'.split())
BAD = set('''plan planted made synthetic simulation simulated power worlds rehearsal dry demo test tests trial expected development
pilot design gate calibration input inputs manifest after check checks posthoc review recount audit attack verify control controls'''.split())
FAKE = re.compile(r'made[ -]up|synthetic|simulated|planted|dry[ -]run|self-?test', re.I)
OPEN = re.compile(r'no results? yet|not (?:yet )?scored yet|not yet scored|proposed and untested|untested proposal|'
                  r'has not been (?:run|scored)|nothing (?:is |was )?(?:scored|run) yet|status\W+(?:planned|proposed)', re.I)
# "and the like" in the plan is open. WIDE adds the wordings of three pages that say they have no answer yet.
WIDE = re.compile(r'blocked\s+on\s+data|nothing\s+counted', re.I)


def git(*a, inp=None):
    return subprocess.run(['git', '-C', REPO, '-c', 'core.quotepath=off', *a], input=inp, capture_output=True, check=True).stdout


# the graph: number commits parents first, keep the ancestors of each as one long integer
num, sha, par, atime, anc, title = {}, [], [], [], [], []
for row in git('rev-list', '--topo-order', '--reverse', '--parents', AT).decode().split('\n'):
    if row:
        c, *p = row.split()
        num[c] = len(sha)
        sha.append(c)
        par.append([num[x] for x in p])
        a = 0
        for x in par[-1]:
            a |= anc[x] | 1 << x
        anc.append(a)
meta = dict(x.split('\t', 1) for x in git('log', AT, '--format=%H%x09%at%x09%an%x09%s').decode('utf8', 'replace').split('\n') if x)
meta = {num[k]: v.split('\t', 2) for k, v in meta.items()}


def older(a, b):
    return anc[b] >> a & 1


def root(cs):
    top = [c for c in set(cs) if not any(older(d, c) for d in cs)]
    return min(top, key=lambda c: (int(meta[c][0]), c))


# every version of every file
vers, born = collections.defaultdict(list), collections.defaultdict(list)
for opts in (['--no-merges', '-M50%'], ['--merges', '-c', '--no-renames']):
    cur = None
    for row in git('log', AT, '--full-history', '--raw', '--no-abbrev', '--format=commit %H', *opts, '--', *TREES).decode('utf8', 'replace').split('\n'):
        if row.startswith('commit '):
            cur = num[row[7:]]
        elif row[:1] == ':':
            info, *names = row.split('\t')
            f = info.split()
            k = len(info) - len(info.lstrip(':'))
            blob, st = f[2 * k + 1], f[-1]
            if blob.strip('0'):
                vers[names[-1]].append((cur, blob))
                if st[0] == 'R':
                    born[names[-1]].append((cur, names[0]))
                elif not st.strip('A'):
                    born[names[-1]].append((cur, None))

for v in vers.values():
    v.sort(key=lambda x: x[0])


def birth(path, cap=None, deep=0):
    b = [x for x in born[path] if cap is None or older(x[0], cap)]
    if not b:
        return None
    c = root([x[0] for x in b])
    was = [w for d, w in b if d == c and w]
    if was and deep < 10:
        e = birth(was[0], c, deep + 1)
        return c if e is None else e
    return c


tree = [x for x in git('ls-tree', '-r', '--name-only', AT, '--', *TREES).decode().split('\n') if x]
now = {}
for x in git('ls-tree', '-r', AT, '--', *TREES).decode().split('\n'):
    if x:
        now[x.split('\t')[1]] = x.split()[2]
low = lambda s: s.lower().replace('_', '-')

# studies
plan, files = {}, collections.defaultdict(list)
flat = [f for f in tree if re.fullmatch(r'experiments/[^/]+', f)]
for f in flat:
    n = low(f[12:])
    if n.endswith('-plan.md'):
        plan.setdefault(n[:-8], f)
flatnames = sorted(plan, key=len, reverse=True)
for f in flat:
    n = low(f[12:])
    for s in flatnames:
        if n.startswith(s) and n[len(s)] in '.-':
            files[s].append(f)
            break
for f in tree:
    m = re.fullmatch(r'experiments/([^/]+)/(.+)', f)
    if m and low(m[2]) == 'plan.md':
        plan[m[1] + '/'] = f
for f in tree:
    m = re.fullmatch(r'experiments/([^/]+)/.+', f)
    if m and m[1] + '/' in plan:
        files[m[1] + '/'].append(f)


def output(s, f):
    b = low(posixpath.basename(f))
    m = re.fullmatch(r'(.+)\.(txt|csv|json|tsv|out)', b)
    if not m:
        return False
    if m[1] == s:
        return True
    core = m[1][len(s) + 1:] if m[1].startswith(s + '-') else m[1]
    w = set(re.findall('[a-z0-9]+', core))
    return bool(w & GOOD) and not w & BAD


pages = [f for f in tree if f.endswith('.md') and f not in FOUR and 'plan' not in low(posixpath.basename(f))]
want = {now[f] for f in pages} | {b for f in pages for _, b in vers[f]}
want |= {vers[f][0][1] for s in plan for f in files[s] if output(s, f)}
want = sorted(want)
raw, text, i = git('cat-file', '--batch', inp='\n'.join(want).encode() + b'\n'), {}, 0
for b in want:
    j = raw.index(b'\n', i)
    size = int(raw[i:j].split()[2])
    text[b] = raw[j + 1:j + 1 + size].decode('utf8', 'replace')
    i = j + 2 + size
isplan = {p: s for s, p in plan.items()}


def linked(f, t):
    got = set()
    for u in re.findall(r'\]\(\s*<?([^)\s>#]+\.md)', t):
        if '/experiments/' in u and u.startswith('http'):
            q = 'experiments/' + u.split('/experiments/', 1)[1]
        elif u.startswith('http'):
            continue
        else:
            q = posixpath.normpath(posixpath.join(posixpath.dirname(f), u))
        if q in isplan:
            got.add(isplan[q])
    return got


bypage = {f: linked(f, text[now[f]]) for f in pages}
of = collections.defaultdict(list)
for f, ss in bypage.items():
    for s in ss:
        of[s].append(f)


wide = False


def answers(f, t):
    if OPEN.search(t[:1500]) or wide and WIDE.search(t[:1500]):
        return False
    return not f.startswith('experiments/') or bool(re.search(r'\*\*[^*\n]{25,}\*\*', t[:2500]))


# owners: first-parent merges of main
owner, tip = {}, num[AT]
chain = [tip]
while par[chain[-1]]:
    chain.append(par[chain[-1]][0])
for m in reversed(chain):
    if len(par[m]) > 1:
        t = re.match(r'Merge pull request #\d+ from ([^/\s]+)/', meta[m][2])
        new = 0
        for p in par[m][1:]:
            new |= anc[p] | 1 << p
        new &= ~(anc[par[m][0]] | 1 << par[m][0])
        while new:
            b = new & -new
            owner.setdefault(b.bit_length() - 1, t[1].lower() if t else None)
            new ^= b


def build():
    rows = []
    for s in sorted(plan):
        p = plan[s]
        P = birth(p)
        cand = []
        for f in files[s]:
            if output(s, f) and not FAKE.search('\n'.join(text[vers[f][0][1]].split('\n')[:3])):
                cand.append((birth(f), 'output'))
        for f in of[s]:
            many = len(bypage[f]) >= 3
            name = posixpath.basename(p) if not s.endswith('/') else s + posixpath.basename(p)
            v = [(c, b) for c, b in vers[f] if answers(f, text[b]) and (not many or name in text[b])]
            if v:
                c = root([c for c, _ in v])
                if not many and c == root([c for c, _ in vers[f]]):
                    c = birth(f)
                cand.append((c, 'page, only versions that name the plan' if many else 'page'))
        cand = [x for x in cand if x[0] is not None]
        if not cand:
            continue
        R = root([c for c, _ in cand])
        kinds = {k for c, k in cand if c == R}
        if P is None:
            o = 'cannot tell'
        elif P == R:
            body = git('show', '-s', '--format=%B', sha[P]).decode('utf8', 'replace')
            o = 'cannot tell' if len(par[P]) > 1 or len(re.findall(r'(?m)^\s*\* ', body)) > 1 or re.search(r'\bsquash', body, re.I) else 'same'
        else:
            o = 'first' if older(P, R) else 'later' if older(R, P) else 'cannot tell'
        who = owner.get(P) or meta[P][1].lower() if P is not None else '?'
        rows.append(dict(s=s, o=o, P=P, R=R, kinds=kinds, who=who, lead=int(meta[R][0]) - int(meta[P][0]) if P is not None else None))
    return rows


def tell(name, rs):
    c = collections.Counter(r['o'] for r in rs)
    print(f"{name:48s} n {len(rs):5d}  first {c['first']:5d}  same {c['same']:3d}  later {c['later']:3d}  cannot tell {c['cannot tell']:3d}"
          f"  first {100 * c['first'] / max(1, len(rs)):.1f}%")


def alike(rs):
    d = collections.defaultdict(list)
    for r in rs:
        d[r['who']].append(r['o'] == 'first')
    return d


if __name__ == '__main__':
    for wide in (False, True):
        rows = build()
        print('studies with a plan', len(plan), '| with a result', len(rows), '| pages without an answer:', 'wide list' if wide else 'words of the plan only')
        tell('all', rows)
        d = alike(rows)
        m = [sum(v) / len(v) for v in d.values()]
        up = collections.defaultdict(list)
        for r in rows:
            up[r['who']].append(r['o'] in ('first', 'cannot tell'))
        a = sum(r['o'] == 'first' for r in rows) / len(rows), sum(m) / len(m)
        b = sum(map(sum, up.values())) / len(rows), sum(sum(v) / len(v) for v in up.values()) / len(up)
        print(f'every contributor alike: {100 * a[1]:.3f}% of {len(m)}, with "cannot tell" counted for {100 * b[1]:.1f}%')
        print('  planned rule, both at 90% or more:', 'yes' if min(a) >= .9 else 'no' if max(b) < .9 else 'undecided')
    rnd = random.Random(7)
    b = sorted(sum(rnd.choices(m, k=len(m))) / len(m) for _ in range(10000))
    print(f'  contributors redrawn: {100 * b[250]:.1f} to {100 * b[9749]:.1f}%, below 90% in {100 * sum(x < .9 for x in b) / 1e4:.0f}% of draws')
    one = [x for x, v in zip(m, d.values()) if len(v) == 1]
    print(f'  contributors with one study: {len(one)}, plan first in {sum(one):.0f}')
    tell('dated by an output file', [r for r in rows if 'output' in r['kinds']])
    tell('dated by a page that links one or two plans', [r for r in rows if r['kinds'] == {'page'}])
    tell('dated only by versions that name the plan', [r for r in rows if r['kinds'] == {'page, only versions that name the plan'}])
    lead = sorted(r['lead'] for r in rows if r['o'] == 'first')
    print('seconds plan to result: middle', lead[len(lead) // 2], '| under 60', sum(x < 60 for x in lead), '| under 10', sum(x < 10 for x in lead))

    # The last version in a list sorted by the graph can come from a side branch. Is it the file at the pinned commit?
    odd = [f for f in tree if vers[f][-1][1] != now[f]]
    print('files whose last listed version is not the file at the pinned commit', len(odd), '| plans among them', sum(f in isplan for f in odd))

    # against the author's list of studies outside "first"
    here = os.path.dirname(os.path.abspath(__file__))
    marks = {x.split(',')[0]: x.strip().split(',', 3) for x in open(os.path.join(here, 'late-marks.csv')).readlines()[1:]}
    k = lambda s: hashlib.sha256(s.encode()).hexdigest()[:10]
    mine = {k(r['s']): r['o'] for r in rows}
    print('author outside "first"', len(marks), '| same class here', sum(mine.get(x) == v[1] for x, v in marks.items()),
          '| "first" here', sum(mine.get(x) == 'first' for x in marks),
          '| outside here but not there', sum(o != 'first' and x not in marks for x, o in mine.items()))
    names = {k(s): s for s in plan}
    print('keys that turn back into study names by hashing the file list', sum(x in names for x in marks), 'of', len(marks))

    if len(sys.argv) > 2:
        tally, short = collections.Counter(), {k(r['s']): r for r in rows}
        for f in sorted(os.listdir(sys.argv[2])):
            r = short.get(f[:-5])
            if not r:
                continue
            d = json.load(open(os.path.join(sys.argv[2], f)))
            got = []
            for c in (r['P'], r['R']):
                t = [x['timestamp'] for x in d if x['after'] in num and (num[x['after']] == c or older(c, num[x['after']]))]
                got.append(min(t) if t else None)
            tally[r['o'], 'not in list' if None in got else 'plan in an earlier push' if got[0] < got[1] else 'RESULT in an earlier push' if got[1] < got[0] else 'one push'] += 1
        for x in sorted(tally):
            print('pushes |', *x, '|', tally[x])
