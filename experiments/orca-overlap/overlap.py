#!/usr/bin/env python3
"""Two killer whale calls that overlap in time come from two whales. Are they of the same type more often
than the calls around them foretell? Run with python -I.
  overlap.py count ICE DCLDE          pairs per unit, says nothing about types
  overlap.py trial ICE DCLDE [runs]   made-up types on the real times: false alarms, power, planted artefact
  overlap.py score ICE DCLDE          the one score
ICE = MOESM1.csv of Selbmann et al. 2023. DCLDE = folder with the providers' tables (smru, vfpa, simres)."""
import collections, csv, datetime as dt, glob, re, sys
import numpy as np

GAP, OVER = .2, .1             # second call starts at least GAP s after the first and overlaps it by at least OVER s
FAR, NEAR = (10., 120.), (1.5, 10.)   # calls that give the expected share, by distance of starts in s
MINC = 5                       # at least so many calls in the far window
NEXT = 5.                      # a "next call" begins within so many s of silence
BOOT = 4000

def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def iceland(path):
    """Calls as (unit, file, start, end, type). An empty pause ends a tag block. A new sound file begins where
    time runs back or where the printed pause is longer than the distance to the next listed call."""
    rows = list(csv.DictReader(open(path, encoding='utf-8-sig')))
    out, unit, f = [], 0, 0
    for i, r in enumerate(rows):
        s, e, p = float(r['start_time']), float(r['end_time']), num(r['pause'])
        out.append((f'ice{unit:02d}', f'ice{f}', s, e, r['calltype'].strip()))
        if i + 1 < len(rows):
            q = float(rows[i + 1]['start_time']) - e
            if p is None: unit += 1; f += 1
            elif q < -5 or p > q + .02: f += 1
    return out

ONE = re.compile(r'^(S\d\d(?:i|ii|iii|iv)?)\??$')

def residents(folder):
    """Southern Residents: calls with one catalogue type (S01 to S44); a question mark is dropped."""
    out = []
    for name, pat, tab in (('smru', 'smru/annotations/*Encounters*', 0), ('bp', 'vfpa/annotations/*_BP_*', 0),
                           ('rb', 'vfpa/annotations/*_RB_*', 0), ('simres', 'simres/annotations/*', 1)):
        for path in sorted(glob.glob(folder.rstrip('/') + '/' + pat)):
            kf, ks, ke, kt = (('Begin File', 'Begin Time (s)', 'End Time (s)', 'Call Type') if tab else ('filename', 'start', 'end', 'call_type'))
            for r in csv.DictReader(open(path, encoding='utf-8-sig', errors='replace', newline=''), delimiter='\t' if tab else ','):
                m, s, e = ONE.match((r.get(kt) or '').strip()), num(r.get(ks)), num(r.get(ke))
                d = re.search(r'(20\d{6})[T_]\d{6}', r.get(kf) or '')
                if m and d and s is not None and e is not None: out.append((name + d[1], r[kf], s, e, m[1]))
    return out

class Table:
    def __init__(self, calls):
        by = collections.defaultdict(list)
        for c in calls: by[c[1]].append(c)
        L, self.dropped = [], 0
        for f in by:                       # one call listed twice (both edges within .2 s, same type) counts once
            keep = []
            for c in sorted(by[f], key=lambda c: (c[2], c[3])):
                if any(abs(c[2] - k[2]) < .2 and abs(c[3] - k[3]) < .2 and c[4] == k[4] for k in keep[-6:]): self.dropped += 1
                else: keep.append(c)
            L += keep
        self.calls = L
        self.unit = np.array([c[0] for c in L]); self.file = np.array([c[1] for c in L])
        self.s = np.array([c[2] for c in L]); self.e = np.array([c[3] for c in L])
        names = sorted({c[4] for c in L}); self.type = np.array([names.index(c[4]) for c in L]); self.names = names
        n = len(L); ov, nx = [], []
        for i in range(n):
            j = i + 1
            while j < n and self.file[j] == self.file[i] and self.s[j] < self.e[i]:
                if self.s[j] - self.s[i] >= GAP and min(self.e[i], self.e[j]) - self.s[j] >= OVER: ov.append((i, j))
                j += 1
            if i + 1 < n and self.file[i + 1] == self.file[i] and 0 <= self.s[i + 1] - self.e[i] < NEXT: nx.append((i, i + 1))
        self.over, self.next = self.prepare(ov), self.prepare(nx)

    def prepare(self, pairs):
        """Pairs with at least MINC far calls, and for each the far and near calls that overlap neither."""
        keep, far, near, few = [], [], [], 0
        for a, b in pairs:
            lo = hi = b
            while lo > 0 and self.file[lo - 1] == self.file[b] and self.s[b] - self.s[lo - 1] <= FAR[1]: lo -= 1
            while hi + 1 < len(self.s) and self.file[hi + 1] == self.file[b] and self.s[hi + 1] - self.s[b] <= FAR[1]: hi += 1
            c = np.arange(lo, hi + 1); c = c[(c != a) & (c != b)]
            for k in (a, b): c = c[(self.s[c] >= self.e[k]) | (self.e[c] <= self.s[k])]
            d = np.abs(self.s[c] - self.s[b]); f, m = c[d >= FAR[0]], c[(d >= NEAR[0]) & (d < NEAR[1])]
            if len(f) < MINC: few += 1; continue
            i = len(keep); keep.append((a, b)); far += [(i, k) for k in f]; near += [(i, k) for k in m]
        P = np.array(keep).reshape(-1, 2)
        return dict(P=P, far=np.array(far).reshape(-1, 2), near=np.array(near).reshape(-1, 2), few=few, unit=self.unit[P[:, 0]])

def shares(q, t):
    """Per pair: same type or not, and the share expected from far and from near calls (mean over the two types of the pair)."""
    a, b = t[q['P'][:, 0]], t[q['P'][:, 1]]; n = len(a); out = [(a == b).astype(float)]
    for k in ('far', 'near'):
        i, c = q[k][:, 0], t[q[k][:, 1]]
        with np.errstate(invalid='ignore', divide='ignore'):
            out.append(np.bincount(i, .5 * (c == a[i]) + .5 * (c == b[i]), n) / np.bincount(i, minlength=n))
    return out

def ratio(sets, rng, against=1, keep=None):
    """Observed over expected same-type pairs, all tables summed; 95% interval from drawing whole units within each table."""
    G = []
    for q, x in sets:
        ok = ~np.isnan(x[against]) if keep is None else keep(q) & ~np.isnan(x[against])
        u, inv = np.unique(q['unit'][ok], return_inverse=True)
        if len(u): G.append(np.c_[np.bincount(inv, x[0][ok]), np.bincount(inv, x[against][ok]), np.bincount(inv)])
    tot = sum(g.sum(0) for g in G); B = np.zeros((BOOT, 2))
    for g in G: B += g[rng.integers(0, len(g), (BOOT, len(g)))].sum(1)[:, :2]
    r = B[:, 0] / np.maximum(B[:, 1], 1e-9)
    return tot[0] / tot[1], np.quantile(r, .025), np.quantile(r, .975), tot

def verdict(tables, types, rng):
    sets = [(T.over, shares(T.over, t)) for T, t in zip(tables, types)]
    r, lo, hi, _ = ratio(sets, rng)                        # against calls 10 to 120 s away
    near = ratio(sets, rng, 2)[:3]                         # against calls 1.5 to 10 s away
    each = [x[0].sum() / max(x[1].sum(), 1e-9) for _, x in sets]
    v = 'undecided'
    if hi < 1.2: v = 'no'
    if lo > 1 and min(each) > 1: v = 'within seconds' if near[1] > 1 else 'shared'
    return v, r, lo, hi, each, sets, near

# ---------------------------------------------------------------- made-up types on the real times
def invent(T, rng, whales=4, habit=.6, mood=None, lean_by=2/3, own=False, copy=0., double=0.):
    """Callers: a call goes to a random whale that is not calling at that moment. Each whale repeats its own last type
    (habit, if under 30 s old), else draws from the mix of the unit. mood: for so many s on average the whole group leans
    (lean_by of its draws) to one type. own: every whale keeps to its own half of the list. copy: a call that starts within 3 s of another whale's start takes its type.
    double: this share of overlapping pairs is one call marked twice."""
    n = len(T.s); t = np.zeros(n, int); w = np.zeros(n, int); mix = {}
    for u in np.unique(T.unit):
        p = np.bincount(T.type[T.unit == u], minlength=len(T.names)).astype(float); mix[u] = np.cumsum(p / p.sum())
    side = rng.random((whales, len(T.names))) < .5
    def draw(u, k=None):
        for _ in range(30):
            x = min(int(np.searchsorted(mix[u], rng.random())), len(T.names) - 1)
            if not own or k is None or side[k, x]: break
        return x
    f = None
    for i in range(n):
        if T.file[i] != f: f = T.file[i]; last = {}; busy = np.full(whales, -1.); lean, until = None, -1
        free = np.flatnonzero(busy <= T.s[i]); k = int(rng.choice(free)) if len(free) else int(np.argmin(busy))
        w[i] = k; busy[k] = T.e[i]
        if mood and T.s[i] > until: lean, until = draw(T.unit[i]), T.s[i] + rng.exponential(mood)
        j = i - 1
        while j >= 0 and T.file[j] == f and w[j] == k: j -= 1
        if copy and j >= 0 and T.file[j] == f and T.s[i] - T.s[j] < 3 and rng.random() < copy: t[i] = t[j]
        elif k in last and T.s[i] - last[k][1] < 30 and rng.random() < habit: t[i] = last[k][0]
        elif mood and rng.random() < lean_by: t[i] = lean
        else: t[i] = draw(T.unit[i], k)
        last[k] = (t[i], T.s[i])
    if double:
        for a, b in T.over['P']:
            if rng.random() < double: t[b] = t[a]
    return t

def main():
    mode, tables = sys.argv[1], [Table(iceland(sys.argv[2])), Table(residents(sys.argv[3]))]
    rng = np.random.default_rng(20261224)
    for name, T in zip(('Iceland', 'Residents'), tables):
        c = collections.Counter(T.over['unit'])
        print(f"{name}: {len(T.s)} typed calls ({T.dropped} listed twice), {len(set(T.file))} files, {len(set(T.unit))} units. Overlapping pairs "
              f"{len(T.over['P'])} in {len(c)} units (+{T.over['few']} with under {MINC} far calls). Next calls {len(T.next['P'])} (+{T.next['few']})")
        print('   pairs by unit:', ' '.join(f'{u}:{k}' for u, k in sorted(c.items())))
    if mode == 'trial':
        runs = int(sys.argv[4]) if len(sys.argv) > 4 else 200
        print(f'{runs} made-up tables a row: no / shared / within seconds / undecided in %, middle ratio against far and near calls')
        for label, k in (('2 whales, no link', dict(whales=2)), ('4 whales, no link', {}), ('8 whales, no link', dict(whales=8)), ('4 whales, no habit', dict(habit=0)),
                         ('4 whales, strong habit', dict(habit=.85)), ('mood of 5 min', dict(mood=300)), ('mood of 1 min', dict(mood=60)), ('mood of 15 s', dict(mood=15)),
                         ('weak mood of 5 min', dict(mood=300, lean_by=1/3)), ('weak mood of 1 min', dict(mood=60, lean_by=1/3)),
                         ('mood of 1 min, no habit', dict(mood=60, habit=0)), ('mood of 15 s, no habit', dict(mood=15, habit=0)),
                         ('each whale its own types', dict(own=True)), ('own types, copy 20%', dict(own=True, copy=.2)),
                         ('copy 10%', dict(copy=.1)), ('copy 20%', dict(copy=.2)), ('copy 30%', dict(copy=.3)), ('copy 50%', dict(copy=.5)),
                         ('5% of pairs one call twice', dict(double=.05)), ('15% of pairs one call twice', dict(double=.15))):
            v, r, n = collections.Counter(), [], []
            for _ in range(runs):
                y = [invent(T, rng, **k) for T in tables]; o = verdict(tables, y, rng); v[o[0]] += 1; r.append(o[1]); n.append(o[6][0])
            print(f"{label:28s} {100*v['no']/runs:4.0f} {100*v['shared']/runs:4.0f} {100*v['within seconds']/runs:4.0f} {100*v['undecided']/runs:4.0f}   {np.median(r):.2f}  {np.median(n):.2f}", flush=True)
    if mode == 'score':
        types = [T.type for T in tables]; v, r, lo, hi, each, sets, near = verdict(tables, types, rng)
        print(f'VERDICT {v}: ratio {r:.2f} ({lo:.2f} to {hi:.2f}); Iceland {each[0]:.2f}, Residents {each[1]:.2f}. Against near calls {near[0]:.2f} ({near[1]:.2f} to {near[2]:.2f})')
        nxt = [(T.next, shares(T.next, T.type)) for T in tables]
        def line(label, S, **k):
            for w, a in (('far', 1), ('near', 2)):
                r, lo, hi, t = ratio(S, rng, a, **k); print(f'{label:34s} {w:4s} same {t[0]:.0f} of {t[2]:.0f} ({t[0]/t[2]:.3f}), expected {t[1]/t[2]:.3f}, ratio {r:.2f} ({lo:.2f} to {hi:.2f})')
        line('overlapping, both', sets); line('next call within 5 s, both', nxt)
        for i, name in enumerate(('Iceland', 'Residents')): line('overlapping, ' + name, sets[i:i+1]); line('next call, ' + name, nxt[i:i+1])
        for T, (q, x), name in zip(tables, sets, ('Iceland', 'Residents')):
            a, b = q['P'].T; q['strict'] = (T.s[b] - T.s[a] >= .3) & (T.e[b] - T.e[a] >= .1)
            q['unlike'] = np.abs(np.log((T.e[b] - T.s[b]) / (T.e[a] - T.s[a]))) > .05
            print(name, 'by unit (same/expected/pairs):', ' '.join(f"{u}:{x[0][q['unit']==u].sum():.0f}/{x[1][q['unit']==u].sum():.1f}/{(q['unit']==u).sum()}" for u in np.unique(q['unit'])))
        line('not nested, start .3 s apart', sets, keep=lambda q: q['strict'])
        line('lengths differ by over 5%', sets, keep=lambda q: q['unlike'])
        for i, name in enumerate(('Iceland', 'Residents')):
            q, x = sets[i]; big = max(np.unique(q['unit']), key=lambda u: abs(x[0][q['unit'] == u].sum() - x[1][q['unit'] == u].sum()))
            line('without ' + big, sets, keep=lambda q, big=big: q['unit'] != big)

if __name__ == '__main__': main()
