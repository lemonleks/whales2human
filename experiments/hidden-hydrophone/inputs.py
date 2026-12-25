"""Check the seven already used development FLACs in the T-1060 manifest."""

import sys
from pathlib import Path
from hashlib import sha256
import subprocess

import soundfile


def recordings(folder, acquire=False):
    manifest = Path(__file__).resolve().parents[1] / "adeon-listener.sha256"
    assert (
        sha256(manifest.read_bytes()).hexdigest()
        == "ee7f5215a1c6d12bce6483acbab574eadf6fc68cc41eba87db31443c4e02f3e5"
    )
    targets = manifest.read_text().splitlines()[30:37]
    for line in targets:
        digest, name = line.split()
        assert name[8:16] in {"20190416", "20191102", "20190731"}
        site, h = {"AMAR384": ("ble", 868), "AMAR509": ("sav", 790)}[name[:7]]
        key = f"adeon/audio/{site}/adeon_{site}_{name[:7].lower()}.1-2-3-4.16/audio/{name}"
        path = folder / name
        if not path.exists() and acquire:
            download = path.with_suffix(".partial")
            subprocess.run(
                [
                    "curl",
                    "-fSs",
                    "--max-time",
                    "150",
                    "--retry",
                    "2",
                    "-o",
                    str(download),
                    "https://storage.googleapis.com/noaa-passive-bioacoustic/" + key,
                ],
                check=True,
            )
            assert sha256(download.read_bytes()).hexdigest() == digest
            download.rename(path)
        assert sha256(path.read_bytes()).hexdigest() == digest
        meta = soundfile.info(path)
        assert meta.channels == 4 and meta.samplerate == 16000
        yield path, h, meta.frames


if __name__ == "__main__":
    for f, depth, n in recordings(Path(sys.argv[1]), "--get" in sys.argv[2:]):
        print(f.name, depth, n, flush=True)
