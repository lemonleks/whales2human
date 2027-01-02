"""M27. Offline synthetic replay of the post-reservation transitions."""
import ast
import csv
import hashlib
import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent / "inputs" / "public"
RESULTS = HERE.parent / "results"
PINS = {
    "blinded_pilot.py": "3e66166c57813a056d8b15f846b2b410738710c4f7b14db736d34de4eb2ca96a",
    "encounters.csv": "16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21",
}
VALUES = (True, False, None, "false")
OWNER = ("mock-A", "P1", "score_v1")


def original(no_scoring, no_access):
    return no_scoring and no_access


def strict(no_scoring, no_access):
    return no_scoring is True and no_access is True


def transitions():
    for name, digest in PINS.items():
        data = (PUBLIC / "tools" / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unexpected input: {name}")
    source = (PUBLIC / "tools/blinded_pilot.py").read_text(encoding="utf-8")
    patch = (HERE / "fix.patch").read_text(encoding="utf-8").splitlines()
    before, after = ([s[1:] for s in patch[3:] if s[0] != skip] for skip in "+-")
    if source.splitlines()[70:74] != before:
        raise ValueError("Patch context mismatch")
    ours = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    for lines, guard in ((before, "original"), (after, "strict")):
        expr = ast.parse(lines[2].strip()).body[0].value
        fn, = [f for f in ours.body if getattr(f, "name", "") == guard]
        if ast.dump(expr) != ast.dump(fn.body[0].value):
            raise ValueError("Guard mismatch")
    table, = [n.value for n in ast.walk(ast.parse(source))
              if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "allowed"]
    return ast.literal_eval(table)


class Trial:
    def __init__(self, table, guard, owner=OWNER):
        self.table, self.guard, self.owner = table, guard, owner
        self.trace = ["reserved"]

    def record(self, request, status):
        if request != self.owner or status not in self.table.get(self.trace[-1], ()):
            return False
        self.trace.append(status)
        return True

    def advance(self, status):
        if not self.record(self.owner, status):
            raise ValueError(status)

    def setup_failure(self, *, no_scoring, no_access):
        self.advance("setup-failed")
        cleared = self.guard(no_scoring, no_access)
        self.advance("retry-cleared" if cleared else "consumed-uncertain")


def probe(table, guard, a, b, retry=OWNER):
    t = Trial(table, guard)
    t.setup_failure(no_scoring=a, no_access=b)
    state = t.trace[-1]
    return state, t.record(retry, "consumed")


def scenario(table, guard, batch):
    draft = {"Q7": "mock-A", "R8": "mock-B", "Y2": "mock-E"}[batch]
    t = Trial(table, guard, (draft, *OWNER[1:]))
    if batch != "R8":
        t.setup_failure(no_scoring=True, no_access=batch == "Q7")
    if batch == "Q7":
        if t.record(("mock-A", "P2", "score_v2"), "consumed"):
            raise ValueError("Revised request accepted")
        t.advance("consumed")
        t.advance("failed")  # Recorded source fixture, never scored here.
    if batch == "R8":
        t.advance("consumed")
        t.advance("no-score")
    return ">".join(t.trace), t.record(t.owner, "consumed")


def audit():
    table = transitions()
    calls = []

    def monitor(frame, event, arg):
        if event == "call" and frame.f_code.co_name == "score_v1":
            calls.append(1)

    previous = sys.getprofile()
    sys.setprofile(monitor)
    rows, controls, totals = [], [], []
    try:
        for guard in (original, strict):
            name = guard.__name__
            start = len(calls)
            cases = []
            for a, b in itertools.product(VALUES, repeat=2):
                expected = a is True and b is True
                try:
                    state, allowed = probe(table, guard, a, b)
                    ok = allowed == expected and state == (
                        "retry-cleared" if expected else "consumed-uncertain")
                except Exception as exc:
                    state, allowed, ok = repr(exc), None, False
                cases.append(dict(guard=name, no_scoring=json.dumps(a), no_access=json.dumps(b),
                                  state=state, allowed=allowed, expected=expected, match=ok))
            rows.extend(cases)
            for test in ("P2", "Q7", "R8", "Y2"):
                try:
                    if test == "P2":
                        trace, accepted = probe(table, guard, True, True, ("mock-A", "P2", OWNER[2]))
                    else:
                        trace, accepted = scenario(table, guard, test)
                except Exception as exc:
                    trace, accepted = repr(exc), None
                controls.append(dict(guard=name, test=test, trace=trace, accepted=accepted))
            totals.append(dict(guard=name, pairs=len(cases),
                               allowed=sum(c["allowed"] is True for c in cases),
                               denied=sum(c["allowed"] is False for c in cases),
                               errors=sum(c["allowed"] is None for c in cases),
                               deviations=sum(not c["match"] for c in cases),
                               scoring_calls=len(calls)-start))
    finally:
        sys.setprofile(previous)
    return {"matrix.csv": rows, "controls.csv": controls, "totals.csv": totals}


if __name__ == "__main__":
    outputs = audit()
    RESULTS.mkdir(exist_ok=True)
    for filename, rows in outputs.items():
        with (RESULTS / filename).open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    for total in outputs["totals.csv"]:
        print(total)
