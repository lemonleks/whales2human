"""Read the historical tree for pack, otherwise use only the accompanying files."""

import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path

base = Path(__file__).parent


def sha(data):
    return hashlib.sha256(data).hexdigest()


def logs(group):
    if group == "rhythm":
        for pattern in [
            "recount4576/*/*.log",
            "rhythm/*.log",
            "compare/*.log",
            "second-pass/model/*.log",
            "audit-total/recheck/*.log",
        ]:
            for p in sorted(Path().glob(pattern)):
                yield str(p), p
    elif group == "checks":
        temp = Path(sys.argv[3])
        for name in [
            "check66out",
            "context66out",
            "earlyreport",
            "earlywarn",
            "expected",
            "verified4604",
            "context4240",
            "new4236",
            "newcw",
            "opening",
            "result",
            "w4240",
            "moreR/S19.log",
            "tmp.98eNkxcRaX/S19-motion.log",
            "tmp.98eNkxcRaX/differences.txt",
            "tmp.98eNkxcRaX/matches.txt",
            "tmp.98eNkxcRaX/result",
        ]:
            yield "checks/" + name.replace("tmp.98eNkxcRaX", "join"), temp / name
        for name in [
            "audit-total/windows.txt",
            "entry-audit/sound/check.txt",
            "second-pass/sets.txt",
            "third/partial.log",
        ]:
            yield name, Path(name)
    elif group == "panels":
        for pattern in [
            "audit/runs/*/*.log",
            "audit/runs/*/*.json",
            "audit/runs/*/*.dates",
            "next/selected/*/output",
            "next/selected/*/summary",
            "next/linked/*/foreign-history",
            "next/linked/*/repeat-refusal",
            "next/fixpairs.log",
            "next/april.log",
            "fourth/calc.log",
            "fifth/sensitivity.log",
            "audit-total/gaps.txt",
            "second-pass/flush.txt",
        ]:
            for p in sorted(Path().glob(pattern)):
                yield str(p), p
    else:
        for p in sorted(Path("next").glob("*/*/*/stdout")):
            if p.parts[2].isdigit() and (int(p.parts[2]) < 200) == (group == "low"):
                yield str(p), p
        if group == "low":
            for p in sorted(
                (Path(sys.argv[3]) / "tmp.0WFlGH3dCm").glob("*/67-relinked.out")
            ):
                yield "relinked/" + p.parent.name + "/67.out", p


def pack(group):
    seen = {}
    for name, p in logs(group):
        raw = p.read_bytes()
        if not raw:
            continue
        h = sha(raw)
        if h in seen:
            yield [name, h, seen[h]]
            continue
        seen[h] = name
        lines = raw.decode().splitlines()
        if name == "checks/join/result":
            lines = raw.decode().split("\n")

        for i, s in enumerate(lines):
            if re.search(
                r"/(?:tmp|workspace|home|root|dev|mnt|opt|usr)/|https?://|github_pat_|ghp_|@|latitude|longitude",
                s,
                re.IGNORECASE,
            ):
                raise ValueError((name, i))
            if re.search(
                "augmentedCoefficients|model coefficients|frozen .*models:|^.*weights:.*b4 ",
                s,
                re.IGNORECASE,
            ):
                lines[i] = "[parameter line SHA-256 " + sha(s.encode()) + "]"
        yield [name, h, lines]


def read(group):
    data = {}
    for name, h, x in map(
        json.loads, (base / ("trace-" + group + ".jsonl")).read_text().splitlines()
    ):
        assert name not in data and len(h) == 64
        if isinstance(x, str):
            assert data[x][0] == h
            x = data[x][1]
        data[name] = (h, x)
    return data


def make(data):
    out = io.StringIO(newline="")
    w = csv.writer(out, delimiter="\t")
    w.writerow(
        [
            "repair",
            "mode",
            "test",
            "N",
            "dates",
            "distinct_A",
            "partial",
            "overlap",
            "M1_M0",
            "lo10",
            "hi10",
            "M2_M1",
            "lo21",
            "hi21",
            "M2_metro",
            "lo_flat",
            "hi_flat",
            "file",
            "line",
            "SHA256",
        ]
    )
    for repair in ["clicks", "sum", "s01", "original"]:
        for mode in ["motion", "output", "retrospective", "strict"]:
            name = f"recount4576/{repair}/{mode}.log"
            h, lines = data[name]
            assert sha(("\n".join(lines) + "\n").encode()) == h
            for n, line in enumerate(lines[1:-1], 2):
                fields = line.replace("[", " ").replace("]", " ").split()
                assert len(fields) == 15
                w.writerow([repair, mode, *fields, name, n, h])
    return out.getvalue()


def control(root):
    import numpy as np

    data = read("rhythm")
    for v in ["clicks", "original", "s01", "sum"]:
        for mode in ["motion", "output", "retrospective", "strict"]:
            prefix = f"recount4576/{v}/{mode}"
            d = root / prefix
            rows = list(csv.DictReader((d / "matched.csv").read_text().splitlines()))
            cases = list(csv.DictReader((d / "cases.csv").read_text().splitlines()))
            index = {(r["tag"], r["B"]): r["day"] for r in cases}
            days = np.array([int(index[r["tag"], r["B"]]) for r in rows])
            diff = np.array([float(r["gain"]) - float(r["control"]) for r in rows])
            null = np.loadtxt(d / "substitution.csv", skiprows=1)
            assert len(null) == 200
            ids = np.unique(days)
            sums = np.array([diff[days == i].sum() for i in ids])
            sizes = np.array([(days == i).sum() for i in ids])
            draws = np.random.default_rng(4241).integers(
                len(ids), size=(10000, len(ids))
            )
            ci = np.percentile(sums[draws].sum(1) / sizes[draws].sum(1), [2.5, 97.5])
            real = np.mean([float(r["gain"]) for r in rows])
            values = [
                len({r["A"] for r in rows}),
                sum(len(r["donor_lines"].split()) > 1 for r in rows),
                null.mean(),
                *np.percentile(null, [2.5, 95, 97.5]),
                sum(null >= real),
                diff.mean(),
                *ci,
            ]
            line = data[prefix + ".log"][1][-1].replace("np.float64", "")
            expected = [
                float(x) for x in re.findall(r"-?\d+(?:\.\d*)?(?:e[+-]?\d+)?", line)
            ]
            np.testing.assert_allclose(values, expected, rtol=0, atol=5.1e-9)
    print("16 matched controls OK")


def verify(s):
    rows = list(csv.DictReader(io.StringIO(s), delimiter="\t"))
    assert len(rows) == 156
    subset = [
        r
        for r in rows
        if r["repair"] != "original"
        and r["test"] in ("guard20", "guard50", "lag10", "complete", "isolated")
    ]
    assert len(subset) == 45
    assert len({tuple(list(r.values())[2:17]) for r in subset}) == 30
    for test in sorted({r["test"] for r in rows}):
        group = [r for r in rows if r["test"] == test and r["repair"] != "original"]
        values = [float(r["M2_metro"]) for r in group]
        print(
            test,
            len(group),
            min(values),
            max(values),
            sum(float(r["lo_flat"]) <= 0 <= float(r["hi_flat"]) for r in group),
        )
    for group in ("rhythm", "panels", "low", "high", "checks"):
        data = read(group)
        for name, (h, x) in data.items():
            if not any(t.startswith("[parameter line") for t in x):
                assert h in {
                    sha((sep.join(x) + end).encode())
                    for sep in ("\n", "\r\n")
                    for end in ("", sep)
                }, name
        print(
            group,
            len(data),
            len({h for h, _ in data.values()}),
            sum(len(x) for h, x in data.values()),
        )


if __name__ == "__main__":
    if sys.argv[1:2] == ["pack"]:
        for r in pack(sys.argv[2]):
            print(json.dumps(r, separators=(",", ":")))
    else:
        table = make(read("rhythm"))
        if sys.argv[1:2] == ["table"]:
            sys.stdout.buffer.write(table.encode())
        else:
            assert table.encode() == (base / "sensitivity.tsv").read_bytes()
            verify(table)
            if len(sys.argv) > 1:
                control(Path(sys.argv[1]))
