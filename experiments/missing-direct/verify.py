"""Recount stereo lags, boundaries, and missing-direct exclusions in the supplied clip."""

import csv
import hashlib
import math
import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import screen

BASE = screen.Settings()
PINS = {
    name: h
    for h, name in (
        r.split() for r in (HERE / "inputs.sha256").read_text().splitlines()
    )
}


def rows(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def original(path, name):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == PINS[name], name
    return screen.read(path)


def overview(folder):
    expected = rows("survey.tsv")
    assert len(expected) == len(PINS) == 261
    assert {r["clip"] + ".wav" for r in expected} == set(PINS)
    for r in expected:
        name = r["clip"] + ".wav"
        audio = original(folder / name, name)
        fs = audio[0]
        power = screen.energy(audio)
        peaks = screen.detect(audio, power, BASE)
        use = [q for q in peaks if not q["fail"]]
        summary = screen.score(power, use, fs, BASE)
        assert [int(r[k]) for k in ("rate", "peaks", "accepted")] == [
            fs,
            len(peaks),
            len(use),
        ]
        assert r["test"] == summary["status"]
        assert summary["reject_db"] == (
            None if r["reject_dB"] == "-" else int(r["reject_dB"])
        ), name
    short = screen.read(folder / "1217.wav")
    long = screen.read(folder / "1241.wav")
    assert all(long[k][28609 : 28609 + len(short[k])] == short[k] for k in (1, 2))
    print(
        "All 261 original stereo clips match, including the nested crops 1217 and 1241."
    )


def totals():
    data = rows("survey.tsv")
    for fs in (120000, 96000):
        group = [r for r in data if int(r["rate"]) == fs]
        tested = sum(r["test"] == "test" for r in group)
        high = [
            sum(r["reject_dB"] != "-" and int(r["reject_dB"]) >= d for r in group)
            for d in (40, 50)
        ]
        print(fs, "clips, split, reject 40 dB, reject 50 dB", len(group), tested, *high)
        assert [len(group), tested, *high] == (
            [219, 35, 11, 7] if fs == 120000 else [42, 0, 0, 0]
        )


def one_return(audio, power, marks):
    for ids in ((2, 4), (3, 9, 11, 13)):
        ok, trace = screen.witness(
            power, marks, [i - 1 for i in ids], 100000, 120000, BASE
        )
        assert not ok
        print(
            "Late subset", ids, "at 50 dB, (allowed drift, remaining delay intervals)"
        )
        for _, slack, _, left in trace:
            print(slack, left)

    # At exactly this ratio a chain survives. To test all smaller ratios
    # at once require the earlier integer energy to be strictly larger.
    q = Fraction(139508381, 566)
    status, groups = screen.orientations(marks, 20)
    assert status == "test"
    strict = [{**m, "energy": m["energy"] * q.denominator + 1} for m in marks]
    for events, ratio, want in [
        (strict, q.numerator, [False, False]),
        (marks, q, [False, True]),
    ]:
        assert [
            screen.witness(power, events, g, ratio, 120000, BASE)[0] for g in groups
        ] == want
    print("One-return chain boundary", q, 10 * math.log10(q), "dB")

    for label, changes, expected in [
        ("default", {}, 50),
        ("zero delay permitted", {"min_ms": 0}, None),
        ("320 ms", {"max_ms": 320}, 50),
        ("600 ms", {"max_ms": 600}, 50),
        ("wider timing", {"rate_per_mille": 30, "pick_us": 4000}, 20),
        ("22 us span", {"span_us": 22}, None),
        ("cosine .90", {"coherence": 0.90}, 40),
        ("35 ms suppression", {"suppress_ms": 35}, 50),
        ("swap", {}, 50),
        ("reverse", {}, 10),
        ("integer lags", {}, None),
    ]:
        cfg = replace(BASE, **changes)
        rate, x, y = audio
        if label == "swap":
            x, y = y, x
        if label == "reverse":
            x, y = x[::-1], y[::-1]
        z = rate, x, y
        p = screen.energy(z)
        seq = [m for m in screen.detect(z, p, cfg) if not m["fail"]]
        if label == "integer lags":
            for m in seq:
                m["lag"] = round(m["lag"] * rate / 1e6) * 1e6 / rate
        result = screen.score(p, seq, rate, cfg)["reject_db"]
        assert expected == result, (label, result)
        print(label, "largest rejected grid value (dB)", result)


def measure(path):
    audio = original(path, "1387.wav")
    assert audio[0] == 120000 and len(audio[1]) == 207752
    power = screen.energy(audio)
    marks = screen.detect(audio, power, BASE)
    assert len(marks) == 13 and all(not m["fail"] for m in marks)
    for i, (m, r) in enumerate(zip(marks, rows("marks.tsv"), strict=True), 1):
        assert [i, m["frame"], m["energy"]] == [
            int(r[k]) for k in ("id", "frame", "energy")
        ]
        assert abs(m["lag"] - float(r["lag_us"])) < 1e-6
        assert abs(m["cc"] - float(r["correlation"])) < 1e-8
    groups = [
        [m["lag"] for m in marks if (m["lag"] < 0) == neg] for neg in [True, False]
    ]
    assert max(max(g) - min(g) for g in groups) < 20
    assert min(groups[1]) - max(groups[0]) > 20.8683
    assert [i for i, m in enumerate(marks, 1) if m["lag"] > 0] == [3, 6, 9, 11, 12, 13]
    return audio, power, marks


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    totals()
    if len(sys.argv) == 2:
        path = Path(sys.argv[1])
        if path.is_dir():
            overview(path)
        else:
            audio, power, marks = measure(path)
            one_return(audio, power, marks)
