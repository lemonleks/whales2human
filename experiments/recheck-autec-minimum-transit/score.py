"""Frozen AUTEC reply audit. Run with --cases to emit private case evidence."""
import argparse
import hashlib
import math
import subprocess
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache
from itertools import combinations, product
from pathlib import Path

BASE = '39df4cc25ff3271bc66df2bb73a8aa34e459c36d'
ROOT = Path(__file__).resolve().parents[2]
PARENT_PATH = 'experiments/echo-reply/score.py'
PARENT_HASH = '88dcc8bc589193276b9bdd77440c0115417c34e2f582674f9ac189eccda71bf9'
EPSILON = 1e-6


def read_pinned(path, digest):
    source = ROOT / path
    data = source.read_bytes() if source.is_file() else subprocess.check_output(
        ['git', 'show', f'{BASE}:{path}'], cwd=ROOT)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Input digest mismatch for {path}')
    return data.decode('utf-8')


def parent_module():
    parent = {'__name__': 'frozen_parent', '__file__': str(ROOT / PARENT_PATH)}
    exec(compile(read_pinned(PARENT_PATH, PARENT_HASH), PARENT_PATH, 'exec'), parent)
    def input_text(name):
        data = read_pinned(f'experiments/echo-ears/{name}', parent['PINS'][name])
        declaration = {'count.py': 'MICROPHONES = ', 'after.py': 'SEVERAL = '}.get(name)
        if declaration is not None:
            return next(line for line in data.splitlines() if line.startswith(declaration))
        return data

    parent['read'] = input_text
    return parent


@dataclass(frozen=True)
class Mark:
    peaks: tuple

    @property
    def completion(self):
        return max(tick for tick, _, _ in self.peaks)

    @property
    def keys(self):
        return frozenset((mic, tick) for tick, mic, _ in self.peaks)


@dataclass(frozen=True)
class Case:
    triple: str
    a: int
    b: int
    cue: Mark
    target: Mark
    hit: bool

    @property
    def key(self):
        return self.triple, self.a, self.cue.completion, self.b

    @property
    def order(self):
        return self.cue.completion, self.triple, self.target.completion

    @property
    def block(self):
        return self.cue.completion // 3_000_000


@dataclass(frozen=True)
class Envelope:
    absolute: float
    difference: float
    source_radius: float
    receiver_radius: float
    speed_range: tuple


ENVELOPES = {
    'nominal': Envelope(.00705, .00310, 0, 0, None),
    'stress': Envelope(.02405, .01210, 300, 10, (1400, 1600)),
}


def reconstruct(events):
    bins = defaultdict(list)
    used = set()
    streams = defaultdict(list)
    mics = sorted({mic for _, mic, _ in events})
    for serial, (tick, mic, labels) in enumerate(events):
        matches = []
        for route, u in labels.items():
            index = math.floor(u / .008)
            other = [m for m in mics if m != mic]
            neighbors = [
                [(num, v) for k in range(index - 1, index + 2)
                 for num, v in bins[route, m, k] if num not in used and abs(v - u) < .008]
                for m in other
            ]
            for (i, v), (j, w) in product(*neighbors):
                if abs(v - w) < .008:
                    matches.append((route, ((tick, mic, u), (events[i][0], other[0], v),
                                            (events[j][0], other[1], w)), i, j))
        if len(matches) == 1:
            route, peaks, i, j = matches[0]
            streams[route].append(Mark(tuple(sorted(peaks))))
            used.update((serial, i, j))
        elif not matches:
            for route, u in labels.items():
                bins[route, mic, math.floor(u / .008)].append((serial, u))
    return streams


def prepare(parent, day, enumerate_marks=reconstruct):
    phones, peaks, tracks, end = parent['inputs'](day)
    tracks = {track: tuple(knots) for track, knots in tracks.items()}
    projected = {m: list(parent['project'](phones, peaks, tracks, m, 0)) for m in phones}
    issued = Counter()
    resolved = []
    for mics in combinations(sorted(phones), 3):
        triple = ''.join(mics)
        events = sorted(event for m in mics for event in projected[m])
        parent_streams, _ = parent['group'](events)
        streams = enumerate_marks(events)
        if {route: [mark.completion for mark in marks] for route, marks in streams.items()} != dict(parent_streams):
            raise ValueError(f'Parent assignment mismatch for {day} {triple}')
        for _, a, tick, b, _, _, target, hits in parent['decisions'](
                parent_streams, tracks, end, triple, Counter()):
            issued['surface' if b < 0 else 'direct'] += 1
            if target is None:
                continue
            cue = next(mark for mark in streams[a] if mark.completion == tick)
            outcome = next(mark for mark in streams[b] if mark.completion == target)
            resolved.append(Case(triple, a, b, cue, outcome, bool(hits[2])))
    by_type = Counter('surface' if case.b < 0 else 'direct' for case in resolved)
    hits = Counter(('surface' if x.b < 0 else 'direct') for x in resolved if x.hit)
    expected = ((937, 718, 35), (0, 0, 0)) if day == 25 else ((0, 0, 0), (95, 74, 54))
    for kind, target in zip(('direct', 'surface'), expected):
        observed = (issued[kind], by_type[kind], hits[kind])
        if observed != target:
            raise ValueError((day, kind, observed, target))
    return phones, tracks, resolved


@cache
def maximum_speed(knots):
    if len(knots) < 2 or any(not all(map(math.isfinite, k)) or k[3] < 0 for k in knots):
        raise ValueError('Invalid track geometry')
    slopes = []
    for a, b in zip(knots, knots[1:]):
        if b[0] <= a[0]:
            raise ValueError('Non-increasing track knots')
        slopes.append(math.dist(a[1:], b[1:]) / (b[0] - a[0]))
    speed = max(slopes)
    if speed >= 1400:
        raise ValueError('Track invalidates the monotone speed bound')
    return speed


def location(knots, moment, surface=False):
    index = min(max(1, bisect_right(knots, (moment,))), len(knots) - 1)
    a, b = knots[index - 1:index + 1]
    ratio = (moment - a[0]) / (b[0] - a[0])
    x, y, z = (v + ratio * (w - v) for v, w in zip(a[1:], b[1:]))
    return x, y, -z if surface else z


def outer(mark, phones, knots, surface, envelope):
    nominal = 1514 if surface else 1495
    slower, faster = envelope.speed_range or (nominal, nominal)
    radius = envelope.source_radius + envelope.receiver_radius
    reciprocal = max(abs(1 / speed - 1 / nominal) for speed in (slower, faster))
    low, high = knots[0][0], knots[-1][0]
    for tick, mic, u in mark.peaks:
        d = math.dist(location(knots, u, surface), phones[mic])
        residual = abs(tick / 10000 - u - d / nominal)
        width = (envelope.absolute + residual + radius / slower + d * reciprocal)
        width /= 1 - maximum_speed(knots) / slower
        low, high = max(low, u - width), min(high, u + width)
    return (low, high) if low <= high else None


def arrival(knots, phone, u):
    return u + math.dist(location(knots, u), phone) / 1495


def invert(knots, phone, t):
    low, high = knots[0][0], knots[-1][0]
    for _ in range(45):
        mid = (low + high) / 2
        if arrival(knots, phone, mid) < t:
            low = mid
        else:
            high = mid
    return (low + high) / 2


@cache
def witness_candidates(mark, phone_items, knots):
    phones = dict(phone_items)
    low, high = knots[0][0], knots[-1][0]
    for tick, mic, _ in mark.peaks:
        t = tick / 10000
        error = ENVELOPES['nominal'].absolute
        if (t + error < arrival(knots, phones[mic], low)
                or t - error > arrival(knots, phones[mic], high)):
            return ()
        low = max(low, invert(knots, phones[mic], t - error))
        high = min(high, invert(knots, phones[mic], t + error))
    if low > high:
        return ()
    moments = [(low + high) / 2, low, high]
    moments.extend(low + j * .0005 for j in range(1, math.floor((high - low) / .0005) + 1))
    results = []
    for u in moments:
        residuals = tuple(t / 10000 - arrival(knots, phones[m], u)
                          for t, m, _ in sorted(mark.peaks, key=lambda x: x[1]))
        if all(abs(r) <= ENVELOPES['nominal'].absolute + 1e-12 for r in residuals):
            results.append((u, residuals))
    return tuple(results)


def witness(case, phones, tracks):
    phone_items = tuple(sorted(phones.items()))
    earlier = witness_candidates(case.cue, phone_items, tracks[case.a])
    later = witness_candidates(case.target, phone_items, tracks[case.b])
    for (a, ar), (b, br) in product(earlier, later):
        if all(abs(x - y) <= ENVELOPES['nominal'].difference for x, y in zip(ar, br)):
            return a, b
    return None


def audit(case, phones, tracks, envelope):
    a, b = case.a, abs(case.b)
    ai = outer(case.cue, phones, tracks[a], False, envelope)
    bi = outer(case.target, phones, tracks[b], case.b < 0, envelope)
    if ai is None or bi is None:
        return None
    lo_a, hi_a = ai
    lo_b, hi_b = bi
    order = hi_b - lo_a
    if case.b < 0:
        overlap = min(hi_a, hi_b) - max(lo_a, lo_b)
        return {'overlap': overlap, 'emission': order}
    ta = {mic: tick for tick, mic, _ in case.cue.peaks}
    tb = {mic: tick for tick, mic, _ in case.target.peaks}
    margins = [(tb[m] - ta[m]) / 10000 + envelope.difference for m in case.triple]
    ap = location(tracks[a], (lo_a + hi_a) / 2)
    bp = location(tracks[b], (lo_b + hi_b) / 2)
    radius = 2 * envelope.source_radius
    radius += (maximum_speed(tracks[a]) * (hi_a - lo_a) + maximum_speed(tracks[b]) * (hi_b - lo_b)) / 2
    distance = max(0., math.dist(ap, bp) - radius)
    transit = distance / (envelope.speed_range[1] if envelope.speed_range else 1495)
    return {'emission': order, 'two': min(margins[:2]), 'three': min(margins),
            'transit': order - transit, 'minimum_s': transit}


def representatives(cases):
    parents = list(range(len(cases)))
    def root(index):
        while parents[index] != index:
            index = parents[index]
        return index
    seen = {}
    for index, case in enumerate(cases):
        for a_peak, b_peak in product(case.cue.keys, case.target.keys):
            key = case.a, case.b, a_peak, b_peak
            earlier = seen.setdefault(key, index)
            parents[root(index)] = root(earlier)
    groups = defaultdict(list)
    for index, case in enumerate(cases):
        groups[root(index)].append(case)
    return [min(group, key=lambda case: case.order) for group in groups.values()]


def flags(margins):
    emission, two, three, transit = (margins[k] < -EPSILON for k in ('emission', 'two', 'three', 'transit'))
    return emission, two, three, transit, three and not two, transit and not emission and not three


def summarize(label, rows, envelope, detailed):
    witnessed = [(case, bits[envelope]) for case, fit, bits in rows if fit and bits[envelope] is not None]
    if label == 'surface':
        compatible = sum(m['overlap'] >= 0 for _, m in witnessed)
        hit_compatible = sum(c.hit and m['overlap'] >= 0 for c, m in witnessed)
        print(label, envelope, 'resolved/overlap/hits-overlap', len(witnessed), compatible, hit_compatible)
        return None
    counted = [flags(m) for _, m in witnessed]
    tally = tuple(sum(row[i] for row in counted) for i in range(6))
    print(label, envelope, 'witnessed/emission/two/three/transit/third-extra/transit-extra', len(witnessed), *tally)
    if not detailed:
        return None
    block_counts = Counter(case.block for case, _ in witnessed)
    by_block = {}
    for index in (4, 5):
        by_block[index] = Counter(case.block for (case, _), row in zip(witnessed, counted) if row[index])
    if witnessed:
        margin_values = [m['transit'] for _, m in witnessed]
        minimum_delays = [m['minimum_s'] for _, m in witnessed]
        print(label, envelope, 'transit margin min/max; transit lower bound min/max',
              *(f'{x:.6f}' for x in (min(margin_values), max(margin_values),
                                    min(minimum_delays), max(minimum_delays))))
    print(label, envelope, 'blocks witnessed', dict(sorted(block_counts.items())),
          'third-extra', dict(sorted(by_block[4].items())), 'transit-extra', dict(sorted(by_block[5].items())))
    for index, name in ((4, 'third-extra'), (5, 'transit-extra')):
        drop_block = [tally[index] - by_block[index][block] for block in block_counts]
        drop_mic = [sum(row[index] for (case, _), row in zip(witnessed, counted) if mic not in case.triple)
                    for mic in 'ABCEF']
        print(label, envelope, name, 'omit-block', sorted(drop_block), 'omit-ABCEF', drop_mic)
    return len(witnessed), len(block_counts), tally, by_block


def evaluate(phones, tracks, cases, surface):
    return [(case, True if surface else witness(case, phones, tracks),
             {name: audit(case, phones, tracks, envelope) for name, envelope in ENVELOPES.items()})
            for case in cases]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cases', action='store_true')
    args = parser.parse_args()
    parent = parent_module()
    for day in (25, 30):
        phones, tracks, cases = prepare(parent, day)
        surface = day == 30
        rows = evaluate(phones, tracks, cases, surface)
        if args.cases:
            for case, fit, margins in rows:
                print(day, case.key, f'hit={int(case.hit)}', 'A', sorted(case.cue.keys),
                      'B', sorted(case.target.keys), 'witness', fit, 'margins', margins)
            continue
        if surface:
            print('March 30: 95 issued, 74 resolved, 54 newest-A hits')
            for envelope in ENVELOPES:
                summarize('surface', rows, envelope, False)
            continue
        selected = {case.key for case in representatives(cases)}
        unique = [row for row in rows if row[0].key in selected]
        print('March 25: 937 issued, 718 resolved, 35 newest-A hits')
        print('direct representatives', len(unique), 'unverified', sum(not row[1] for row in unique))
        print('direct raw unverified', sum(not row[1] for row in rows))
        summaries = {}
        for envelope in ENVELOPES:
            summarize('all', rows, envelope, False)
            summarize('newest-A hits', [row for row in rows if row[0].hit], envelope, False)
            summaries[envelope] = summarize('unique', unique, envelope, True)
        for index, name in ((4, 'third receiver'), (5, 'minimum transit')):
            n, blocks, _, stress = summaries['stress']
            nominal = summaries['nominal'][2][index]
            sufficient = n >= 50 and blocks >= 3
            verdict = ('robust additions' if sufficient and len(stress[index]) >= 2 else
                       'no nominal additions' if sufficient and not nominal else 'inconclusive')
            print('VERDICT', name, verdict)


if __name__ == '__main__':
    main()
