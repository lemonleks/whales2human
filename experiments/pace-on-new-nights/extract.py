"""Optional raw replay. Read named local S09 FLACs and print the derived CSV to stdout."""
import csv
import hashlib
import io
import sys
import tempfile
import wave
from pathlib import Path
from unittest.mock import patch

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run

sys.path.insert(0, str(run.PARENT))
import clicks
import voices

META = "7bb04fd3759ca1def67baaa49d4bcc43a0a41756ec34e595145c6fff6bf43e4a"
RATE = 200000


def read_cut(path, lo, hi):
    with sf.SoundFile(path) as f:
        assert (f.channels, f.samplerate, f.frames, f.subtype) == (7, RATE, 600*RATE, "PCM_16")
        f.seek(lo * RATE)
        return f.read((hi-lo)*RATE, dtype="int16", always_2d=True)


def detect(pcm, start):
    # Supply exactly the original 10 s blocks to the T-2686 detector.
    raw = io.BytesIO()
    with wave.open(raw, "wb") as out:
        out.setparams((7, 2, RATE, 0, "NONE", ""))
        out.writeframes(memoryview(pcm).cast("B"))
    found = clicks.clicks(raw.getvalue())
    # Recreate the file-relative addition in clicks.py before clock correction.
    for c in range(7):
        key = f"t{c}"
        ticks = np.rint(found[key] * 50000).astype(np.int64)
        block, tick = np.divmod(ticks, 500000)
        found[key] = start + 10*block + tick/50000
    found["seconds"] = 600
    return found


def rebuild(name, lo, pcm, meta, targets):
    timing = []
    trains = voices.trains

    def capture(times, seconds, far):
        for s, a, g, delays in trains(times, seconds, far):
            if int(voices.when(name)+s+30) in targets:
                timing.append({
                    voices.NAMES[c]: " ".join(map(str, sorted({
                        int(f"{v:.1f}".replace(".", "")) for v in (times[c][k[k >= 0]]-s)*1000
                    }))) for c, k in g.items() if c in (0, 3, 4)
                })
                yield s, a, g, delays

    # voices.rows consumes the untouched T-2686 detector output via a local NPZ.
    with tempfile.TemporaryDirectory() as work, patch.object(voices, "trains", capture):
        np.savez(Path(work) / (name[:20]+".npz"), **detect(pcm, lo))
        rows = voices.rows(name, work, meta)
    return zip(rows, timing, strict=True)


def one(folder, name, lo, hi, rows, minutes):
    meta = folder / "bottom_hydrophones.yaml"
    if hashlib.sha256(meta.read_bytes()).hexdigest() != META:
        raise ValueError(meta)
    pcm = np.ascontiguousarray(read_cut(folder/name, lo, hi), dtype="<i2")
    assert pcm.shape == ((hi-lo)*RATE, 7)
    digest = hashlib.sha256(pcm).hexdigest()
    targets = {t for t in minutes if run.source(t) == name and lo <= t % 600 < hi}
    expected = {}
    for i, x in rows.items():
        if x["t"] in targets:
            key = x["t"], x["s"], str(x["way"])
            assert key not in expected
            expected[key] = i
    out = {}
    for r, channels in rebuild(name, lo, pcm, meta, targets):
        num = expected.pop((int(r[0]), r[1], f"{r[6]:.3f}"))
        x = rows[num]
        assert (r[2], r[8], f"{r[11]:.3f}") == (x["clicks"], x["channels"], str(x["gap"])), num
        out[num] = [channels.get(h, "") for h in ("C", "A1", "B1")]
    assert not expected, expected
    return digest, out


def write(data, stream):
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["line", "C", "A1", "B1"])
    for num in sorted(data):
        writer.writerow([num, *data[num]])


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    rows = run.read()
    minutes = run.screen(rows)
    data = {}
    sums = run.archive("development.sha256")
    with (HERE / "cuts.csv").open(encoding="ascii") as f:
        cuts = {(r["file"], int(r["lo"]), int(r["hi"])): r["sha256"] for r in csv.DictReader(f)}
    seen = set()
    for name, lo, hi in run.windows(minutes):
        if name not in seen:
            with (folder/name).open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != sums[name]:
                    raise ValueError(name)
            seen.add(name)
        digest, partial = one(folder, name, lo, hi, rows, minutes)
        if digest != cuts.pop((name, lo, hi)):
            raise ValueError((name, lo, hi))
        assert not data.keys() & partial.keys()
        data.update(partial)
    assert not cuts
    write(data, sys.stdout)
