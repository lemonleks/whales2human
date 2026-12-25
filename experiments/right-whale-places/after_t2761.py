"""Chosen after the score. Do fast trains of calls carry the links of T-2761?  python3 -I after_t2761.py WORK ccb.RData FOLDER
FOLDER: experiments/right-whale-replies of T-2761 (model.py, replies.py, who.py, rdata.py). A fast train here: 4 or more other sounds
at the call's own recorder within 30 s."""
import datetime as D, os, sys
import numpy as np
work, table, folder = sys.argv[1:4]
sys.path[:0] = [folder, os.path.dirname(os.path.abspath(__file__))]
import places as p, replies as r
c = r.Calls(table); t, m = c.t, c.m; o = p.load(work, [2010]); t0 = D.datetime.fromisoformat('2010-04-02T04:30+00:00').timestamp()
key = np.sort(o.ra * 1e10 + o.ta - 1.1e9); q = m * 1e10 + t * 60 + t0 - 1.1e9; n = np.searchsorted(key, q + 30, 'right') - np.searchsorted(key, q - 30) - 1
j = np.clip(np.searchsorted(key, q), 1, len(key) - 1); print('calls', len(t), '| found among our sounds within 0.5 s', (np.minimum(abs(key[j] - q), abs(key[j - 1] - q)) < .5).sum(), '| in fast trains', (n >= 4).sum())
def links(k): return round(float(r.linked(t[k], m[k], c)[0])), round(float(r.mirror(t[k], m[k], c)[0]))
print('all calls: linked to a neighbour, backwards', links(np.ones(len(t), bool)))
rng = np.random.default_rng(3); b = m * 1000 + (t // 180).astype(int)
for nm, k in (('without fast trains', n < 4), ('only fast trains', n >= 4)):
    R = []
    for _ in range(20):
        z = np.zeros(len(t), bool)
        for u in np.unique(b): i = np.flatnonzero(b == u); z[rng.choice(i, k[i].sum(), replace=False)] = True
        R.append(links(z))
    R = np.array(R); print(f'{nm}: {k.sum()} calls, linked and backwards {links(k)} | as many drawn from the same recorder and 3 hours: linked {R[:, 0].mean():.0f} ({R[:, 0].min()} to {R[:, 0].max()}), backwards {R[:, 1].mean():.0f} ({R[:, 1].min()} to {R[:, 1].max()}), difference {(R[:, 0] - R[:, 1]).mean():.0f} ({(R[:, 0] - R[:, 1]).min()} to {(R[:, 0] - R[:, 1]).max()})', flush=True)
