"""Verify each slice before looking for regular sequences."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cuts import audio, E, HERE, fetch, inputs, pcm, save
sys.path.insert(1, str(E / "across-the-gap"))
import links

VIEWS = inputs()
TIE = E / "tie-break"
F_HASH = {r["view"]: r for r in audio.rows(TIE / "audio.csv") if r["view"].startswith("F")}
for r in audio.rows(TIE / "views.csv"):
    if r["source"] == "SADEON":
        assert r["device"] == "705" and r["seconds"] == "180" and r["start"] == "0"
        VIEWS[r["view"]] = dict(r, header=F_HASH[r["view"]]["header"])
assert len(VIEWS) == 561 and len(F_HASH) == 181
CAL = {r["recorder"][-3:]: links.calibration(r)
       for r in audio.rows(E / "whale-minutes/recorders.csv") if r["recorder"] in audio.UNITS}


def one(args):
    folder, key, expected = args
    row = VIEWS[key]
    fetch(folder, row)
    raw = pcm(folder, row)
    wave = raw.T.astype("<f4", order="C") * np.float32(2**-31)
    hashes = [audio.digest(raw), audio.digest(wave)]
    if key in F_HASH:
        assert hashes == [F_HASH[key][x] for x in ("raw", "wave")], key
    if expected is not None:
        assert hashes == expected[1:3], key
    m = links.detect(wave, CAL[row["device"]], 0)
    assert np.all(np.diff(m.t) > 0)
    line = [key, *hashes, str(len(m.t))]
    if expected is not None:
        assert line == expected, key
    np.savez(folder / (key+".npz"), t=m.t, u=m.u)
    return line


def main(folder, panel, jobs):
    assert __debug__ and sys.byteorder == "little" and not folder.is_relative_to(E.parent)
    assert panel in ("tails", "controls")
    folder.mkdir(parents=True, exist_ok=True)
    ref = HERE / (panel+".csv")
    prior = {r["view"]: list(r.values()) for r in audio.rows(ref)} if ref.exists() else {}
    keys = [k for k in VIEWS if (k[0] == "F") == (panel == "controls")]
    if ref.exists():
        assert list(prior) == keys
    rows = []
    with ProcessPoolExecutor(jobs) as pool:
        for row in pool.map(one, ((folder, k, prior.get(k)) for k in keys)):
            rows.append(row)
            if len(rows) % 100 == 0 or len(rows) == len(keys):
                print(panel, len(rows), "checked", flush=True)
    save(folder / ref.name, "view raw wave marks", rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
