"""Reviewer's look at two facts about the archive used by T-2831: how soon a second call enters its table, and which clock each year keeps.
  python3 -I check_review_archive.py IN WORK VERIFICATION.csv        (IN also needs the archive's tables of placed calls; WORK as in plan.md)"""
import collections, csv, datetime as dt, glob, gzip, re, sys
import numpy as np
IN, WORK, CSV = sys.argv[1:4]; utc = dt.timezone.utc; total = np.zeros(6, int); rows = list(csv.DictReader(open(CSV)))
for y in range(2007, 2014):
    s = gzip.open(glob.glob(f'{IN}/{y}*Localisations_L_1.xml.gz')[0], 'rt', errors='replace').read()
    t = np.sort([dt.datetime.fromisoformat(v.replace('Z', '+00:00')).timestamp() for v in re.findall('<Event>([^<]+)', s)]); d = np.diff(t); n = np.histogram(d, [1, 8, 20, 30, 40, 50, 60])[0]
    if y in (2009, 2010, 2012): total += n
    a = np.load(f'{WORK}/arrivals_{y}.npy'); best = {}
    for h in range(-8, 9):                                  # human-checked right whale calls against our sounds, for each shift in hours
        hit = 0; k = 0
        for r in rows:
            if r['Year'] == str(y) and r['Verification'] == 'TP':
                x = dt.datetime.strptime(r['Date'] + ' ' + r['Time'], '%m/%d/%Y %H:%M:%S').replace(tzinfo=utc).timestamp() + 3600 * h; k += 1; hit += ((a[:, 1] == int(r['Channel'])) & (a[:, 0] >= x - 1) & (a[:, 0] < x + 9)).any()
        best[h] = hit / max(k, 1)
    top = sorted(best, key=best.get)[::-1][:2]; v = collections.Counter(r['Verification'] for r in rows if r['Year'] == str(y))
    print(y, 'gaps between calls in the archive table, 1-8, 8-20, 20-30, 30-40, 40-50, 50-60 s:', n.tolist(), '| checked calls meet our sounds best when shifted by', [f'{h} h ({best[h]:.0%})' for h in top], '| checked by hand: right', v['TP'], 'false', v['FP'], 'missed', v['FN'])
print('2009, 2010, 2012 together', total.tolist(), 'per second', np.round(total / [7, 12, 10, 10, 10, 10], 1).tolist())
