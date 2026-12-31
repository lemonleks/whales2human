"""Recount arrival identities and the frozen physical margins independently."""
import math
import runpy
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path

study = runpy.run_path(str(Path(__file__).with_name('score.py')))


def enumerate_by_emission(events):
    by_route = defaultdict(list)
    for tick, mic, routes in events:
        for route, u in routes.items():
            by_route[route].append((u, tick, mic))
    by_completion = defaultdict(list)
    for route, marks in by_route.items():
        marks.sort()
        for i, earliest in enumerate(marks):
            end = i + 1
            while end < len(marks) and marks[end][0] - earliest[0] < .008:
                end += 1
            for other in combinations(marks[i + 1:end], 2):
                trio = tuple(sorted((t, m, u) for u, t, m in (earliest, *other)))
                if len({m for _, m, _ in trio}) == 3:
                    by_completion[trio[-1][:2]].append((route, trio))
    streams, used = defaultdict(list), set()
    for final_mark, alternatives in sorted(by_completion.items()):
        available = [(label, trio) for label, trio in alternatives
                     if all((tick, mic) not in used for tick, mic, _ in trio)]
        if len(available) == 1:
            label, trio = available[0]
            streams[label].append(study['Mark'](trio))
            used.update((tick, mic) for tick, mic, _ in trio)
        elif available:
            used.add(final_mark)
    return streams


def point(knots, u):
    for a, b in zip(knots, knots[1:]):
        if a[0] <= u <= b[0]:
            offset = (u - a[0]) / (b[0] - a[0])
            return tuple((1 - offset) * x + offset * y for x, y in zip(a[1:], b[1:]))
    raise ValueError(('outside support', u))


def norm(a, b):
    return math.sqrt(sum((x - y)**2 for x, y in zip(a, b)))


def speed(knots):
    return max(norm(a[1:], b[1:]) / (b[0] - a[0]) for a, b in zip(knots, knots[1:]))


def independent_interval(mark, phones, path, sign, envelope):
    reference = 1495 if sign == 1 else 1514
    slo, shi = envelope.speed_range or (reference, reference)
    from_times, until_times = [path[0][0]], [path[-1][0]]
    for tick, receiver, u in mark.peaks:
        source = point(path, u)
        distance = norm(source[:2] + (sign * source[2],), phones[receiver])
        arrival_offset = abs((tick / 1e4 - u) * reference - distance) / reference
        travel_spread = max(abs(distance / c - distance / reference) for c in (slo, shi))
        displacement = (envelope.source_radius + envelope.receiver_radius) / slo
        span = (envelope.absolute + travel_spread + arrival_offset + displacement) * slo / (slo - speed(path))
        from_times.append(u - span)
        until_times.append(u + span)
    lower, upper = max(from_times), min(until_times)
    return (lower, upper) if lower <= upper else None


def margins(case, phones, tracks, envelope):
    first = tracks[case.a]
    second = tracks[abs(case.b)]
    i = independent_interval(case.cue, phones, first, 1, envelope)
    j = independent_interval(case.target, phones, second, -1 if case.b < 0 else 1, envelope)
    if i is None or j is None:
        return None
    lag = j[1] - i[0]
    if case.b < 0:
        return {'overlap': min(i[1], j[1]) - max(i[0], j[0]), 'emission': lag}
    track_gap = norm(point(first, sum(i) / 2), point(second, sum(j) / 2))
    widths = [((z[1] - z[0]) / 2) * speed(path) + envelope.source_radius
              for z, path in ((i, first), (j, second))]
    minimum = max(0, track_gap - sum(widths)) / (envelope.speed_range or (1495, 1495))[1]
    received = {}
    for m in case.triple:
        a = next(t for t, mic, _ in case.cue.peaks if mic == m)
        b = next(t for t, mic, _ in case.target.peaks if mic == m)
        received[m] = (b - a) * .0001 + envelope.difference
    return {'emission': lag, 'two': min(received[m] for m in case.triple[:2]),
            'three': min(received.values()), 'transit': lag - minimum, 'minimum_s': minimum}


def verify_witness(case, fit, phones, tracks):
    by_mark = []
    for mark, route, u in ((case.cue, case.a, fit[0]), (case.target, case.b, fit[1])):
        coordinate = point(tracks[route], u)
        residuals = {m: (tick / 10000 - u) - norm(coordinate, phones[m]) / 1495
                     for tick, m, _ in mark.peaks}
        assert max(map(abs, residuals.values())) <= .00705 + 1e-12
        by_mark.append(residuals)
    assert max(abs(by_mark[0][m] - by_mark[1][m]) for m in case.triple) <= .00310 + 1e-12


def components(cases):
    remaining = set(range(len(cases)))
    while remaining:
        seed = remaining.pop()
        frontier, found = [seed], [seed]
        while frontier:
            x = cases[frontier.pop()]
            connected = [j for j in remaining if (x.a, x.b) == (cases[j].a, cases[j].b)
                         and x.cue.keys & cases[j].cue.keys and x.target.keys & cases[j].target.keys]
            remaining.difference_update(connected)
            frontier.extend(connected)
            found.extend(connected)
        yield min((cases[i] for i in found), key=lambda case: (
            case.cue.completion, case.triple, case.target.completion))


def fixtures():
    # Under constant speed, the receivers on the left can see the correct order
    # even when the right-hand receiver witnesses B arriving first.
    a, b, c = 0, 1000, 1500
    def fixture(b_time, sensors, late_a=0):
        gaps = [b_time + (abs(b - receiver) - abs(a - receiver)) / c - late_a
                for receiver in sensors]
        return b_time, min(gaps[:2]), min(gaps), b_time - abs(a - b)/c
    assert min(fixture(.8, (-200, -50, 1050))) > 0
    assert min(fixture(.1, (-200, -50, -10))[:3]) > 0
    assert fixture(.1, (-200, -50, -10))[-1] < 0
    early, left, all_three, transit = fixture(.1, (-200, -50, 1050))
    assert early > 0 and left > 0 and all_three < 0 and transit < 0
    assert fixture(.8, (-200, -50, 1050), late_a=.2)[2] < 0
    print('four physical fixtures matched')


def main():
    fixtures()
    for day in (25, 30):
        parent = study['parent_module']()
        phones, tracks, cases = study['prepare'](parent, day)
        check_phones, check_tracks, independent = study['prepare'](parent, day, enumerate_by_emission)
        assert phones == check_phones and tracks == check_tracks and independent == cases
        print(f'{day} March: independent arrival and case reconstruction matched {len(cases)}')
        selected = {case.key for case in components(cases)}
        assert selected == {case.key for case in study['representatives'](cases)}
        count = Counter()
        for case in independent:
            fit = study['witness'](case, phones, tracks) if day == 25 else None
            if fit is not None:
                verify_witness(case, fit, phones, tracks)
            for name, envelope in study['ENVELOPES'].items():
                actual = study['audit'](case, phones, tracks, envelope)
                result = margins(case, check_phones, check_tracks, envelope)
                if result is None:
                    assert actual is None
                    continue
                assert actual is not None
                assert all(abs(actual[k] - r) < 1e-10 for k, r in result.items())
                if day == 30:
                    count[name, 'surface overlap'] += result['overlap'] >= 0
                elif fit is not None and case.key in selected:
                    count[name, 'witnessed unique'] += 1
                    count[name, 'third extra'] += result['three'] < -1e-6 <= result['two']
                    count[name, 'transit extra'] += (result['transit'] < -1e-6
                                                      <= min(result['emission'], result['three']))
        for name, what in sorted(count):
            print(day, name, what, count[name, what])


if __name__ == '__main__':
    main()
