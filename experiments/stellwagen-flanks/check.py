"""Independent replay of the two-file geometry, using curl and bit strings."""
import csv
import hashlib
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/sanctsound/audio/sb02/sanctsound_sb02_09/audio/"


def read(row):
    url = URL + row["file"] + "?generation=" + row["generation"]
    data = subprocess.check_output(["curl", "-fsS", "--retry", "3", "--max-time", "45",
                                    "--max-filesize", "42", "-r", "0-41", url])
    assert hashlib.sha256(data).hexdigest() == row["sha256"]
    bits = "".join(format(x, "08b") for x in data[18:26])
    assert int(bits[:20], 2) == 48000 and int(bits[20:28], 2) == 15
    n = int(bits[-36:], 2)
    assert n == int(row["samples"])
    return n


def start(row):
    return datetime.strptime(row["file"][-17:-5], "%y%m%d%H%M%S")


with (HERE / "windows.csv").open() as f:
    rows = list(csv.DictReader(f))
with (HERE.parent / "train-loss/inputs.csv").open() as f:
    targets = [start(r) for r in csv.DictReader(f) if "SB01" in r["file"]]
assert len(set(targets)) == len(targets) == 56 and len(rows) == 112
with ThreadPoolExecutor(4) as pool:
    counts = list(pool.map(read, rows))
leads, overlaps = [], []
for i, t in enumerate(targets):
    a, b = rows[2*i:2*i+2]
    n, m = counts[2*i:2*i+2]
    lead = int((t - start(b)).total_seconds())
    overlap = n - int((start(b) - start(a)).total_seconds()) * 48000
    assert (t - start(a)).total_seconds() > 301 and 1 < lead < 300
    assert 0 <= overlap < 96000 and m > (lead + 349) * 48000
    for r in (a, b):
        assert r["target"] == str(t)
        assert [int(r[k]) for k in ("core_gap", "wide_gap", "trim_core_gap",
                                    "trim_wide_gap", "single")] == [0, 0, 0, 96000-overlap, 0]
    leads.append(lead)
    overlaps.append(overlap)
print(len(leads), "dates, lead seconds", min(leads), max(leads),
      "overlap samples", min(overlaps), max(overlaps))
