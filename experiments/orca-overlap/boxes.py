#!/usr/bin/env python3
"""Several calls in one box (Residents): a wider search of the listeners' notes. Chosen AFTER the score, asked for by
@DenisSergeevitch in review of #2747: the search in after.py and check.py needed "S" plus two digits, "same" or "consecutive".

python3 -I boxes.py ICE DCLDE

Only boxes with ONE usable type are searched (rule ONE of overlap.py). Three rules, on the note in small letters:
  OLD   the rule of after.py, 46 boxes
  OVER  a number (two, 2, three, 3, four, 4) and later in the same sentence "overlap", but not "overlapping with",
        not "multiple" or "other" in between, and no "consecutive" in the note: the listener says that the calls in the box overlap
  MORE  not OVER, and the note says that the box holds several calls: a number, "several" or "multiple", and later in the
        same sentence "consecutive", "same", or S plus one or two digits; or the sentence is just "two calls"
Not used: notes that only say "multiple calls overlapped" or "overlapping calls". They do not say how many or of which type,
and the other call often has its own box.
"""
import collections, csv, glob, importlib.util, os, re, sys
import numpy as np
spec = importlib.util.spec_from_file_location('overlap', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'overlap.py'))
o = importlib.util.module_from_spec(spec); spec.loader.exec_module(o)
OLD = re.compile(r'\b(two|2|three|3|several|multiple)\b[^.]*\b(consecutive|s\d\d|same)')
OVER = re.compile(r'\b(two|2|three|3|four|4)\b((?!multiple|other)[^.])*\boverlap\w*\b(?!\s+with)')
MORE = re.compile(r'\b(two|2|three|3|four|4|several|multiple)\b[^.]*\b(consecutive|same|s\d{1,2})(?![\d/])|(^|\. *)two calls *(\.|$)')
TWO = re.compile(r'^(S\d\d(?:i|ii|iii|iv)?)\??\s*&\s*(S\d\d(?:i|ii|iii|iv)?)\??$')     # as in after.py
PLAIN = re.compile(r'\b(multiple|several|many)\b[^.]*\bcalls\b[^.]*overlap|^overlap\w* calls|calls overlapped')
R = o.Table(o.residents(sys.argv[2])); I = o.Table(o.iceland(sys.argv[1]))
rows, double = [], []
for name, pat, tab in (('smru', 'smru/annotations/*Encounters*', 0), ('bp', 'vfpa/annotations/*_BP_*', 0), ('rb', 'vfpa/annotations/*_RB_*', 0), ('simres', 'simres/annotations/*', 1)):
    for p in sorted(glob.glob(sys.argv[2].rstrip('/') + '/' + pat)):
        for line, r in enumerate(csv.DictReader(open(p, encoding='utf-8-sig', errors='replace', newline=''), delimiter='\t' if tab else ','), 2):
            t = (r.get('Call Type' if tab else 'call_type') or '').strip(); m, w = o.ONE.match(t), TWO.match(t)
            if w:
                f = r['Begin File' if tab else 'filename']; d = re.search(r'(20\d{6})[T_]\d{6}', f)
                double.append((name + d[1], f, float(r['Begin Time (s)' if tab else 'start']), float(r['End Time (s)' if tab else 'end']), w[1], w[2]))
            if not m: continue
            c = (r.get('Comments' if tab else 'comments') or '').lower().strip()
            f = r['Begin File' if tab else 'filename']; d = re.search(r'(20\d{6})[T_]\d{6}', f)
            old = bool(OLD.search(c)); over = 'consecutive' not in c and bool(OVER.search(c)); more = not over and bool(MORE.search(c))
            rows.append(dict(name=name, line=line, old=old, over=over, more=more, plain=not (old or over or more) and bool(PLAIN.search(c)),
                             box=(name + d[1], f, float(r['Begin Time (s)' if tab else 'start']), float(r['End Time (s)' if tab else 'end']), m[1])))

def shares(boxes):
    """each box as one pair of its own type: same = 1, expected = share of that type 10 to 120 s away, as in after.py.
    A box labelled with two types is one pair of these two."""
    g = []
    for un, f, s, e, x, *z in boxes:
        z = z[0] if z else x
        k = (R.file == f) & ((R.s >= e) | (R.e <= s)); d = np.abs(R.s - s); k &= (d >= 10) & (d <= 120)
        if k.sum() >= 5: nm = np.array(R.names)[R.type[k]]; g.append((un, ((nm == x).mean() + (nm == z).mean()) / 2, float(x == z)))
    q = dict(R.over); q['unit'] = np.r_[R.over['unit'], [a[0] for a in g]]; x = o.shares(R.over, R.type)
    return len(g), (q, [np.r_[x[0], [a[2] for a in g]], np.r_[x[1], [a[1] for a in g]]])

ice = (I.over, o.shares(I.over, I.type))
print('boxes with one usable type:', len(rows))
for k in ('old', 'over', 'more', 'plain'):
    s = [r for r in rows if r[k]]
    print(f'  {k:5s} {len(s):3d}', dict(collections.Counter(r['name'] for r in s)), ' found by the old rule too:', sum(r['old'] for r in s))
print('  over, line numbers:', '; '.join(n + ' ' + ', '.join(str(r['line']) for r in rows if r['over'] and r['name'] == n) for n in ('smru', 'bp', 'rb', 'simres')))
print('  old, but neither over nor more:', [(r['name'], r['line']) for r in rows if r['old'] and not (r['over'] or r['more'])])
print('Each box added as one pair of the same type (planned score: 0.99, 0.79 to 1.16; limits of the plan: "no" under 1.2, "shared" from above 1)')
for label, f in (('nothing added', lambda r: False), ('old rule, as first published', lambda r: r['old']), ('over only', lambda r: r['over']),
                 ('over or old', lambda r: r['over'] or r['old']), ('over or more', lambda r: r['over'] or r['more']), ('over, more or old', lambda r: r['over'] or r['more'] or r['old'])):
    n, add = shares([r['box'] for r in rows if f(r)])
    for t, sets in (('both tables', [ice, add]), ('Residents', [add])):
        v, lo, hi, tot = o.ratio(sets, np.random.default_rng(7), 1, None)
        print(f'  {label:30s} {t:12s} used {n:3d}  same {tot[0]:.0f} of {tot[2]:.0f}, expected {tot[1]:.1f}, ratio {v:.2f} ({lo:.3f} to {hi:.3f})')
wide = [r['box'] for r in rows if r['over'] or r['more']]; n, add = shares(wide + double)
v, lo, hi, tot = o.ratio([ice, add], np.random.default_rng(7), 1, None)
print(f'  over or more, and boxes with two types   used {n}  same {tot[0]:.0f} of {tot[2]:.0f}, expected {tot[1]:.1f}, ratio {v:.2f} ({lo:.3f} to {hi:.3f})')
heavy = 'rb20150929'
for label, k in (('over', 'over'), ('over or more', 'more')):
    b = [r['box'] for r in rows if (r['over'] or r[k]) and r['box'][0] == heavy]; n, add = shares(b)
    v, lo, hi, tot = o.ratio([ice, add], np.random.default_rng(7), 1, None)
    print(f'  only the boxes of {heavy}, {label}: {len(b)}, ratio {v:.2f} ({lo:.3f} to {hi:.3f})')
