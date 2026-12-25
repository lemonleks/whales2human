"""T-2830, reviewer's recount. Written from plan.md (7b4d45275) alone, before reading neighbour.py or check.py.

python3 -I review_check.py PHOTOS FAMILIES [deals]     needs numpy only
Counts, near and far shares, chance by dealing again, ranges, own share, without calves, then the reviewer's own attacks.
"""
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date, timedelta
import numpy as np

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
WINDOWS = {'days': (1, 14), 'years': (251, 10 ** 6)}


def sheet(path):
    z = zipfile.ZipFile(path)
    words = [''.join(t.text or '' for t in si.iter(NS + 't')) for si in ET.parse(z.open('xl/sharedStrings.xml')).getroot()]
    out = []
    for _, e in ET.iterparse(z.open('xl/worksheets/sheet1.xml')):
        if e.tag == NS + 'row':
            r = {}
            for c in e:
                v = c.find(NS + 'v')
                if v is not None:
                    r[re.match('[A-Z]+', c.get('r')).group()] = words[int(v.text)] if c.get('t') == 's' else v.text
            out.append(r)
            e.clear()
    head = out[0]
    return [{head[k]: v.strip() for k, v in r.items() if k in head} for r in out[1:]]


def load(photos, families):
    rows = []
    for r in sheet(photos):
        t = float(r['DateTime'])
        w = r.get('IDN', '')
        rows.append(dict(day=int(t), t=t * 24, cl=r.get('Cluster', ''), cls=r.get('Class', ''), calves=r.get('Calves', ''),
                         w=w if re.match(r'\d', w) and w != '0' else '', year=(date(1899, 12, 30) + timedelta(int(t))).year))
    fam, sex = {}, {}
    for r in sheet(families):
        sex[r['ID#']] = r.get('Sex', '')
        if r.get('Social Unit'):
            fam[r['ID#']] = r['Social Unit']
    return rows, fam, sex


def prepare(rows, listed):
    """-> grown[(whale, year)], family of every whale, clusters: day -> list of (whales, calf?, first hour, last hour)"""
    n, nc, nm = Counter(), Counter(), Counter()
    for r in rows:
        if r['w']:
            k = r['w'], r['year']
            n[k] += 1
            nc[k] += r['cls'].startswith('C')
            nm[k] += r['cls'].startswith('M')
    grown = {k for k in n if 2 * nc[k] <= n[k] and 2 * nm[k] <= n[k]}
    byday = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r['w']:
            byday[r['day']][r['w']].append(r['t'])
    years = defaultdict(lambda: defaultdict(set))
    for d, ws in byday.items():
        y = (date(1899, 12, 30) + timedelta(d)).year
        for w, tw in ws.items():
            if w in listed:
                continue
            for v, tv in ws.items():
                if v in listed and np.min(np.abs(np.subtract.outer(tw, tv))) <= 2:
                    years[w][listed[v]].add(y)
    fam = dict(listed)
    for w, f in years.items():
        c = sorted(((len(v), k) for k, v in f.items()), reverse=True)
        if c[0][0] >= 2 and (len(c) == 1 or c[1][0] < c[0][0]):
            fam[w] = c[0][1]
    groups = defaultdict(list)
    for r in rows:
        if r['cl']:
            groups[r['day'], r['cl']].append(r)
    clusters, split = defaultdict(list), 0
    for (d, _), rs in groups.items():
        rs.sort(key=lambda r: r['t'])
        parts = [[rs[0]]]
        for a, b in zip(rs, rs[1:]):
            if b['t'] - a['t'] > 2:
                parts.append([])
            parts[-1].append(b)
        split += len(parts) > 1
        for p in parts:
            calf = any(r['cls'].startswith('C') or re.match('[1-9]', r['calves']) for r in p)
            clusters[d].append(({r['w'] for r in p if r['w']}, calf, p[0]['t'], p[-1]['t']))
    return grown, fam, clusters, split


def tables(grown, fam, clusters, keep=lambda w: True, calf=True):
    """family-day -> (whales, whale x cluster table of 0 and 1), grown members only. calf=False drops clusters with a calf"""
    out = {}
    for d, cs in clusters.items():
        y = (date(1899, 12, 30) + timedelta(d)).year
        cs = [c for c in cs if calf or not c[1]]
        ws = defaultdict(set)
        for c in cs:
            for w in c[0]:
                if w in fam and (w, y) in grown and keep(w):
                    ws[fam[w]].add(w)
        for f, s in ws.items():
            s = sorted(s)
            m = np.array([[w in c[0] for c in cs] for w in s])
            out[f, d] = s, m[:, m.any(0)]
    return out


def calf_columns(tab, clusters):
    """which columns of tables() are clusters with a calf"""
    out = {}
    for (f, d), (s, m) in tab.items():
        out[f, d] = np.array([c[1] for c in clusters[d] if c[0] & set(s)], bool)
    return out


def deal(m, rng):
    """curveball: two whales pool the clusters they do not share and deal them again"""
    m = m.copy()
    n = len(m)
    if n > 1:
        for _ in range(5 * n + 10):
            i, j = rng.choice(n, 2, replace=False)
            k = np.flatnonzero(m[i] != m[j])
            a = int(m[i, k].sum())
            if 0 < a < len(k):
                g = rng.permutation(k)
                m[i, k], m[j, k] = False, False
                m[i, g[:a]], m[j, g[a:]] = True, True
    return m


def together(tab, deals, rng, calf=None, strict=False):
    """family-day -> (whales, together, may be judged), each deals+1 x n x n, row 0 is real.
    calf: rule 12. A pair that shared only clusters with a calf is not judged. strict: nor a pair with a whale that was in no cluster without a calf."""
    out = {}
    for k, (s, m) in sorted(tab.items(), key=lambda q: q[0]):                # sorted, so that a rerun gives the same numbers
        ms = np.array([m] + [deal(m, rng) for _ in range(deals)], dtype=np.int16)
        x = np.einsum('rac,rbc->rab', ms, ms) > 0
        ok = np.ones_like(x)
        if calf is not None:
            free = ms[:, :, ~calf[k]]
            y = np.einsum('rac,rbc->rab', free, free) > 0
            ok = y | ~x
            if strict:
                there = free.any(2)
                ok &= there[:, :, None] & there[:, None, :]
            x = y
        out[k] = s, x, ok
    return out


def cases(co, window, own=False, pair_ok=None):
    """-> keys (family, day, whale), near and far arrays: case x deal, NaN where no case"""
    lo, hi = WINDOWS[window] if isinstance(window, str) else window
    byfam = defaultdict(list)
    for f, d in co:
        byfam[f].append(d)
    keys, near, far, later = [], [], [], []
    for (f, d), (s, x, g) in sorted(co.items(), key=lambda q: q[0]):
        for ia, a in enumerate(s):
            sn = sf = cnt = 0
            for e in byfam[f]:
                if not lo <= e - d <= hi:
                    continue
                s2, x2, g2 = co[f, e]
                if a not in s2:
                    continue
                common = [w for w in s if w != a and w in s2]
                if len(common) < 2 or (own and len(s2) < 4):
                    continue
                ja = s2.index(a)
                i1, i2 = [s.index(w) for w in common], [s2.index(w) for w in common]
                nr = x[:, ia, i1]
                go = g[:, ia, i1] & g2[:, ja, i2]
                fr = ~nr & go
                nr = nr & go
                v = x2[:, ja, i2].astype(float)
                if own:
                    v = v - (x2[:, i2, :].sum(2) - 1 - v) / (len(s2) - 3)
                nn, nf = nr.sum(1), fr.sum(1)
                ok = (nn > 0) & (nf > 0)
                if not ok.any():
                    continue
                sn = sn + np.where(ok, (v * nr).sum(1) / np.maximum(nn, 1), 0)
                sf = sf + np.where(ok, (v * fr).sum(1) / np.maximum(nf, 1), 0)
                cnt = cnt + ok
            if np.any(cnt):
                c = np.where(cnt > 0, cnt, np.nan)
                keys.append((f, d, a))
                near.append(sn / c)
                far.append(sf / c)
                later.append(cnt)
    return keys, np.array(near), np.array(far), np.array(later)


def weights(keys, ok):
    day = np.array([k[1] for k in keys])
    u, inv = np.unique(day, return_inverse=True)
    n = np.zeros((len(u), ok.shape[1]))
    np.add.at(n, inv, ok)
    return np.where(ok, 1 / np.maximum(n[inv], 1), 0)


def mean(v, w):
    return np.nansum(np.where(w > 0, v, 0) * w, 0) / np.maximum(w.sum(0), 1e-12)


def boot(keys, d, w, how, rng, level=97.5, n=4000):
    lab = [k[0] if how == 'families' else (k[1] - 2) // 7 for k in keys]   # serial 2 = Monday 1 January 1900
    u = sorted(set(lab))
    ix = np.array([u.index(x) for x in lab])
    num = np.bincount(ix, d * w, len(u))
    den = np.bincount(ix, w, len(u))
    pick = rng.integers(0, len(u), (n, len(u)))
    v = num[pick].sum(1) / den[pick].sum(1)
    return np.percentile(v, [(100 - level) / 2, 100 - (100 - level) / 2])


def report(name, co, window, rng, own=False):
    keys, near, far, later = cases(co, window, own)
    ok = ~np.isnan(near)
    w = weights(keys, ok)
    n, f = mean(near, w), mean(far, w)
    d = n - f
    real = ok[:, 0]
    k0 = [k for k, o in zip(keys, real) if o]
    chance = d[1:].mean() if len(d) > 1 else 0
    p = (1 + (d[1:] >= d[0] - 1e-12).sum()) / len(d)
    r = {h: 100 * (boot(k0, (near - far)[real, 0], w[real, 0], h, rng) - chance) for h in ('weeks', 'families')}
    wide = max(r.values(), key=lambda x: x[1] - x[0])
    print(f'{window} {name}: cases {len(k0)}, whales {len({k[2] for k in k0})}, first dates {len({k[1] for k in k0})}, later days {int(later[real, 0].sum())}, '
          f'near {100 * n[0]:.2f}% far {100 * f[0]:.2f}% (dealt {100 * n[1:].mean():.1f}% {100 * f[1:].mean():.1f}%), over chance {100 * (d[0] - chance):+.1f} '
          f'({wide[0]:+.1f} to {wide[1]:+.1f}; weeks {r["weeks"][0]:+.1f} to {r["weeks"][1]:+.1f}, families {r["families"][0]:+.1f} to {r["families"][1]:+.1f}), p {p:.4f}', flush=True)
    return dict(Counter(k[0] for k in k0))


def forecast(tab, window, rng):
    """squared error taken off by knowing whether the pair was together on the first day, or how often before it"""
    lo, hi = WINDOWS[window]
    seen, tog, own = Counter(), Counter(), defaultdict(list)
    byfam = defaultdict(list)
    x = {k: (s, (m.astype(int) @ m.T) > 0) for k, (s, m) in tab.items()}
    for f, d in sorted(x, key=lambda k: k[1]):
        byfam[f].append(d)
    rows = []
    for f, ds in byfam.items():
        snap = {}
        for d in ds:
            s, m = x[f, d]
            n = len(s)
            for i in range(n):
                for j in range(i + 1, n):
                    p = s[i], s[j]
                    soc = sum((sum(own[w]) + .4) / (len(own[w]) + 1) for w in p)
                    snap[d, p] = soc, (tog[p] + .4) / (seen[p] + 1), float(m[i, j])
            for i in range(n):
                if n > 1:
                    own[s[i]].append((m[i].sum() - 1) / (n - 1))
                for j in range(i + 1, n):
                    seen[s[i], s[j]] += 1
                    tog[s[i], s[j]] += int(m[i, j])
        for d in ds:
            for e in ds:
                if lo <= e - d <= hi:
                    s, m = x[f, e]
                    for i in range(len(s)):
                        for j in range(i + 1, len(s)):
                            if (d, (s[i], s[j])) in snap:
                                rows.append((d, (date(1899, 12, 30) + timedelta(e)).year, float(m[i, j]), np.log(e - d), np.log(len(s))) + snap[d, (s[i], s[j])])
    z = np.array(rows)
    y, yr = z[:, 2], z[:, 1]
    cnt = Counter(z[:, 0])
    w = np.array([1 / cnt[d] for d in z[:, 0]])
    err = {}
    for name, cols in (('base', [3, 4, 5]), ('near', [3, 4, 5, 7]), ('past', [3, 4, 5, 6]), ('both', [3, 4, 5, 6, 7])):
        a = np.c_[np.ones(len(z)), z[:, cols]]
        e = np.zeros(len(z))
        for t in np.unique(yr):
            tr, b = yr != t, np.zeros(a.shape[1])
            for _ in range(30):
                p = 1 / (1 + np.exp(-a[tr] @ b))
                b += np.linalg.solve((a[tr] * (p * (1 - p))[:, None]).T @ a[tr] + .01 * np.eye(len(b)), a[tr].T @ (y[tr] - p) - .01 * b)
            e[~tr] = (y[~tr] - 1 / (1 + np.exp(-a[~tr] @ b))) ** 2
        err[name] = (e * w).sum()
    print(f"{window} forecast: pairs of days {len(z)}, error taken off base to near {100 * (1 - err['near'] / err['base']):+.2f}%, base to past {100 * (1 - err['past'] / err['base']):+.2f}%, past to both {100 * (1 - err['both'] / err['past']):+.2f}%")


def main():
    deals = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
    rows, listed, sex = load(*sys.argv[1:3])
    rng = np.random.default_rng(2830)
    grown, fam, clusters, split = prepare(rows, listed)
    tab = tables(grown, fam, clusters)
    who = {w for s, _ in tab.values() for w in s}
    print('PART 1. THE PLAN')
    print('rows', len(rows), 'named', sum(bool(r['w']) for r in rows), 'cluster numbers split', split, 'grown whales with a family', len(who),
          'on the list', len(who & set(listed)), 'days', len({d for _, d in tab}))
    co = together(tab, deals, rng)
    calf = calf_columns(tab, clusters)
    loose, strict = together(tab, deals, rng, calf), together(tab, deals, rng, calf, True)
    for win in WINDOWS:
        print('   by family', report('all company', co, win, rng))
        report('beyond own share', co, win, rng, own=True)
        report('without calves, a whale seen only in clusters with a calf counts as far', loose, win, rng)
        report('without calves, such a whale is left out', strict, win, rng)
        forecast(tab, win, rng)

    print("\nPART 2. REVIEWER'S CHECKS, not in the plan")
    print('added by rule 3', {f: sorted(w for w in who if fam[w] == f and w not in listed) for f in sorted(set(fam.values()))})
    print('two-whale samples of the table of families, their family there, and where rule 3 put the grown whales named in them:')
    for k, f in listed.items():
        ws = [w for w in re.findall(r'\d{4,5}', k) if w in who and w not in listed]
        if '_' in k and ws:
            print('  ', k, 'listed', f, '| rule 3:', {w: fam[w] for w in ws}, '' if all(fam[w] == f for w in ws) else '<- NOT THE SAME')
    print('whales with an empty family in that table that rule 3 put into one:', sorted(w for w in who if w in sex and w not in listed))
    print('grown whales that the table calls male:', sorted(w for w in who if sex.get(w) == 'Male'))
    few = min(deals, 400)
    for f in 'FAT':
        for win in ((251, 500), (501, 1200), (1201, 10 ** 6)):
            c = {k: v for k, v in co.items() if k[0] == f}
            if len({k[1] for k, o in zip(*cases(c, win)[:2]) if o[0] == o[0]}) >= 5:
                report(f'days later, family {f} alone (weeks range only)', c, win, rng)
    D3 = {'5973': 'D', '6069': 'D', '6087': 'D'}
    paired = {w: f for k, f in listed.items() if '_' in k for w in re.findall(r'\d{4,5}', k) if w not in listed}
    told = set(listed) | set(paired)
    print('whales whose family the table gives, alone or in a two-whale sample:', len(who & told), 'of', len(who))
    for name, change, keep in (('only whales whose family the table gives, alone or in a two-whale sample', paired, lambda w: w in told),
                               ('only whales listed alone', {}, lambda w: w in listed),
                               ('three whales listed with D put in D, 5988 in no family', D3, lambda w: w != '5988'),
                               ('the same and 5742 in D', {**D3, '5742': 'D'}, lambda w: w != '5988'),
                               ('the added whales left out of A and F only', {}, lambda w: w in listed or fam[w] not in 'AF'),
                               ('without whales the table calls male', {}, lambda w: sex.get(w) != 'Male')):
        t = tables(grown, {**fam, **change}, clusters, keep)
        c = together(t, few, rng)
        for win in WINDOWS:
            report(name, c, win, rng)
            report(name + ', beyond own share', c, win, rng, own=True)


if __name__ == '__main__':
    main()
