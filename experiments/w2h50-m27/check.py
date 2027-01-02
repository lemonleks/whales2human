"""Read-only checks for the M27 synthetic audit."""
import csv
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
m = runpy.run_path(str(HERE / "run.py"))


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def verify():
    data = m["audit"]()
    labels = ("true", "false", "null", '"false"')
    pairs = {(x, y) for x in labels for y in labels}
    target = {("true", "true")}
    paths = {
        "P2": "retry-cleared",
        "Q7": "reserved>setup-failed>retry-cleared>consumed>failed",
        "R8": "reserved>consumed>no-score",
        "Y2": "reserved>setup-failed>consumed-uncertain",
    }
    for filename, size in (("matrix.csv", len(pairs)), ("controls.csv", len(paths)), ("totals.csv", 1)):
        rows = data[filename]
        require(len(rows) == 2 * size, filename)
        path = HERE.parent / "results" / filename
        if path.parent.exists():
            with path.open(encoding="utf-8", newline="") as stream:
                saved = list(csv.reader(stream))
            require(saved == [list(rows[0])] + [list(map(str, r.values())) for r in rows], filename)

    decisions = {}
    for name in ("original", "strict"):
        cases = [r for r in data["matrix.csv"] if r["guard"] == name]
        seen = {(r["no_scoring"], r["no_access"]) for r in cases}
        require(seen == pairs and len(cases) == len(seen), name)
        decisions[name] = {(r["no_scoring"], r["no_access"]): r["allowed"] for r in cases}
        positive = {"true", '"false"'} if name == "original" else {"true"}
        permits = {(x, y) for x in positive for y in positive}
        for r in cases:
            pair = r["no_scoring"], r["no_access"]
            require(r["allowed"] is (pair in permits), r)
            require(r["expected"] is (pair in target), r)
            require(r["match"] is (pair not in (permits ^ target)), r)
            require(r["state"] == ("retry-cleared" if pair in permits else "consumed-uncertain"), r)
        total, = [r for r in data["totals.csv"] if r["guard"] == name]
        require(total == dict(guard=name, pairs=len(pairs), allowed=len(permits),
                              denied=len(pairs - permits), errors=0,
                              deviations=len(permits ^ target), scoring_calls=0), total)
        require(total["pairs"] == total["allowed"] + total["denied"] + total["errors"], total)
        controls = [r for r in data["controls.csv"] if r["guard"] == name]
        require({r["test"] for r in controls} == set(paths), name)
        for r in controls:
            require(r["trace"] == paths[r["test"]] and r["accepted"] is False, r)

    before, after = decisions["original"], decisions["strict"]
    boolean_pairs = {p for p in pairs if set(p) <= {"true", "false"}}
    require(all(before[p] == after[p] for p in boolean_pairs), "Boolean disagreement")
    changed = {p for p in pairs if before[p] != after[p]}
    string_errors = {p for p in pairs if '"false"' in p and not {"false", "null"}.intersection(p)}
    require(changed == string_errors and all(before[p] and not after[p] for p in changed),
            ("Unexpected retry changes", changed))

    table = m["transitions"]()
    for value in (1, 0, "", "true", [], {}, object()):
        for a, b in ((True, value), (value, True)):
            require(m["probe"](table, m["strict"], a, b) == ("consumed-uncertain", False), value)
    owner = m["OWNER"]
    t = m["Trial"](table, m["strict"])
    require(not t.record(owner, "retry-cleared"), "Bypassed failure")
    t.setup_failure(no_scoring=True, no_access=True)
    for revised in (("mock-B", *owner[1:]), (owner[0], "P2", owner[2]), (*owner[:2], "score_v2")):
        snapshot = t.trace.copy()
        require(not t.record(revised, "consumed") and t.trace == snapshot, revised)
    require(t.record(owner, "consumed") and not t.record(owner, "consumed"), "Single use")
    denied = m["Trial"](table, m["strict"])
    denied.setup_failure(no_scoring=None, no_access=True)
    for status in ("setup-failed", "retry-cleared", "consumed"):
        require(not denied.record(owner, status), status)


if __name__ == "__main__":
    verify()
    print("W2H_OK_M27")
