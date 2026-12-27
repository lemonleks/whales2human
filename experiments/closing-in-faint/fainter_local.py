"""The copies have the background of the whole recording. What did each buzz lose in truth, against the noise of the seconds around it?

    python3 fainter_local.py SOUND QUIET JORDAN_QUIET      needs the sound. Looks at no answer of a reader about a copy. Writes fainter/local.csv and jordan/local.csv"""

import csv
import multiprocessing
import pathlib
import sys

import numpy as np
import soundfile

import fainter_count as F
import jordan
import night

del sys.modules["far"]  # fainter.py needs the one of ../adeon
GIVEN, sys.argv = sys.argv[1:], ["fainter_local.py", __file__]  # ../pace-and-size/rows.py asks at its import whether there is an argument
import fainter  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
AROUND, LOW, HIGH = 6, 4000, 7600  # s to each side of the buzz; Hz, the band in which hear.py measures the clicks of a beam


def noise(x, rate):
    """Middle energy of pieces of 10 ms in the band, all channels"""
    n, piece = len(x), rate // 100
    f = np.fft.rfftfreq(n, 1 / rate)
    y = np.fft.irfft(np.fft.rfft(x, axis=0) * ((f >= LOW) & (f <= HIGH))[:, None], n, axis=0)
    return float(np.median((y[: n // piece * piece] ** 2).sum(1).reshape(-1, piece).mean(1)))


def one(job):
    name, path, donor, second, lasts, here, there, changes = job
    with soundfile.SoundFile(path) as f:
        rate, first = f.samplerate, max(int((second - AROUND) * f.samplerate), 0)
        f.seek(first)
        x = f.read(int((lasts + 2 * AROUND) * rate), dtype="float32", always_2d=True)
    q, _ = soundfile.read(donor, dtype="float32", always_2d=True)
    q = q[(first + np.arange(len(x))) % len(q)]
    own, added = noise(x, rate), noise(q, rate)
    out = [name, f"{10 * np.log10(own):.1f}"]
    for db in changes:
        a = 10 ** (-db / 10)
        out.append(f"{db + 10 * np.log10(a + (1 - a) * here / there * added / own):.2f}")  # as fainter.py has mixed them
    return out


def main(sound, quiet, quiet_jordan):
    sound = pathlib.Path(sound)
    first = {r["buzz"]: r for r in night.table(F.HERE.parent / "closing-in" / "buzzes.csv")}
    out, _ = F.found_again(F.copies())
    for folder, buzzes, sea, changes in ((F.COPIES, sorted(set(out["buzz"])), quiet, F.LEVELS), (jordan.OUT, [r["buzz"] for r in jordan.originals()], quiet_jordan, (jordan.DB,))):
        donor = {(r["recorder"], r["recording"].split(".")[1], int(r["db_taken"])): (r["sea_from"], 10 ** (float(r["background_db"]) / 10)) for r in csv.DictReader(open(folder / "copies.csv"))}
        there = {q: fainter.loudness(str(pathlib.Path(sea) / q)) for q in sorted({v[0] for v in donor.values()})}
        jobs = []
        for b in buzzes:
            r = first[b]
            rec, stamp = b.split("_")[:2]
            q, here = donor[rec, stamp, changes[0]]
            jobs.append((b, sound / r["recording"].rsplit("/", 1)[1], pathlib.Path(sea) / q, float(r["second_in_recording"]), float(r["lasts_s"] or 2), here, there[q], changes))
        with multiprocessing.Pool(3) as pool:
            rows = pool.map(one, jobs)
        with open(folder / "local.csv", "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([["buzz", "noise_around_it_db", *(f"lost_at_{db}_db" for db in changes)], *rows])
        v = np.array([[float(x) for x in r[1:]] for r in rows])
        print(f"{folder.name}: {len(rows)} buzzes")
        for k, db in enumerate(changes, 1):
            print(f"   {db} dB taken: lost against the noise around the buzz {np.median(v[:, k]):.1f} dB in the middle, half {np.percentile(v[:, k], 25):.1f} to {np.percentile(v[:, k], 75):.1f}, nine in ten {np.percentile(v[:, k], 5):.1f} to {np.percentile(v[:, k], 95):.1f}")


if __name__ == "__main__":
    main(*GIVEN)
