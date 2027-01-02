import argparse
from collections import Counter
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
import struct
import wave

RATE = 120_000


def extract_audio(folder, hashes):
    audio = {}
    for clip in range(1204, 1423):
        path = folder / f'{clip}.wav'
        if sha256(path.read_bytes()).hexdigest() != hashes[f'S07/{clip}.wav']:
            raise ValueError(f'Checksum mismatch for {clip}')
        with wave.open(str(path)) as reader:
            if reader.getparams()[:3] != (2, 2, RATE):
                raise ValueError(f'Format mismatch for {clip}')
            audio[clip] = reader.readframes(reader.getnframes())
    return audio


def read_rows(path):
    with path.open(encoding='utf-8-sig', newline='') as table:
        records = dict(enumerate(list(csv.DictReader(table))[:218], 2))
    recording_order = list(dict.fromkeys(r['REC'] for r in records.values()))
    ordinal = {rec: i for i, rec in enumerate(recording_order)}
    ordered = sorted(records, key=lambda n: (ordinal[records[n]['REC']], int(records[n]['Whale']), n))
    clips = [clip for clip in range(1204, 1423) if clip != 1390]
    for line, clip in zip(ordered, clips, strict=True):
        row = records[line]
        start = Fraction(row['TsTo'])
        try:
            gaps = [Fraction(row[f'ICI{i}']) for i in range(1, int(row['nClicks']))]
        except (ValueError, KeyError):
            gaps = []
        valid = len(gaps) + 1 == int(row['nClicks']) and all(gap > 0 for gap in gaps)
        row['times'] = tuple(accumulate(gaps, initial=start)) if valid else ()
        row['clip'] = clip
        row['start'] = start
        row['frames'] = (1 + Fraction(row['Duration'])) * RATE
    return records


def close_pairs(rows):
    for a, b in combinations(rows, 2):
        if rows[a]['REC'] != rows[b]['REC'] or int(rows[a]['Whale']) == int(rows[b]['Whale']):
            continue
        left, right = rows[a]['times'], rows[b]['times']
        contacts = [(abs(left[i] - right[j]), i, j) for i, j in product(range(len(left)), range(len(right)))
                    if abs(left[i] - right[j]) <= Fraction(1, 1000)]
        if contacts:
            _, i, j = min(contacts)
            yield a, b, i, j


def align(pcm_a, pcm_b, estimated):
    matches = []
    # Deliberately compare bytes rather than the scorer's signed arrays.
    for delta in (-2, -1, 0, 1, 2):
        offset = estimated + delta
        begin_a, begin_b = max(0, offset) * 4, max(0, -offset) * 4
        width = min(len(pcm_a) - begin_a, len(pcm_b) - begin_b)
        if width >= 24000 and pcm_a[begin_a:begin_a+width] == pcm_b[begin_b:begin_b+width]:
            matches.append((offset, begin_a // 4, (begin_a + width) // 4))
    return matches


def frame(row, i):
    return round(RATE * (row['times'][i] - row['start'])) + RATE // 2


def frames(pcm, start, stop):
    if not 0 <= start <= stop <= len(pcm) // 4:
        return []
    return list(struct.iter_unpack('<hh', pcm[4*start:4*stop]))


def check_anchor(pcm, nominal):
    candidate = frames(pcm, nominal-120, nominal+121)
    if not candidate:
        return 'coverage'
    peak = max(range(241), key=lambda k: sum(v*v for v in candidate[k])) + nominal - 120
    cut = frames(pcm, peak-240, peak+240)
    if len(cut) != 480:
        return 'coverage'
    if any(abs(v) >= 32735 for sample in cut for v in sample):
        return 'rail'
    for channel in range(2):
        inner = sum(s[channel]**2 for s in cut[180:301])
        outer = sum(s[channel]**2 for s in cut[:30] + cut[-30:])
        if inner == 0 or inner * 60 < 25 * outer * 121:
            return 'rms'
    return 'usable'


def check_contact(rows, audio, a, b, i, j):
    ra, rb = rows[a], rows[b]
    ta, tb = ra['times'][i], rb['times'][j]
    recording = [(line, k, t) for line, row in rows.items() if row['REC'] == ra['REC']
                 for k, t in enumerate(row['times'])]
    excluded = {(a, i), (b, j)}
    if any((line, k) not in excluded and min(abs(t-ta), abs(t-tb)) <= Fraction(3, 1000)
           for line, k, t in recording):
        return 'third-mark', []
    pa, pb = audio[ra['clip']], audio[rb['clip']]
    if any(abs(len(p) // 4 - r['frames']) > 1 for p, r in ((pa, ra), (pb, rb))):
        return 'overlap', []
    offsets = align(pa, pb, round(RATE * (rb['start'] - ra['start'])))
    if len(offsets) != 1:
        return 'overlap', []
    offset, start, end = offsets[0]
    x, y = frame(ra, i), frame(rb, j) + offset
    center = round(Fraction(x + y, 2))
    if not start <= center-240 < center+240 <= end or abs(x - y) > 120:
        return 'contact-address', []
    if any(abs(v) >= 32735 for s in frames(pa, center-240, center+240) for v in s):
        return 'contact-window', []
    selections = []
    for line, ordinal, row in ((a, i, ra), (b, j, rb)):
        t = row['times'][ordinal]
        near = sorted((abs(u-t), k) for k, u in enumerate(row['times'])
                      if k != ordinal and abs(u-t) <= 1)[:3]
        if len(near) != 3:
            return 'three-anchors', []
        for _, k in near:
            if any((other, n) != (line, k) and abs(u - row['times'][k]) <= Fraction(6, 1000)
                   for other, n, u in recording):
                return 'anchor-overlap', []
        selections.extend((line, k+1, check_anchor(audio[row['clip']], frame(row, k))) for _, k in near)
    failures = [entry for entry in selections if entry[2] != 'usable']
    return ('anchor-signal' if failures else 'passes-anchor-signal'), failures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('wav_dir', type=Path)
    parser.add_argument('retag', type=Path)
    args = parser.parse_args()
    manifest = Path(__file__).resolve().parents[1] / 'stereo-caller-label.sha256'
    hashes = {name: sha for sha, name in (line.split() for line in manifest.read_text().splitlines())}
    if sha256(args.retag.read_bytes()).hexdigest() != hashes['S19A/dswp-2014-2016-retagged-maor-2025.csv']:
        raise ValueError('Retag checksum mismatch')
    audio = extract_audio(args.wav_dir, hashes)
    rows = read_rows(args.retag)
    counts = Counter()
    for a, b, i, j in close_pairs(rows):
        decision, detail = check_contact(rows, audio, a, b, i, j)
        counts[decision] += 1
        print('contact', a, b, i+1, j+1, decision, detail)
    print('contacts', sum(counts.values()), 'counts', dict(sorted(counts.items())))
    if counts['passes-anchor-signal']:
        raise SystemExit('Recount ends at anchor signal. A downstream model check is still needed.')
    print('No contact reached transfer fitting or calibration.')


if __name__ == '__main__':
    main()
