"""Was the plan committed before the result? Rules in plan.md. Standard library only.

  python3 -I order.py REPO supply          studies and pairs, no order printed
  python3 -I order.py REPO draw            the 60 studies for the reading by hand, no order printed
  python3 -I order.py REPO gate marks.csv  the program against the marks
  python3 -I order.py REPO count out.csv   the full count
"""
import collections
import csv
import hashlib
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from history import History, order  # noqa: E402

AT = 'b580d8eb2527f088c333d60c51e80f9ffa6bb1bc'
RESULT = {'output', 'outputs', 'out', 'result', 'results', 'score', 'scores', 'summary', 'real', 'decisions',
          'final', 'verdict', 'predictions', 'contrasts'}
NOT_RESULT = {'plan', 'planted', 'plant', 'planting', 'made', 'madeup', 'synthetic', 'synth', 'simulation', 'simulated',
              'sim', 'power', 'worlds', 'rehearsal', 'dry', 'demo', 'selftest', 'test', 'tests', 'trial', 'expected',
              'development', 'dev', 'pilot', 'design', 'gate', 'calibration', 'input', 'inputs', 'manifest', 'after',
              'check', 'checks', 'posthoc', 'review', 'recount', 'audit', 'attack', 'verify', 'control', 'controls'}
MADE_UP = re.compile(r'made[- ]up|synthetic|simulated|planted|dry run|self[- ]?test', re.I)
STUB = re.compile(r'no results? yet|answers nothing yet|proposed and untested|not (?:yet )?(?:been )?scored yet|'
                  r'nothing (?:has been |was |is )?(?:counted|scored|run) yet|no (?:clip|data|candidate)[^.]{0,80}(?:scored|counted|accessed)|'
                  r'blocked on data|waiting for (?:audio|data)|status:?\W{0,4}(?:planned|proposed|frozen, not)|'
                  r'has not been (?:scored|run)|untested proposal|plan, not scored', re.I)
LATE = re.compile(r'\bplan\b[^.]{0,60}\bnot (?:yet )?public\b|not public (?:by then|at that time|before the)|'
                  r'\bplan\b[^.]{0,40}\b(?:written|committed|pushed|added) (?:only )?after (?:the |every |any |all )?(?:first |primary )?(?:score|result|outcome|run)|'
                  r'\bno plan was (?:public|committed|pushed)|\bplan\b[^.]{0,40}\bsame commit\b', re.I)
SEEN = re.compile(r'\bexploratory\b|\b(?:outcomes?|results?|answers?|numbers?) (?:was|were|is|are|had been) (?:already )?(?:known|seen|public)\b|'
                  r'\balready (?:seen|knew|know|known|examined|opened|scored)\b|\bseen before (?:writing|this plan|the plan)\b', re.I)
SHARED = {'experiments/README.md', 'theories/current/README.md', 'theories/failed/README.md', 'discoveries/README.md'}
BOLD = re.compile(r'\*\*(?!Question)[^*\n]{25,}\*\*')
LINK = re.compile(r'\]\(\s*<?([^)\s>#]+\.md)')


def norm(s):
    return s.lower().replace('_', '-')


def words(name):
    return [w for w in re.split(r'[^a-z0-9]+', norm(name)) if w]


def studies(h):
    """name -> (plan path, other files of the study)."""
    flat, folders, out = [], collections.defaultdict(list), {}
    for f in sorted(h.files):
        part = f.split('/')
        if part[0] != 'experiments':
            continue
        (flat if len(part) == 2 else folders[part[1]]).append(f)
    stems = {}
    for f in flat:
        m = re.fullmatch(r'(.+?)-plan\.md', norm(f.split('/')[1]))
        if m and m.group(1) not in stems:
            stems[m.group(1)] = f
            out[m.group(1)] = (f, [])
    long_first = sorted(stems, key=len, reverse=True)
    for f in flat:
        n = norm(f.split('/')[1])
        for s in long_first:
            if n.startswith(s) and n[len(s)] in '.-':
                if f != stems[s]:
                    out[s][1].append(f)
                break
    skipped = 0
    for d, v in folders.items():
        p = [f for f in v if norm(f.split('/', 2)[2]) == 'plan.md']
        if p:
            out[d + '/'] = (p[0], [f for f in v if f != p[0]])
        elif any('plan' in norm(f.split('/')[-1]) and f.endswith('.md') for f in v):
            skipped += 1
    return out, skipped


def result_name(path, stem):
    """Is this file named as a result of real data?"""
    base = norm(os.path.basename(path))
    if not re.search(r'\.(txt|csv|json|tsv|out)$', base):
        return False
    core = re.sub(r'\.\w+$', '', base)
    if core == stem:
        return True
    if stem and core.startswith(stem + '-'):
        core = core[len(stem) + 1:]
    w = set(words(core))
    return bool(w & RESULT) and not w & NOT_RESULT


def pages(h, plans):
    """plan -> pages that link it, and the number of plans each page links."""
    names = [f for f in h.files if f.endswith('.md') and f not in SHARED and 'plan' not in norm(f.split('/')[-1])]
    text = h.blobs(h.now[f] for f in names)
    by, many = collections.defaultdict(list), {}
    for f in sorted(names):
        found = set()
        for m in LINK.findall(text[h.now[f]]):
            if m.startswith('http'):
                if '/experiments/' not in m:
                    continue
                q = 'experiments/' + m.split('/experiments/', 1)[1]
            else:
                q = os.path.normpath(os.path.join(os.path.dirname(f), m))
            if q in plans:
                found.add(q)
        many[f] = len(found)
        for q in found:
            by[q].append(f)
    return by, many


def pairs(h):
    """name -> dict with plan, its first commit, and every result candidate (path, commit, kind)."""
    st, skipped = studies(h)
    by, many = pages(h, {p for p, _ in st.values()})
    need = set()
    for s, (p, v) in st.items():
        need |= {h.versions[f][0][1] for f in v if result_name(f, '' if s.endswith('/') else s)}
        need |= {b for f in by[p] for _, b in h.versions[f]}
    text = h.blobs(need)
    out = {}
    for s, (p, v) in st.items():
        cand, dropped = [], []
        for f in v:
            if result_name(f, '' if s.endswith('/') else s):
                if MADE_UP.search('\n'.join(text[h.versions[f][0][1]].split('\n')[:3])):
                    dropped.append(f)
                else:
                    cand.append((f, h.first(f), 'output'))
        mark = os.path.basename(p) if not s.endswith('/') else s + os.path.basename(p)
        for f in by[p]:
            good = []
            for i, (c, b) in enumerate(h.versions[f]):
                t = text[b]
                # beside a plan stand files that only tell how to run a program: they need a sentence in bold
                bare = f.startswith('experiments/') and not BOLD.search(t[:2500])
                if (many[f] <= 2 or mark in t) and not bare and not STUB.search(t[:1500]):
                    good.append(c)
            if good:
                c = h.earliest(good)
                # a page that was only renamed keeps the date of its first name
                if c == h.earliest([x for x, _ in h.versions[f]]) and many[f] <= 2:
                    c = h.first(f)
                cand.append((f, c, 'page'))
            else:
                dropped.append(f)
        cand = [x for x in cand if x[1] is not None]
        best = h.earliest([c for _, c, _ in cand]) if cand else None
        named = [f for f, c, _ in cand if c == best]
        out[s] = dict(plan=p, P=h.first(p), R=best, result=named, kinds={k for f, c, k in cand if c == best},
                      cand=cand, dropped=dropped, page=[f for f in by[p]])
    return out, skipped


def owners(h):
    """commit -> (PR number, owner of the branch, branch), from the merges on the main line."""
    line, x = [], h.index[h.names[-1]] if h.at not in h.index else h.index[h.at]
    while True:
        line.append(x)
        if not h.parents[x]:
            break
        x = h.parents[x][0]
    got = {}
    for m in reversed(line):
        if len(h.parents[m]) < 2:
            continue
        t = re.match(r'Merge pull request #(\d+) from ([^/\s]+)/(\S+)', h.title[m])
        new = 0
        for p in h.parents[m][1:]:
            new |= (h.before[p] | 1 << p) & ~(h.before[h.parents[m][0]] | 1 << h.parents[m][0])
        while new:
            low = new & -new
            got.setdefault(low.bit_length() - 1, t.groups() if t else ('', '', ''))
            new ^= low
    return got


def folded(h, c):
    """A commit whose message lists several commits: a branch pressed into one."""
    body = h.git('show', '-s', '--format=%B', h.names[c])
    return len(re.findall(r'^\s*\* ', body, re.M)) >= 2 or bool(re.search(r'\bsquash', body, re.I))


def judge(h, x):
    o = order(h, x['P'], x['R'])
    return 'cannot tell' if o == 'same' and folded(h, x['P']) else o


def plain(line):
    line = re.sub(r'\]\([^)]*\)|https?://\S+|\b[0-9a-f]{7,40}\b|#?\bPR\w*\b|T-\w+|#\w+|\bNEW\b', '', line)
    return re.sub(r'[^\w]+', ' ', line).strip().lower()


def change(old, new):
    """How a plan's text changed: none, links, added, added with a date or note word, rewritten."""
    a, b = [[y for y in map(plain, t.split('\n')) if y] for t in (old, new)]
    lost = collections.Counter(a) - collections.Counter(b)
    more = collections.Counter(b) - collections.Counter(a)
    if not lost and not more:
        return 'none' if old == new else 'links'
    added = ' '.join(more)
    for y in list(lost):  # a line that only grew
        if any(z.startswith(y) for z in more):
            del lost[y]
    if lost:
        return 'rewritten'
    return 'note' if re.search(r'\b(note|added|after|correct\w*|amend\w*|later|withdrawn|review\w*|december|2026)\b', added) else 'added'


def draw(h, table, n=60, salt='gate 1 '):
    """The studies for the reading by hand: hash order, those with a result; the ones opened while writing are out."""
    seen = set(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'opened.txt')).read().split())
    names = [s for s in table if table[s]['R'] is not None and s not in seen]
    return sorted(names, key=lambda s: hashlib.sha256((salt + s).encode()).hexdigest())[:n]


def key(s):
    return hashlib.sha256(s.encode()).hexdigest()[:10]


def share(rows):
    c = collections.Counter(r['order'] for r in rows)
    n = sum(c.values())
    return n, c, c['first'] / n if n else 0, (c['first'] + c['cannot tell']) / n if n else 0


def count(h, table, path):
    own = owners(h)
    stood = h.text_at((x['R'], x['plan']) for x in table.values() if x['R'] is not None)
    text = h.blobs({b for x in table.values() for _, b in h.versions[x['plan']]} | {b for b in stood.values() if b}
                   | {h.now[f] for x in table.values() for f in [x['plan']] + x['page']})
    rows = []
    for s, x in sorted(table.items()):
        r = dict(study=s, order='no result found', lead='', lead_saved='', rebased='', text='', owner='', pr='', kind='')
        pr = own.get(x['P'], ('', '', ''))
        r['pr'], r['owner'] = pr[0], pr[1] or h.author[x['P']]
        r['branch'] = pr[2]
        if x['R'] is not None:
            r['order'] = judge(h, x)
            r['kind'] = '+'.join(sorted(x['kinds']))
            r['lead'] = h.when[x['R']] - h.when[x['P']]
            r['lead_saved'] = h.saved[x['R']] - h.saved[x['P']]
            r['rebased'] = int(any(abs(h.when[c] - h.saved[c]) > 60 for c in (x['P'], x['R'])))
            v = h.versions[x['plan']]
            old = stood[x['R'], x['plan']] or v[0][1]  # not there under this name: its first version
            r['text'] = change(text[old], text[h.now[x['plan']]])
            own_words = text[h.now[x['plan']]] + '\n' + '\n'.join(text[h.now[f]] for f in x['page'])
            r['says_late'], r['says_seen'] = int(bool(LATE.search(own_words))), int(bool(SEEN.search(own_words)))
            r['P'], r['R'] = h.names[x['P']][:12], h.names[x['R']][:12]
            r['plan'], r['result'] = x['plan'], ' '.join(x['result'][:3])
        rows.append(r)
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, ['study', 'order', 'kind', 'lead', 'lead_saved', 'rebased', 'text', 'says_late', 'says_seen', 'pr', 'owner', 'branch',
                               'P', 'R', 'plan', 'result'], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    return rows


def report(rows, me='NikitaZhidkov'):
    got = [r for r in rows if r['order'] != 'no result found']
    print('studies with a plan', len(rows), '| with a result the program can name', len(got))

    def line(name, rs):
        n, c, low, high = share(rs)
        print(f"{name:34s} n {n:5d}  first {c['first']:5d}  same commit {c['same']:4d}  later {c['later']:4d}  cannot tell {c['cannot tell']:4d}"
              f"  share first {100 * low:.1f} to {100 * high:.1f}%")
        return low, high
    a = line('all studies', got)
    by = collections.defaultdict(list)
    for r in got:
        by[r['owner'].lower()].append(r)
    ls = [share(v)[2:] for v in by.values()]
    b = (statistics.mean(x[0] for x in ls), statistics.mean(x[1] for x in ls))
    print(f'every contributor alike ({len(ls)}): share first {100 * b[0]:.2f} to {100 * b[1]:.2f}%')
    line('with an output file', [r for r in got if 'output' in r['kind']])
    line('dated by the page alone', [r for r in got if r['kind'] == 'page'])
    line("this contributor's own", [r for r in got if r['owner'] == me])
    line('all others', [r for r in got if r['owner'] != me])
    big = max(by, key=lambda k: len(by[k]))
    line('without the largest contributor', [r for r in got if r['owner'].lower() != big])
    f = sorted(r['lead'] / 60 for r in got if r['order'] == 'first')
    if f:
        q = [f[int(len(f) * p)] for p in (.1, .25, .5, .75, .9)]
        print('minutes from plan to result, those with the plan first: 10% {:.0f}, 25% {:.0f}, middle {:.0f}, 75% {:.0f}, 90% {:.0f}'.format(*q))
        print('  under one minute', sum(x < 1 for x in f), ' under five', sum(x < 5 for x in f), ' clock runs backwards', sum(x < 0 for x in f))
    print('one of the two commits was saved again later (rebased or amended)', sum(r['rebased'] for r in got))
    print('text of the plan after the result:', dict(collections.Counter(r['text'] for r in got if r['order'] == 'first')), '(plan first)')
    print('                                  ', dict(collections.Counter(r['text'] for r in got if r['order'] != 'first')), '(all others)')
    for o in ('first', 'same', 'later', 'cannot tell'):
        v = [r for r in got if r['order'] == o]
        print(f"  {o:12s} plan or page says the plan was late or not public: {sum(r['says_late'] for r in v)} of {len(v)};"
              f" says exploratory, or that outcomes had been seen: {sum(r['says_seen'] for r in v)}")
    verdict = 'yes' if min(a[0], b[0]) >= .9 else 'no' if max(a[1], b[1]) < .9 else 'undecided'
    print('nine in ten, by the rule:', verdict)
    return a, b, verdict


if __name__ == '__main__':
    root, what = sys.argv[1:3]
    H = History(root, AT)
    T, skip = pairs(H)
    if what == 'supply':
        k = collections.Counter('none' if x['R'] is None else 'output and page' if len({c[2] for c in x['cand']}) == 2 else x['cand'][0][2]
                                for x in T.values())
        print('studies', len(T), '| folders with plans but no plan.md, left out', skip, '| result candidates', dict(k))
        o = owners(H)
        c = collections.Counter(o.get(x['P'], ('', '?', ''))[1].lower() for x in T.values() if x['R'] is not None)
        print('contributors', len(c), 'largest', [n for _, n in c.most_common(6)], 'with one study', sum(n == 1 for n in c.values()))
    elif what == 'draw':
        for s in draw(H, T):
            print(s, T[s]['plan'], '|', ' '.join(T[s]['result']))
    elif what == 'gate':
        ok, first = 0, [0, 0]
        names = {key(s): s for s in draw(H, T)}
        for r in csv.DictReader(open(sys.argv[3])):
            o = judge(H, T[names.pop(r['key'])])
            first[0] += r['order'] == 'first'
            first[1] += o == 'first'
            good = r['pair'] == 'right' and r['order'] == o
            ok += good
            if not good:
                print('differs:', r['key'], '| pair', r['pair'], '| read', r['order'], '| program', o, '|', r['why'])
        n = len(draw(H, T))
        print('not marked', len(names), '| plan first by hand', first[0], 'by the program', first[1])
        print(f'right pair and right order: {ok} of {n}; needed {-(-9 * n // 10)}')
    elif what == 'count':
        report(count(H, T, sys.argv[3]))
