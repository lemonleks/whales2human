"""Rebuild S19A links for each table, then run each pinned program."""

from pathlib import Path as P
import csv, hashlib, subprocess, sys, json, re

base = P.cwd()
sys.path.insert(0, str(base / "src/tools"))
import coda_pairs as cp


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


original = base / "inputs/original/S19A.csv"
cols = base / "src/tools/coda-pairs.csv"
for v in ["original", "clicks", "both", "exact", "omit"]:
    raw = base / "inputs" / v / "S19A.csv"
    t = base / "linked" / v
    (t / "tools").mkdir(parents=True)
    p = t / "tools/coda-pairs.csv"
    with p.open("w") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(cols.read_text().splitlines()[0].split(","))
        for a, b, n, shift, part in cp.pairs(
            cp.read(raw.read_text(encoding="utf-8-sig"))
        ):
            w.writerow(
                [
                    "S19A",
                    a["tag"],
                    a["line"],
                    b["tag"],
                    b["line"],
                    f"{shift:.3f}",
                    a["n"],
                    b["n"],
                    n,
                    int(part),
                    int(cp.usual(a, b)),
                    cp.click_twice(a, b),
                ]
            )
    if v == "original":
        assert list(csv.DictReader(p.open())) == [
            r for r in csv.DictReader(cols.open()) if r["table"] == "S19A"
        ]
    (t / "experiments").mkdir()
    (t / "experiments/behaviour-labels").symlink_to(
        base / "src/experiments/behaviour-labels"
    )
    (t / "retag.csv").symlink_to(raw)
    (t / "coda-pairs.csv").symlink_to(p)

    def run(name, *args):
        file = t / "experiments" / name
        file.parent.mkdir(exist_ok=True)
        code = (
            (base / "src/experiments" / name)
            .read_text()
            .replace(sha(original), sha(raw))
            .replace(sha(cols), sha(p))
        )
        file.write_text(code)
        return subprocess.check_output(
            [sys.executable, "-I", file, *args], cwd=t, text=True
        )

    scores = run("dual-view-timing/score.py", t)
    (t / "score.json").write_text(scores)
    check = json.loads(run("dual-view-timing/check.py", t, t / "score.json"))
    assert check["status"] == "PASS"
    s = json.loads(scores)["primary"]
    print(
        v,
        "dual-view",
        s["pairs_scored"],
        *[round(x, 4) for x in s["gain_pct"]],
        s["verdict"],
        check["status"],
    )
    triples = run("repeat-refusal/score.py", raw)
    line = next(x for x in triples.splitlines() if x.startswith("triples "))
    print(
        v,
        "repeat-refusal",
        re.search(r"'ok': (\d+)", line)[1],
        re.search(r"clear (\d+)", line)[1],
    )
    main = run("w01-entry/run.py", raw)
    independent = run("w01-entry/check.py", raw)

    def first(text):
        return next(x for x in text.splitlines() if x.startswith("mean "))

    assert first(main) == first(independent)
    print(v, "W01", re.search(r"scored (\d+)", main)[1], first(main))
