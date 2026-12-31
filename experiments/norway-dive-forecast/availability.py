"""Audit only the timing of the existing annotations. No new score or threshold."""
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s


def indexed(m, c):
    slack = defaultdict(list)
    for tag in sorted(set(m['Deploy']) - {'sw19_255d'}):
        times = m['sfromtot'][m['Deploy'] == tag]
        origin = times[0]
        last = round((times[-1]-origin)/60)
        grid = np.arange(32, last+1)
        for i in np.flatnonzero(c['ind'] == tag):
            if c['label'][i] != 'CODA' or c['label_orig'][i] in ('clang', 'trumpet'):
                continue
            start, length = c['sfromtot'][i], c['duration'][i]
            minute = (start-origin)/60
            t = int(np.floor(minute))+1
            keep = grid[(grid-1 <= minute) & (minute < grid)]
            assert list(keep) == ([t] if 32 <= t <= last else [])
            if len(keep):
                margin = None
                if np.isfinite(length) and length >= 0:
                    margin = float((origin+t*60)-(start+length))
                    assert (margin >= 0) == ((start+length-origin)/60 <= t)
                slack[tag, t-2].append(margin)
    return slack


def show(name, keys, slack):
    ends = []
    late_only = unknown_only = 0
    values = []
    for key in sorted(keys):
        rows = slack[key]
        values.extend(rows)
        done = [v for v in rows if v is not None and v >= 0]
        if done:
            ends.append(max(done))
        elif None in rows:
            unknown_only += 1
        else:
            late_only += 1
    assert len(ends)+late_only+unknown_only == len(keys)
    print(name, 'minutes', len(keys), 'completed', len(ends), 'late_only', late_only,
          'unverified_with_unknown', unknown_only, 'rows', len(values),
          'late', sum(x is not None and x < 0 for x in values),
          'unknown', values.count(None), 'exact', values.count(0),
          'min_median_slack_s', *(f'{x:.6f}' for x in ([min(ends), np.median(ends)] if ends else [])))


def crosscheck(path):
    # Rebuild the same sets via #4475's relative end times and the fraction checker.
    # This route presumes complete durations, independently counted above.
    import check
    tracks = list(check.old.load(path))
    for entry in (False, True):
        m = check.Recount(tracks, entry)
        for paired in (False, True):
            margins = []
            for j, k in m.mark:
                if m.base((j, k), frozenset()) is None:
                    continue
                if paired and not m.earlier((j, k), frozenset(), False):
                    continue
                t = k if entry else k+2
                margins.append(60*(t-min(end for start, end in tracks[j].events
                                         if t-1 <= start < t)))
            available = [v for v in margins if v >= 0]
            print('recount', 'entry' if entry else 'movement', 'paired' if paired else 'scored',
                  len(available), 'of', len(margins), 'min_median_slack_s',
                  f'{min(available):.6f}', f'{np.median(available):.6f}')
        m.clear()


def main(path):
    m, c = s.read(path)
    mapping = s.blocks(m)
    slack = indexed(m, c)
    show('indexed', set(slack), slack)
    for entry in (False, True):
        raw = s.roster(m, c, entry)
        model = s.Forecast(raw, mapping, entry)
        enough = {k for k in model.keys if model.fold(k, frozenset())[1] >= (1 if entry else 8)}
        eligible, supported, paired = set(), set(), set()
        for i in model.targets:
            key = str(raw.tag[i]), int(raw.a[i])
            assert key in slack
            eligible.add(key)
            if model.group[i] in enough and model.baseline(i, frozenset()) is not None:
                supported.add(key)
                if model.previous(i, frozenset()):
                    paired.add(key)
        assert tuple(map(len, (eligible, supported, paired))) == (
            (19, 18, 6) if entry else (29, 28, 15))
        previous = set(slack)
        for label, keys in [('eligible', eligible), ('scored', supported), ('paired', paired)]:
            removed = Counter(mapping[k[:8]] for k, _ in previous-keys)
            print('Excluded at', label, *[f'{g}={n}' for g, n in sorted(removed.items())])
            show(label, keys, slack)
            previous = keys
        model.clear()
    crosscheck(path)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main(sys.argv[1])
