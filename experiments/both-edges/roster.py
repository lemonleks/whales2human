"""One row per four-channel cut. Reconstruct the split before decoding."""
from collections import Counter
import csv
from datetime import datetime, timedelta
import gzip
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = HERE.parent
NOR = E / "third-buoy"
TIE = E / "tie-break"
SAV = ("SAV2018-509", "SAV2019-679")
HEADER = "view source date file start seconds device prior archive raw converted".split()


def read(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", encoding="utf8") as f:
        return list(csv.DictReader(f))


def save(path, header, rows):
    with path.open("w", encoding="ascii", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def build():
    for unit in SAV:
        rows = read(E / f"whale-minutes/recordings/{unit}.csv.gz")
        files = sorted(r["recording"] for r in rows
                       if r["recording"][9:11] not in ("00", "23") and int(r["seconds"] or 0) >= 500
                       and int(r["fit"] or 0) >= 70 and int(r["whales"] or 0) >= 1)
        for i, t in enumerate(files, 1):
            device = unit[-3:]
            day = str(datetime.strptime(t, "%Y%m%dT%H%M%SZ").date())
            yield [f"V{device}_{i:03}", "SADEON", day, f"AMAR{device}.{t}.flac",
                   "0", "180", device, "inventory", "", "", ""]
    for label, folder in [("P", NOR), ("U", NOR / "supplement")]:
        for r in read(folder / "slices.csv"):
            key = label + r["date"].replace("-", "") + r["device"]
            yield [key, "S09", r["date"], r["file"], r["start"], "240", r["device"],
                   "4664", r["source"], r["raw"], r["converted"]]
    receipts = {r["view"]: r for r in read(TIE / "audio.csv")}
    for r in read(TIE / "views.csv"):
        if r["source"] == "S09":
            a = receipts[r["view"]]
            yield [r["view"], "S09", r["date"], r["file"], r["start"], "240", r["device"],
                   "5099", r["archive"], a["raw"], a["wave"]]


def panel():
    for line in (HERE / "inputs.sha256").read_text(encoding="ascii").splitlines():
        expected, name = line.split()
        data = (E / name).read_bytes()
        if not name.endswith(".gz"):
            data = data.replace(b"\r\n", b"\n")
        assert sha256(data).hexdigest() == expected, name
    rows = read(HERE / "views.csv")
    assert [list(r.values()) for r in rows] == list(build())
    data = {r["view"]: r for r in rows}
    assert len(data) == 302 == len(rows)
    assert Counter(k[0] for k in data) == dict(V=181, P=44, U=32, T=45)
    assert len({r["date"] for r in rows}) == 69
    seen = {}
    for r in rows:
        if r["source"] == "S09":
            t = datetime.strptime(r["file"][:20], "%Y-%m-%d--%H-%M-%S")
        else:
            t = datetime.strptime(r["file"][8:-5], "%Y%m%dT%H%M%SZ")
        t += timedelta(seconds=int(r["start"]))
        end = t + timedelta(seconds=int(r["seconds"]))
        assert str(t.date()) == r["date"] == str(end.date())
        same = seen.setdefault(r["device"], [])
        assert all(end <= a or b <= t for a, b in same)
        same.append((t, end))
    return data


if __name__ == "__main__":
    print("checked", len(panel()), "views")
