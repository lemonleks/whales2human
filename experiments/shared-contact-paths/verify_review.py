'''Post hoc anchor census and synthetic arithmetic check for #2514.'''
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent


def anchor_census(wav_dir, retag):
    checker = run_path(str(HERE / 'check.py'))
    manifest = HERE.parent / 'stereo-caller-label.sha256'
    hashes = {name: digest for digest, name in map(str.split, manifest.read_text().splitlines())}
    if sha256(retag.read_bytes()).hexdigest() != hashes['S19A/dswp-2014-2016-retagged-maor-2025.csv']:
        raise ValueError('Retag checksum mismatch')
    audio = checker['extract_audio'](wav_dir, hashes)
    rows = checker['read_rows'](retag)
    counts = Counter()
    complete = rows_with_three = 0
    for row in rows.values():
        if not row['times']:
            continue
        complete += 1
        clip = audio[row['clip']]
        marks = Counter(
            checker['check_anchor'](clip, checker['frame'](row, i))
            for i in range(len(row['times']))
        )
        counts.update(marks)
        rows_with_three += marks['usable'] >= 3
    print(f"Anchor signal screen: {counts['usable']}/{counts.total()} marks pass")
    print(f"Failed stages: window {counts['coverage']}, rail {counts['rail']}, RMS {counts['rms']}")
    print(f"Complete rows with at least three passing marks: {rows_with_three}/{complete}")


def synthetic_check():
    score = run_path(str(HERE / 'score.py'))
    np = score['np']
    rng = np.random.default_rng(2002)
    size = len(score['BINS'])
    x = rng.normal(size=size) + 1j * rng.normal(size=size)
    second = rng.normal(size=size) + 1j * rng.normal(size=size)
    expected = .7 * score['phase'](1.25)
    direct = expected * x
    mixture = direct + .4 * second
    lag, recovered = score['transfer'](np.column_stack((x, direct)), 0)
    dual = score['cross_error'](x, mixture, [(expected, second[None, :])])
    single = score['cross_error'](x, mixture, [(expected, np.zeros((1, size)))])
    assert lag == 1.25 and np.max(np.abs(recovered - expected)) < 1e-12
    assert dual < 1e-24 and single > .05
    print(f'Held-bin check: delay {lag:.2f} samples; errors single {single:.6f}, dual {dual:.6f}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wav_dir', type=Path)
    parser.add_argument('retag', type=Path)
    args = parser.parse_args()
    anchor_census(args.wav_dir, args.retag)
    synthetic_check()


if __name__ == '__main__':
    main()
