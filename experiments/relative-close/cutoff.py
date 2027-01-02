"""Try to change a frozen cue using marks or pressure at the wrong time."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import SOURCE, Opening, candidates, checked, features, pair, parse, pressure


def contrasts():
    stream = ('sw106a', 'part', '1', 2)
    def call(line, start, fourth):
        return Opening(line, stream, D(start), (D('.1'),)*3+(D(fourth),), True)

    starts = Counter([D(0), D(5)])
    for first, last, expected in [('.15', '.12', (1, -1)), ('.09', '.08', (1, 1)), ('.10', '.10', (0, 0))]:
        cue = pair(call(2, 0, first), call(3, 5, last), starts, [D(0), D(5)])
        assert cue.directions[:2] == expected
    print('Synthetic disagreement, agreement and tie recovered')


def audit(source, sensors):
    cues, records = pressure(sensors, candidates(source))
    clocks, streams = defaultdict(list), defaultdict(list)
    with checked(source, SOURCE).open(encoding='utf8', newline='') as f:
        raw = dict(enumerate(csv.DictReader(f), 2))
    for i, row in raw.items():
        c = parse(i, row)
        clocks[c.stream[0]].append(c.start)
        streams[c.stream].append(c)
    for c in cues:
        # Present only the visible prefixes, insert an onset exactly at release.
        prefix = []
        for item in (c.prev, c.now):
            r = raw[item.line]
            cut = {k: r[k] for k in ('Tag', 'Whale', 'REC', 'Bout', 'TsTo', 'Focal', 'ICI1', 'ICI2', 'ICI3', 'ICI4')}
            prefix.append(parse(item.line, cut))
        starts = Counter(x.start for x in streams[c.now.stream] if x.start < c.t)
        clock = sorted(x for x in clocks[c.tag] if x < c.t) + [c.t]
        assert pair(*prefix, starts, clock) == c
        p, fs = records[c.tag]
        for offset in (-21, -1, 0, 1):
            end = int((c.t+offset)*fs)+1
            assert features(c, p[:end], fs, offset) == features(c, p, fs, offset)
    print(len(cues), 'prefixes unchanged; four pressure truncations per cue')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    contrasts()
    audit(*map(Path, sys.argv[1:]))
