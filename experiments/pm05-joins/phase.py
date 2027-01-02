"""Replay the PM05 schedule audit from public names and FLAC headers."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import runpy

audit = runpy.run_path(str(Path(__file__).with_name("audit.py")))
RATE = audit["RATE"]
ON = 900 * RATE
CYCLE = 2 * ON


def outside(offset, length):
    phase = offset * RATE % CYCLE
    missed = min(phase + length, CYCLE) - max(phase, ON)
    missed = max(0, missed) + max(0, phase + length - CYCLE - ON)
    # Independently clip the file against both possible on windows.
    covered = sum(max(0, min(phase + length, start + ON) - max(phase, start))
                  for start in (0, CYCLE))
    assert covered + missed == length
    return missed


def main():
    rows = audit["inventory"]()
    listing = ''.join(f'{k} {g}\n' for k, g in rows).encode()
    assert sha256(listing).hexdigest() == '16dcf0e5b0df1cd3827c75b6e7ae68178fde70aa938753d062e453c9070fd0a0'
    starts = [datetime.strptime('20' + k[-17:-5], '%Y%m%d%H%M%S') for k, _ in rows]
    selected = []
    ordinary = 0
    for i, (a, b) in enumerate(zip(starts, starts[1:]), 1):
        step = int((b - a).total_seconds())
        assert step >= 1800
        residual = abs(step - 1800 * round(step / 1800))
        face = abs((a.minute % 30 - b.minute % 30) * 60 + a.second - b.second)
        assert residual == min(face, 1800 - face)
        if step == 1800:
            ordinary += 1
            assert residual == 0
        else:
            selected.append((i, step, residual))
    print('ordinary', ordinary, 'exceptions', len(selected))
    with ThreadPoolExecutor(4) as pool:
        headers = list(pool.map(audit['header'], [rows[i] for i, _, _ in selected]))
    digest = sha256(b''.join(headers)).hexdigest()
    assert digest == 'e319ba3fa69861187cdbe28510d4dd9b000ad75e1c14cb1e1890bca576f7881c'
    print('headers', digest)
    dates = defaultdict(list)
    totals = [0, 0, 0, 0]
    largest = max(s[2] for s in selected)
    for (i, step, residual), header in zip(selected, headers):
        length = audit['samples'](header)
        assert 0 < length <= CYCLE
        offset = int((starts[i] - starts[0]).total_seconds())
        losses = [outside(elapsed, length) for elapsed in (offset, step, 0)]
        dates[starts[i-1].date()].append((residual, *[2*x > length for x in losses]))
        totals = [a+b for a, b in zip(totals, [length, *losses])]
        if residual <= 1 or residual == largest:
            print('example', starts[i-1], step, residual, length/RATE, losses[0]/RATE)
    print('left date, n, violations, max seconds, majority outside fixed/local/oracle')
    for day, records in dates.items():
        distances, *flags = zip(*records)
        print(day, len(records), sum(r > 1 for r in distances), max(distances),
              *map(sum, flags))
    print('seconds total and outside', *[round(x/RATE, 6) for x in totals])
    for group in (dates, [d for d in dates if d.month == 6]):
        counts = [sum(row[0] > 1 for row in dates[d]) for d in group]
        print('violations, leave-one-date range', sum(counts),
              sum(counts)-max(counts), sum(counts)-min(counts))


if __name__ == '__main__':
    main()
