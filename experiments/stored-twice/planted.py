"""CHOSEN AFTER THE SCORE. python3 -I planted.py LISTS      Copies put into the real lists, then the whole size look of after.py.

In each collection 20 stretches are written over 20 other places more than a day away, half of them backward, sizes made 1 to 4,094 bytes larger.
Found = a row that joins at least half of the files of the stretch to their copies. A row that joins anything else is wrong."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import after_look as A
import search as S

rng = np.random.default_rng(2829)
print("collection\tfiles in a stretch\tfound of 20\trows that join other files")
for name, *w in S.ARCHIVES:
    d = S.load(sys.argv[1], *w)
    for m in (7, 10, 20, 50):
        e, true, busy, tries = {k: list(v) for k, v in d.items()}, [], {k: np.zeros(len(v), bool) for k, v in d.items()}, 0
        ks = [k for k in sorted(d) if len(d[k]) >= m]
        p = np.array([len(d[k]) for k in ks], float)
        while len(true) < 20 and tries < 5000:
            tries += 1
            ka, kb = (ks[i] for i in rng.choice(len(ks), 2, p=p / p.sum()))
            a, b = (int(rng.integers(len(d[k]) - m + 1)) for k in (ka, kb))
            if busy[ka][a:a + m].any() or busy[kb][b:b + m].any() or (ka == kb and abs(a - b) < m) or not S.apart(d[ka][a][0], d[kb][b][0]):
                continue
            busy[ka][a:a + m] = busy[kb][b:b + m] = True
            sg = 1 if len(true) % 2 else -1
            pairs = set()
            for j in range(m):
                o, n = d[kb][b + (j if sg > 0 else m - 1 - j)], d[ka][a + j]
                e[kb][b + (j if sg > 0 else m - 1 - j)] = (o[0], n[1] + int(rng.integers(1, 4095)), o[2], "")
                pairs.add(frozenset(((ka, n[2]), (kb, o[2]))))
            true.append(pairs)
        far, s = A.look(e)[3], None
        s = S.streams(e)
        got, wrong = [0] * len(true), 0
        for x in far:
            q = {frozenset(((x[1].split(" every")[0], s[x[1]][x[2] + j][2]), (x[3].split(" every")[0], s[x[3]][x[4] + x[5] * j][2]))) for j in range(x[0])}
            hit = [len(q & t) for t in true]
            got = [g + h for g, h in zip(got, hit)]
            wrong += not any(hit)
        print(name, m, f"{sum(g >= m / 2 for g in got)} of {len(true)}", wrong, sep="\t", flush=True)
