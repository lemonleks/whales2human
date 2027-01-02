"""Post-score comparison extension, no threshold changes. Runs the independent
recount and compares all local-only per-click records with the primary output.
Usage: python -I -B independent_compare.py INPUT_DIR PRIMARY_OUTPUT_DIR
Only aggregate checks are printed; source labels never written or printed.
"""
import collections
import json
import pathlib
import runpy
import sys
import wave
import numpy as np

root = pathlib.Path(__file__).resolve().parent
N = runpy.run_path(str(root/'independent_recount.py'))
P = pathlib.Path(sys.argv[1])
Q = pathlib.Path(sys.argv[2])
primary = json.loads((Q/'local-replay.json').read_text())
sumry = json.loads((Q/'results.json').read_text())
rows = {(r['clip'], r['ordinal']): r for r in primary}
assert len(rows) == len(primary)
expected = {}
records = N['result']
# Independent pairwise connected components, not a sweep by start time.
parent = {r[0]:r[0] for r in records}
def find(x):
    while parent[x] != x:
        x = parent[x]
    return x
for i, a in enumerate(records):
    for b in records[i+1:]:
        if a[1] == b[1] and a[2]-.5 <= b[3]+.5 and b[2]-.5 <= a[3]+.5:
            parent[find(a[0])] = find(b[0])
groups = collections.defaultdict(set)
for r in records:
    groups[find(r[0])].add(r[0])
actual_groups = collections.defaultdict(set)
for p in primary:
    actual_groups[p['group']].add(p['clip'])
assert set(map(frozenset, groups.values())) == set(map(frozenset, actual_groups.values()))
assert len(groups) == sumry['groups']
for c, rec, s, e, labs, found in records:
    t = N['T'][N['TMAP'][c]]
    fs = N['fs']
    with wave.open(str(P/f'{c}.wav'), 'rb') as f:
        pcm = np.frombuffer(f.readframes(f.getnframes()), dtype='<i2').reshape(-1, 2)[:, 0].astype(float)
    tmarks = np.rint((.5+np.r_[0, np.cumsum(N['gg'](t, len(labs)))])*fs).astype(int)
    for ordinal, truth, v, copy, dm, dp in found:
        m = int(tmarks[ordinal-1]); lo = m-240; hi = m+241
        p = lo+abs(pcm[lo:hi]).argmax()
        bg = pcm[m-3600:m-600]
        snr = float(abs(pcm[p])/max(1., np.sqrt(np.dot(bg, bg)/len(bg))))
        expected[c, ordinal] = {'n': len(labs), 'truth_i': truth, 'errors': [int(x != truth) for x in v],
                                'flips': [int(v[a] != v[b]) for a, b in [(0, 1), (1, 2), (1, 3), (2, 4)]],
                                'copy_error': copy, 'delay_mark_samples': dm, 'delay_peak_samples': dp,
                                'mark_sample': m, 'peak_sample': int(p), 'snr': snr}
assert expected.keys() == rows.keys()
for key, wanted in expected.items():
    for field, val in wanted.items():
        if field == 'snr':
            assert np.isclose(val, rows[key][field], rtol=2e-14, atol=1e-14), (key, field)
        else:
            assert val == rows[key][field], (key, field)
print('All clip+ordinal records match:', len(expected), 'spectral decisions:', 5*len(expected), 'flip comparisons:', 4*len(expected))
print('Exact overlap components:', len(groups))
for k in ('delay_mark_samples', 'delay_peak_samples', 'snr'):
    x = np.array([x[k] for x in expected.values()]); observed = [float(x.min()), float(np.median(x)), float(x.max())]
    assert np.allclose(observed, sumry['timing_min_median_max'][k], rtol=2e-14, atol=1e-14), k
    print('Independent min/median/max', k, observed)
