"""Independent recount of the still-listener coda score. Does not import score.py."""
import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06

DATES = {
    "16-04-2014": "2014-04-16",
    "24-04-2014": "2014-04-24",
    "29-04-2014": "2014-04-29",
    "02-03-2015": "2015-03-02",
    "02-מרץ-2015": "2015-03-02",
    "19-03-2015": "2015-03-19",
    "19-מרץ-2015": "2015-03-19",
    "26-מרץ-2015": "2015-03-26",
    "31-03-2015": "2015-03-31",
    "31-מרץ-2015": "2015-03-31",
    "01-04-2015": "2015-04-01",
    "07-04-2015": "2015-04-07",
    "10-04-2015": "2015-04-10",
    "12-04-2016": "2016-04-12",
    "24-04-2016": "2016-04-24",
    "12-05-2016": "2016-05-12",
    "12-מאי-2016": "2016-05-12",
    "13-05-2016": "2016-05-13",
}
FILES = {
    "sw061b": "sw15_061bprh10.mat",
    "sw078a": "sw15_078aprh10.mat",
    "sw078b": "sw15_078bprh10.mat",
    "sw078c": "sw15_078cprh10.mat",
    "sw085a": "sw15_085aprh10.mat",
    "sw090a": "sw15_090aprh10.mat",
    "sw090b": "sw15_090bprh10.mat",
    "sw091a": "sw15_091aprh10.mat",
    "sw091b": "sw15_091bprh10.mat",
    "sw097a": "sw15_097aprh10.mat",
    "sw100a": "sw15_100aprh10.mat",
    "sw100b": "sw15_100bprh10.mat",
    "sw103a": "sw16_103aprh10.mat",
    "sw106a": "sw14_106aprh10.mat",
    "sw106b": "sw14_106bprh10.mat",
    "sw114a": "sw14_114aprh10.mat",
    "sw114b": "sw14_114bprh10.mat",
    "sw115b": "sw16_115bprh10.mat",
    "sw119a": "sw14_119aprh10.mat",
    "sw119b": "sw14_119bprh10.mat",
    "sw133a": "sw16_133aprh10.mat",
    "sw134a": "sw16_134aprh13.mat",
}


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sample(p, fs, t):
    i = int(np.floor(t * fs + 1e-12))
    if i < 0 or i >= len(p):
        return None
    v = float(p[i])
    return v if np.isfinite(v) else None


def seconds(a, b):
    return list(range(int(np.ceil(a - 1e-12)), int(np.floor(b + 1e-12)) + 1))


def main():
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/w2h-data")
    retag = folder / "S19A" / "retag.csv"
    if digest(retag) != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise SystemExit("retag checksum")
    by = defaultdict(list)
    with open(retag, newline="") as f:
        for r in csv.DictReader(f):
            if r["Tag"] not in FILES:
                continue
            by[r["Tag"]].append(r)

    nearby = spacing = tag_off = band = moved = uncovered = scored = 0
    raw_n = 0
    kept_rows = []
    for tag in sorted(by):
        path = folder / "S06" / FILES[tag]
        rec = s06.loadmat(path)
        p = np.asarray(rec["p"], float).ravel()
        fs = float(np.asarray(rec["fs"]).ravel()[0])
        end = float(s06.END.get(s06.tag_of(path), len(p) / fs))
        parsed = []
        for r in by[tag]:
            if r["Date"] not in DATES:
                raise SystemExit(r["Date"])
            start = float(r["TsTo"])
            parsed.append(
                {
                    "start": start,
                    "end": start + float(r["Duration"]),
                    "n": int(float(r["nClicks"])),
                    "focal": r["Focal"],
                    "date": DATES[r["Date"]],
                }
            )
        parsed.sort(key=lambda c: (c["start"], c["end"]))
        cues = [c for c in parsed if c["focal"] in ("0", "0.0") and c["n"] >= 3]
        raw_n += len(cues)
        last = -1e18
        kept = []
        for c in cues:
            t0 = c["end"]
            if tag == "sw106a" and t0 > 30625:
                tag_off += 1
                continue
            blocked = False
            for o in parsed:
                if (t0 - 30 < o["end"] < t0) or (t0 < o["start"] <= t0 + 30):
                    blocked = True
                    break
            if blocked:
                nearby += 1
                continue
            if t0 - last < 60:
                spacing += 1
                continue
            kept.append(c)
            last = t0
        for c in kept:
            t0 = c["end"]
            if t0 < 30 or t0 + 30 > end:
                uncovered += 1
                continue
            before = [sample(p, fs, s) for s in seconds(t0 - 30, t0)]
            after = [sample(p, fs, s) for s in seconds(t0, t0 + 30)]
            if any(v is None for v in before + after):
                uncovered += 1
                continue
            d0 = sample(p, fs, t0)
            if d0 is None or not (10 <= d0 <= 400) or any(not (10 <= v <= 400) for v in before + after):
                band += 1
                kept_rows.append((tag, c["date"], t0, d0, "band"))
                continue
            if max(before) - min(before) > 2:
                moved += 1
                continue
            scored += 1
            kept_rows.append((tag, c["date"], t0, d0, "still"))

    print(f"focal0_eligible_clicks {raw_n}")
    print(f"separated_cues {sum(1 for _ in kept_rows)}")
    print(f"scored_cues {scored}")
    print(f"VERDICT {'inconclusive' if scored < 20 else 'see score'}")
    print(f"abstain band={band} moved={moved} nearby_coda={nearby} spacing={spacing} tag_off={tag_off} uncovered={uncovered}")
    for row in kept_rows:
        print("kept", row[0], row[1], f"{row[2]:.2f}", f"{row[3]:.3f}", row[4])


if __name__ == "__main__":
    main()
