"""What does your detector lose when the sea gets louder? This makes copies of your recordings in which the animals are fainter and the background is as loud as before. Then run your detector over them

    python3 fade.py FOUND QUIET OUT LOW HIGH dB [dB ...]        for example: python3 fade.py found quiet copies 2500 7600 3 6 9 12
    python3 fade.py check                                       tries itself on made-up sound

FOUND   folder with recordings (WAV or FLAC, any number of channels) in which your detector has found something, and some in which it has not
QUIET   folder with recordings of the same recorder without these animals. Ten or more from different days are better than one
LOW HIGH  the band of your sounds in Hz, in which the background is measured

Writes OUT/3dB/NAME.flac and so on, and OUT/copies.csv. The copy of a recording x is a*x + b*q: a turns it down by so many dB, q is the quiet recording nearest in loudness, and b is such that the background
of the sum is that of x. All channels get the same a and b, so directions stay. The share of your detections that you find again in the copies is what you lose at a sea that is so much louder.
Look at what is found in QUIET itself first: it must be nothing. Needs numpy and soundfile"""

import csv
import pathlib
import sys

import numpy as np
import soundfile

CLOSE = 5  # quiet recordings, those nearest in loudness, that take turns
FAR = 6  # dB between the two backgrounds from which on a warning is printed


def background(path, low, high):
    """Energy of the background in the band, all channels together: the middle of each second in pieces of 10 ms, and the middle of the seconds. Single loud clicks do not count"""
    seconds = []
    with soundfile.SoundFile(path) as f:
        rate, piece = f.samplerate, f.samplerate // 100
        keep = (lambda q: (q >= low) & (q <= high))(np.fft.rfftfreq(rate, 1 / rate))
        assert keep.any(), f"{path}: no sound between {low} and {high} Hz at {rate} samples a second"
        for x in f.blocks(rate, dtype="float32", always_2d=True):
            if len(x) == rate:
                y = np.fft.irfft(np.fft.rfft(x, axis=0) * keep[:, None], rate, axis=0)
                seconds.append(np.median((y[: piece * 100] ** 2).sum(1).reshape(100, piece).mean(1)))
    assert seconds, f"{path}: shorter than a second"
    return float(np.median(seconds))


def fade(x, q, here, there, db):
    """x: sound turned down by db. q: quiet sound, repeated if it is shorter"""
    a = 10 ** (-db / 20)
    q = np.tile(q, (-(-len(x) // len(q)), 1))[: len(x)]
    return a * x + np.sqrt((1 - a * a) * here / there) * q


def main(found, quiet, out, low, high, *levels):
    found, quiet = (sorted(p for p in pathlib.Path(d).iterdir() if p.suffix.lower() in (".wav", ".flac")) for d in (found, quiet))
    out, low, high, levels = pathlib.Path(out), float(low), float(high), [float(v) for v in levels]
    assert found and quiet, "no WAV or FLAC files"
    sea = [(p, background(p, low, high)) for p in quiet]
    rows = []
    for n, path in enumerate(found):
        here = background(path, low, high)
        near = sorted(sea, key=lambda s: abs(np.log(s[1] / here)))[:CLOSE]
        other, there = near[n % len(near)]
        x, rate = soundfile.read(path, dtype="float32", always_2d=True)
        q, same = soundfile.read(other, dtype="float32", always_2d=True)
        assert same == rate and q.shape[1] == x.shape[1], f"{other} and {path} differ in samples a second or in channels"
        apart = 10 * np.log10(there / here)
        if abs(apart) > FAR:
            print(f"{path.name}: the quiet recording nearest in loudness is {apart:+.1f} dB away. Better find one that is nearer")
        for db in levels:
            y = fade(x, q, here, there, db)
            target = out / f"{db:g}dB" / f"{path.stem}.flac"
            target.parent.mkdir(parents=True, exist_ok=True)
            top = float(np.abs(y).max())
            if top >= 1:
                print(f"{target}: {np.mean(np.abs(y) >= 1):.2%} of the samples are too loud for the file and are cut")
            soundfile.write(target, np.clip(y, -1, 1 - 2**-23), rate, subtype="PCM_24")
            rows.append([path.name, f"{db:g}", other.name, f"{10 * np.log10(here):.1f}", f"{apart:+.1f}", f"{10 * np.log10(background(target, low, high) / here):+.2f}"])
    with open(out / "copies.csv", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["recording", "db_taken", "quiet_recording", "background_db", "quiet_against_it_db", "background_changed_db"], *rows])
    print(f"{len(rows)} copies of {len(found)} recordings. Background changed by {min(float(r[5]) for r in rows):+.2f} to {max(float(r[5]) for r in rows):+.2f} dB")


def check():
    """Clicks in noise: after 6 dB the clicks are half as high, and the noise is as it was"""
    import tempfile

    rng, rate = np.random.default_rng(1), 16000
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for name in ("found", "quiet"):
            (t / name).mkdir()
        click = np.zeros((rate * 20, 2))
        click[rate // 2 :: rate] = 0.5
        soundfile.write(t / "found" / "a.wav", 0.01 * rng.standard_normal(click.shape) + click, rate, subtype="PCM_24")
        for name, loud in (("b", 0.012), ("c", 0.008)):
            soundfile.write(t / "quiet" / f"{name}.wav", loud * rng.standard_normal((rate * 7, 2)), rate, subtype="PCM_24")
        main(t / "found", t / "quiet", t / "out", 1000, 7000, 0, 6)
        for db, high in ((0, 0.5), (6, 0.25)):
            y, _ = soundfile.read(t / "out" / f"{db}dB" / "a.flac")
            assert abs(y[rate // 2 :: rate].mean() - high) < 0.01, "clicks"
            assert abs(y[rate:rate + 7000].std() / 0.01 - 1) < 0.05, "noise"
    print("all right")


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        check()
    elif len(sys.argv) < 7:
        sys.exit(__doc__)
    else:
        main(*sys.argv[1:])
