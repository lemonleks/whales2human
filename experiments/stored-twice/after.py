"""CHOSEN AFTER THE SCORE. python3 -I after.py CLEARED LISTS REPEATED

1. Look 2 broke off in two collections: rows of nearly empty files and quiet stretches of like size give millions of chance rows. Here a row of 4 (or 8, or 12)
   files is looked up only if its own evidence is 1 a file or more, which the plan asks of a whole row anyway. Run on the cleared lists too, and on all collections.
2. Trace alarms of PIPAN at 200 kHz: do they come from a rhythm of the day? Hour of the day of both starts, r after the usual size at each hour is taken away,
   and r of the same two stretches in the copies at 10 kHz."""
import collections, csv, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import search as S
from after_look import look


def main(cleared, lists, repeated):
    known = {frozenset((r["file"], r["same_sound_as"])) for r in csv.DictReader(open(repeated))}
    print("collection\tshortest row looked for\tevidence needed\tshare of files whose size says something\trows apart\trows within a day\tseconds")
    for name, folder, *w in [("cleared, Gulf", cleared, S.B + "boem/"), ("cleared, ADEON SAV", cleared, S.B + "adeon/")] + [(a, lists, *w) for a, *w in S.ARCHIVES]:
        t = time.time()
        first, need, tell, far, near, d = look(S.load(folder, *w))
        print(name, "broke off" if first is None else first, f"{need:.1f}", f"{tell:.3f}", len(far), near, round(time.time() - t), sep="\t", flush=True)
        if name == "cleared, Gulf":
            p = {frozenset((d[x[1]][x[2] + j][2], d[x[3]][x[4] + x[5] * j][2])) for x in far for j in range(x[0])}
            print(f"   of {len(known)} known pairs {len(p & known)} found, {len(p - known)} others")
        else:
            for x in far[:20]:
                print("  ", x[0], x[-1], x[1].split("/", 2)[-1], d[x[1]][x[2]][2], x[3].split("/", 2)[-1], d[x[3]][x[4]][2], x[5])
    d, ten = S.load(lists, S.B + "pifsc/audio/pipan_200/"), S.load(lists, S.B + "pifsc/audio/pipan_10/")
    place = lambda k: k.split("/")[-2].replace("_200", "")
    small = {place(k): {x[0]: x[1] for x in v} for k, v in ten.items()}
    al = sorted(S.traces(S.streams(d))[0], reverse=True)
    print(f"\n{len(al)} trace alarms of PIPAN at 200 kHz, all at Palmyra: {all('palmyra' in x[1] and 'palmyra' in x[3] for x in al)}")
    print("r\tr without the usual size at each hour\tr at 10 kHz\thour of start a\thour of start or end b\tdirection\ta\tb")
    H = lambda t: t / 3600 % 24

    def flat(v):
        t, s = np.array([x[0] for x in v]), np.log([max(1, x[1]) for x in v])
        h = np.floor(H(t)).astype(int)
        return s - np.array([np.median(s[h == q]) if (h == q).any() else 0 for q in range(24)])[h]

    r_ = lambda a, b: float((S.scores(a[None]) * S.scores(b[None])).sum())
    for r, ka, a, kb, b, sg in al:
        va, vb = d[ka], d[kb]
        fa, fb = np.diff(flat(va))[a:a + S.K], np.diff(flat(vb))[b:b + S.K]
        g = [[small.get(place(k), {}).get(x[0]) for x in v[p:p + S.K + 1]] for k, v, p in ((ka, va, a), (kb, vb, b))]
        t10 = "none" if None in g[0] + g[1] else "%.2f" % r_(S.steps(g[0]), S.steps(g[1]) if sg > 0 else -S.steps(g[1])[::-1])
        print("%.2f" % r, "%.2f" % r_(fa, fb if sg > 0 else -fb[::-1]), t10, "%.1f" % H(va[a][0]), "%.1f" % H(vb[b if sg > 0 else b + S.K][0]), "forward" if sg > 0 else "backward", va[a][2], vb[b][2], sep="\t")


main(*sys.argv[1:])
