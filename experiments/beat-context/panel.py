"""Verify the 62 unused file pairs, plus the separate 128-pair decoy bank."""
import csv
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
E = HERE.parent
sys.path.insert(0, str(E/"across-the-gap"))


def rows(path):
    with path.open(encoding="ascii", newline="") as f:
        return list(csv.DictReader(f))


def check_inputs():
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if sha256((E/name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
            raise ValueError(name)


def files():
    bank = {r["window"]+r["device"]: r for r in rows(E/"wrong-day/views.csv")
            if r["source"] == "SADEON"}
    test = {r["view"]: r for r in rows(HERE/"views.csv")}
    return {**test, **bank}


VIEWS = files()


def verify_panel():
    import audio
    pairs = {(r["A"], r["B"]) for r in rows(E/"ble-label-coverage/coverage.csv")}
    old = {r["file"][8:24] for k, r in VIEWS.items() if k.startswith("B")}
    left = sorted((x, y) for x, y in pairs if x not in old and y not in old)
    assert len(pairs) == 190 and len(old) == 256 and len(left) == 62
    assert len(VIEWS) == len({r["file"] for r in VIEWS.values()}) == 380
    for i, (x, y) in enumerate(left, 1):
        for dev, stamp in (("384", x), ("705", y)):
            assert VIEWS[f"C{i:03}"+dev]["file"] == f"AMAR{dev}.{stamp}.flac"
    headers = audio.hashes(E/"ble-label-coverage/headers.sha256")
    dates = {r["date"] for k, r in VIEWS.items() if k.startswith("B")}
    overlap = {r[k] for r in rows(E/"ble-missing-middle/cases.csv") for k in ["file384", "file705"]}
    used = audio.hashes(E/"ble-beat-loss/pcm.sha256")
    intervals = {}
    for k, r in VIEWS.items():
        name = r["file"]
        assert name.startswith("AMAR"+k[-3:]+".") and r["device"] == k[-3:]
        assert headers[name+".head"] == r.get("header", r.get("header_or_file"))
        if k.startswith("C"):
            assert int(r["panel_day"]) == (r["date"] in dates)
            assert int(r["prior3326"]) == (name[8:24] in overlap)
            assert int(r["prior4350"]) == (name[:-5]+".pcm" in used)
        is_a = k.endswith("384")
        start, width = (0, 180) if is_a else (325, 191)
        assert (int(r["start"]), int(r["seconds"])) == (start, width)
        stamp = datetime.strptime(name[8:24], "%Y%m%dT%H%M%SZ")
        t = stamp+timedelta(seconds=start-51*is_a)
        end = t+timedelta(seconds=width)
        assert r["date"] == t.date().isoformat() == end.date().isoformat()
        intervals[k] = (t, end)
    for k, (t, end) in intervals.items():
        a = intervals[k[:-3]+"384"][0]
        assert int(VIEWS[k]["origin"]) == int((t-a).total_seconds())*16000
    for dev in ("384", "705"):
        spans = sorted(intervals[k] for k in intervals if k.endswith(dev))
        assert all(a[1] < b[0] for a, b in zip(spans, spans[1:]))
    for group in "CB":
        least = min(max(intervals[w][0]-intervals[t][1], intervals[t][0]-intervals[w][1]).total_seconds()
                    for t in intervals for w in intervals if t.startswith("C")
                    and w.startswith(group) and t[-3:] != w[-3:] and
                    VIEWS[w]["date"] != VIEWS[t]["date"])
        print("Minimum disjoint-date separation, seconds", group, least)
        assert least > 0


def sound(k, dirs):
    import audio
    r = VIEWS[k]
    name = r["file"][:-5]
    path = dirs[k[0]]/(name+".clip")
    with path.open("rb") as f:
        i, a, b, n, cut = audio.span(name, f.read(16384))
    assert path.stat().st_size == i+b-a
    x = audio.decode(path, n)[cut]
    assert x.shape == (int(r["seconds"])*16000, 4)
    digest = sha256(x.astype("<i4", copy=False)).hexdigest()
    if k.startswith("B"):
        assert digest == r["raw"] == audio.hashes(E/"across-the-gap/pcm.sha256")[name+".pcm"]
    prior = audio.hashes(E/"ble-beat-loss/pcm.sha256").get(name+".pcm")
    if prior:
        assert digest == prior
    receipt = HERE/"pcm.sha256"
    if k.startswith("C") and receipt.exists():
        assert digest == audio.hashes(receipt)[name+".pcm"], k
    return x.T.astype("f4")/2147483648, digest


def marks(out, k):
    import links
    with np.load(out/"marks"/(k+".npz"), allow_pickle=False) as z:
        return links.Marks(z["t"], z["u"], z["v"]), z["w"]


def calibrations():
    import links
    return {r["amar"][-3:]: links.calibration(r)
            for r in rows(E/"whale-minutes/recorders.csv")
            if r["recorder"] in ("BLE2018-384", "BLE2019-705")}


def options(argv):
    if len(argv) not in (2, 4):
        raise SystemExit("Use WORK or WORK NEW_CLIPS OLD_CLIPS outside the checkout")
    out = Path(argv[1]).resolve()
    c, b = [Path(k).resolve() for k in argv[2:]] or [out/"audio"]*2
    if any(p.is_relative_to(E.parent) for p in (out, c, b)):
        raise ValueError("Use external directories")
    check_inputs()
    verify_panel()
    return out, {"C":c, "B":b}


def prepare(out, dirs, group):
    import audio
    import links
    for k, r in VIEWS.items():
        if k[0] not in group:
            continue
        path = dirs[k[0]]/(r["file"][:-5]+".clip")
        if not path.exists():
            if dirs[k[0]] != out/"audio":
                raise FileNotFoundError(path)
            path.parent.mkdir(parents=True, exist_ok=True)
            audio.fetch(r["file"][:-5], path)
    (out/"marks").mkdir(exist_ok=True, parents=True)
    cal = calibrations()
    digests = {}
    for j, k in enumerate([k for k in VIEWS if k[0] in group], 1):
        x, digest = sound(k, dirs)
        if k.startswith("C"):
            digests[VIEWS[k]["file"][:-5]+".pcm"] = digest
        d = links.detect(x, cal[k[-3:]], int(VIEWS[k]["origin"]))
        w = np.asarray(list(links.trains(d)), dtype=np.int64).reshape(-1, 5)
        np.savez(out/"marks"/(k+".npz"), t=d.t, u=d.u, v=d.v, w=w)
        if j%32 == 0:
            print(j, "views processed", flush=True)
    if digests:
        assert len(digests) == 124 and len(set(digests.values())) == 124
        assert set(digests.values()).isdisjoint({r.get("raw") for r in VIEWS.values()})
        (out/"pcm.sha256").write_text("".join(f"{v}  {k}\n" for k,v in sorted(digests.items())),
                                      encoding="ascii", newline="\n")
    print(group, "complete")


if __name__ == "__main__":
    group = sys.argv.pop() if sys.argv[-1] in ("C", "B") else "CB"
    prepare(*options(sys.argv), group)
