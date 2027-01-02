"""Reconstruct the risk set independently for each acquisition design."""
from collections import defaultdict
from typing import NamedTuple
from archive import rows, dates, week


class Case(NamedTuple):
    unit: str
    file: str
    start: float
    seconds: int
    direction: str
    counts: str

    @property
    def block(self):
        return week(self.file)


def starts(times, seconds):
    previous = float('-inf')
    for t in sorted(times):
        if 60 <= t <= seconds - 60 and t - previous > 90:
            yield t
        previous = t


def load():
    east, west, used = [], [], set()
    for year in (2022, 2023, 2024):
        prefix = f'slow-listeners/{year}-'
        lengths = {r['recording']: int(r['seconds']) for r in rows(prefix + 'recordings.csv')}
        bouts = defaultdict(list)
        for r in rows(prefix + 'bouts.csv'):
            name = r['recording']
            bouts[name].append(float(r['begin']))
            used |= dates(name, lengths[name])
        if year == 2023:
            continue
        tracks = defaultdict(list)
        for r in rows(prefix + 'listeners.csv'):
            if r['who'] == 'listener':
                tracks[r['recording']].append(r)
        possible = sum(len(b) for b in bouts.values())
        eligible = joined = 0
        for name, times in bouts.items():
            for t in starts(times, lengths[name]):
                eligible += 1
                joined += bool(tracks[name])
                for r in tracks[name]:
                    east.append(Case(name.split('.')[0], name, t, lengths[name],
                                     r['bearing'], r['clicks_in_5s']))
        print(year, 'bouts / eligible / with listeners', possible, eligible, joined)
    skipped = 0
    for r in rows('slow-listeners-gulf/cases.csv'):
        if r['who'] != 'listener':
            continue
        t, d = float(r['begin']), int(r['seconds'])
        if 60 <= t <= d - 60:
            west.append(Case(r['recorder'], r['recording'], t, d, r['bearing'], r['clicks_in_5s']))
        else:
            skipped += 1
    print('interior prepaired listener rows outside 60 s', skipped)
    if {a.file for a in east} & {a.file for a in west}:
        raise ValueError('shared recording')
    return {'entrance': east, 'interior': west}, used
