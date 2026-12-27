"""What does your detector lose when the sea gets louder? This makes copies of your recordings in which the animals are fainter and the background is as loud as before. Then run your detector over them

    python3 fade.py FOUND QUIET OUT LOW HIGH dB [dB ...]        for example: python3 fade.py found quiet copies 2500 7600 3 6 9 12
    python3 fade.py check                                       tries itself on made-up sound

FOUND   folder with recordings (WAV or FLAC, any number of channels) in which your detector has found something, and some in which it has not
QUIET   folder with recordings of the same recorder without these animals. Ten or more from different days are better than one
LOW HIGH  the band of your sounds in Hz, in which the background is measured

Writes OUT/3dB/NAME.flac and so on, and OUT/copies.csv. The copy of a recording x is a*x + b*q: a turns it down by so many dB, q is the quiet recording nearest in loudness, and b is such that the background
of the sum is that of x in each stretch of some seconds, so a noise that comes and goes stays as it was. All channels get the same a and b, so directions stay. The share of your detections that you find again in
the copies is what you lose at a sea that is so much louder. Look at what is found in QUIET itself first: it must be nothing. Needs numpy and soundfile"""

import csv
import pathlib
import sys

import numpy as np
import soundfile

CLOSE = 5  # quiet recordings, those nearest in loudness, that take turns
FAR = 6  # dB between the two backgrounds from which on a warning is printed
STRETCH = 11  # s, over which the background is taken as one
OFF = 3  # dB in a single second from which on it is said


def background(path, low, high):
    """Energy of the background in the band for each second, all channels together: the middle of its pieces of 10 ms, so that single loud clicks do not count. First the middle over some seconds around, then as it is"""
    seconds = []
    with soundfile.SoundFile(path) as f:
        rate, piece = f.samplerate, f.samplerate // 100
        q = np.fft.rfftfreq(rate, 1 / rate)
        keep = (q >= low) & (q <= high)
        assert keep.any(), f"{path}: no sound between {low} and {high} Hz at {rate} samples a second"
        for x in f.blocks(rate, dtype="float32", always_2d=True):
            if len(x) == rate:
                y = np.fft.irfft(np.fft.rfft(x, axis=0) * keep[:, None], rate, axis=0)
                seconds.append(np.median((y[: piece * 100] ** 2).sum(1).reshape(100, piece).mean(1)))
    assert seconds, f"{path}: shorter than a second"
    e = np.array(seconds)
    assert e.max() > 0, f"{path}: silent in this band"
    e = np.maximum(e, e[e > 0].min())
    wide = np.pad(e, STRETCH // 2, mode="reflect") if len(e) > STRETCH else np.pad(e, STRETCH // 2, mode="edge")
    return np.median(np.lib.stride_tricks.sliding_window_view(wide, STRETCH), axis=1), e


def fade(x, q, here, there, db, rate):
    """x: sound turned down by db. q: quiet sound, repeated if it is shorter. here, there: their background second by second"""
    a, t = 10 ** (-db / 20), np.arange(len(x))
    own = np.interp(t / rate, np.arange(len(here)) + 0.5, here)
    other = np.interp((t % len(q)) / rate, np.arange(len(there)) + 0.5, there)
    return (a * x + np.sqrt((1 - a * a) * own / other)[:, None] * q[t % len(q)]).astype("f4")


def main(found, quiet, out, low, high, *levels):
    found, quiet = (sorted(p for p in pathlib.Path(d).iterdir() if p.suffix.lower() in (".wav", ".flac")) for d in (found, quiet))
    out, low, high, levels = pathlib.Path(out), float(low), float(high), [float(v) for v in levels]
    assert found and quiet, "no WAV or FLAC files"
    assert len({p.stem for p in found}) == len(found), "two recordings of one name, as WAV and as FLAC"
    assert not (out / "copies.csv").exists(), f"{out} has copies already, take a new folder"
    sea = [(p, background(p, low, high)[0]) for p in quiet]
    rows = []
    for n, path in enumerate(found):
        here, second = background(path, low, high)
        near = sorted(sea, key=lambda s: abs(np.log(np.median(s[1]) / np.median(here))))[:CLOSE]
        other, there = near[n % len(near)]
        x, rate = soundfile.read(path, dtype="float32", always_2d=True)
        q, same = soundfile.read(other, dtype="float32", always_2d=True)
        assert same == rate and q.shape[1] == x.shape[1], f"{other} and {path} differ in samples a second or in channels"
        apart = 10 * np.log10(np.median(there) / np.median(here))
        if abs(apart) > FAR:
            print(f"{path.name}: the quiet recording nearest in loudness is {apart:+.1f} dB away. Better find one that is nearer")
        for db in levels:
            y = fade(x, q, here, there, db, rate)
            target = out / f"{db:g}dB" / f"{path.stem}.flac"
            target.parent.mkdir(parents=True, exist_ok=True)
            top = float(np.abs(y).max())
            if top >= 1:
                print(f"{target}: {np.mean(np.abs(y) >= 1):.2%} of the samples are too loud for the file and are cut")
            soundfile.write(target, np.clip(y, -1, 1 - 2**-23), rate, subtype="PCM_24")
            smooth, raw = background(target, low, high)
            change, single = 10 * np.log10(smooth / here), 10 * np.log10(raw / second)
            if np.any(np.abs(single) > OFF):
                print(f"{target}: in {np.sum(np.abs(single) > OFF)} of {len(single)} seconds the noise is more than {OFF} dB off, up to {single[np.abs(single).argmax()]:+.1f} at second {np.abs(single).argmax()}. Is there a gap in the sound?")
            rows.append([path.name, f"{db:g}", other.name, f"{10 * np.log10(np.median(here)):.1f}", f"{apart:+.1f}", f"{np.median(change):+.2f}", f"{np.abs(single).max():.1f}", int(np.sum(np.abs(single) > OFF))])
    with open(out / "copies.csv", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["recording", "db_taken", "quiet_recording", "background_db", "quiet_against_it_db", "background_changed_db", "most_in_a_second_db", f"seconds_over_{OFF}_db"], *rows])
    print(f"{len(rows)} copies of {len(found)} recordings. Background changed by {min(float(r[5]) for r in rows):+.2f} to {max(float(r[5]) for r in rows):+.2f} dB, in a single second by {max(float(r[6]) for r in rows):.1f} at most")


def check():
    """Clicks in noise that gets ten times as strong halfway: after 6 dB the clicks are half as high, and the noise is as it was in both halves"""
    import tempfile

    rng, rate = np.random.default_rng(1), 16000
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for name in ("found", "quiet"):
            (t / name).mkdir()
        click = np.zeros((rate * 60, 2))
        click[rate // 2 :: rate] = 0.5
        loud = np.where(np.arange(len(click)) < 30 * rate, 0.003, 0.01)[:, None]
        soundfile.write(t / "found" / "a.wav", loud * rng.standard_normal(click.shape) + click, rate, subtype="PCM_24")
        for name, level in (("b", 0.012), ("c", 0.008)):
            soundfile.write(t / "quiet" / f"{name}.wav", level * rng.standard_normal((rate * 17, 2)), rate, subtype="PCM_24")
        main(t / "found", t / "quiet", t / "out", 1000, 7000, 0, 6)
        for db, high in ((0, 0.5), (6, 0.25)):
            y, _ = soundfile.read(t / "out" / f"{db}dB" / "a.flac")
            assert abs(y[rate // 2 :: rate].mean() - high) < 0.01, "clicks"
            for second, level in ((12, 0.003), (48, 0.01)):
                assert abs(y[second * rate : second * rate + 7000].std() / level - 1) < 0.08, f"noise at second {second}"
    print("all right")


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        check()
    elif len(sys.argv) < 7:
        sys.exit(__doc__)
    else:
        main(*sys.argv[1:])
