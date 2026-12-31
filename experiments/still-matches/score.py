"""Run from this checkout with the external data root as the only argument."""
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pool import HERE, load, original, compatible
from solve import distance, solve, totals


def contrast(a, b, shift=None):
    u, v = (a.r, b.r) if shift is None else (a.shifted[shift], b.shifted[shift])
    return u-v, abs(v)-abs(u), max(u, 0)-max(v, 0), max(-v, 0)-max(-u, 0)


def average(rows):
    return tuple(mean(x) for x in zip(*rows))


def days(pairs, shift=None):
    group = defaultdict(lambda: defaultdict(list))
    for a, b in pairs:
        group[a.day][a.tag].append(contrast(a, b, shift))
    return {d: average(average(v) for v in tags.values()) for d, tags in sorted(group.items())}


def fmt(values):
    return ' '.join(f'{v:.6f}' for v in values)


def reference(slots):
    pairs = original(slots)
    manifest = [line for line in (HERE.parent/'still-bouts/result.txt').read_text().splitlines()
                if line.startswith('all pairs ')]
    assert ['all pairs '+' '.join(f'{a.line}/{b.line}' for a, b in pairs)] == manifest
    second = (HERE.parent/'still-bouts/verify.txt').read_text().splitlines()
    assert sorted(f'{a.line}-{b.line}' for a, b in pairs) == sorted(
        token for line in second if ' pairs ' in line for token in line.split()[2:])
    assert Counter(x.role for x in slots) == {0: 38, 1: 24}
    assert Counter(a.tag for a, b in pairs) == {
        'sw061b': 2, 'sw078a': 1, 'sw085a': 8, 'sw090a': 2, 'sw119a': 1, 'sw119b': 1}
    r, h, d, u = average(days(pairs).values())
    assert abs(r-2.676795463) <= 1e-6 and abs(u-2.054) < 0.001
    assert f'independent d u {fmt((d, u))}' in (HERE.parent/'depth-components/result.txt').read_text()
    print('reproduced R H D U', fmt((r, h, d, u)))
    return pairs


def stress(name, pairs):
    for i, mode in enumerate(['-60', '-1', '+1', 'clear', 'start']):
        shift = i if i < 3 else None
        def ok(e):
            if shift is not None:
                return e.shifted[shift] is not None
            return e.clear if mode == 'clear' else e.before
        kept = [(a, b) for a, b in pairs if ok(a) and ok(b)]
        daily = days(kept, shift)
        print('stress', name, mode, len(kept), len({a.tag for a, _ in kept}), len(daily),
              fmt(average(days(kept).values())[:2]), fmt(average(daily.values())[:2]))


def main(folder):
    pool, slots = load(folder)
    ref = reference(slots)
    all_pairs = defaultdict(list)
    print('witness schedule tag R H D U total_abs_b_m z_m lag_s 0/1_source_lines')
    for tag in sorted({a.tag for a, b in ref}):
        rows = [a for a in pool if a.tag == tag]
        baseline = [(a, b) for a, b in ref if a.tag == tag]
        print('edges', tag, sum(compatible(a, b) for a in rows for b in rows))
        def record(name, pairs):
            all_pairs[name].extend(pairs)
            print('witness', name, tag, fmt(average(contrast(*p) for p in pairs)),
                  fmt(totals(pairs, distance)), *(f'{a.line}/{b.line}' for a, b in pairs))
        record('parent', baseline)
        record('trend', solve(rows, baseline, 'b'))
        for prefix in ['guard', 'free']:
            for stat in ['R', 'H']:
                for label in ['min', 'max']:
                    record(prefix+'-'+stat+label, solve(rows, baseline, stat,
                                                       label == 'max', prefix == 'guard'))
    print('scope schedule [date or omitted date] R H D U')
    for name, pairs in all_pairs.items():
        daily = days(pairs)
        print('overall', name, fmt(average(daily.values())))
        for day, v in daily.items():
            print('date', name, day, fmt(v))
            print('omit', name, day, fmt(average(x for d, x in daily.items() if d != day)))
    print('stress schedule seconds_or_screen kept_pairs tags dates nominal_R H checked_R H')
    for name in ['parent', 'trend', 'guard-Rmin']:
        stress(name, all_pairs[name])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
