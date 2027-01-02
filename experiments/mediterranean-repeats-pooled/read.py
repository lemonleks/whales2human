"""The classes of plan.md and the values that the result page gives, from a finished run. It writes results.json.

  python3 -I experiments/mediterranean-repeats-pooled/read.py WORK ANSWERED INPUTS FIX OUT.json

WORK is the folder of pooled.py run. ANSWERED holds the outputs of answered.py as shape-plain.json, shape-once.json and so on.
INPUTS and FIX are the folders of pooled.py. Run collect and T-3340's moves.py first: it reads commands.csv and studies.csv beside it.
Start it in the root of a checkout.
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "mediterranean-repeats")]
import check  # noqa: E402
import one_day  # noqa: E402

COPIES = ("plain", "once", "sure", "first", "sham1", "sham2", "sham3")
SHAPE = "recheck-tempo-shape-architecture-transfer"
VERDICT = re.compile(r"(^|/)(overall_)?(verdict|decision)(/|$)")


def flat(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from flat(v, f"{path}/{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from flat(v, f"{path}/{i}")
    else:
        yield path, o


def main_runs(work, study):
    """{copy: step} for the main program of a study"""
    program = f"experiments/{study}/{check.MAIN[study][0]}"
    found = []
    for f in sorted(Path(work, "runs").glob("*.json")):
        block = json.loads(f.read_text())
        for k, step in enumerate(block["steps"]):
            passes = block["passes"]
            if step["id"] is not None and step["program"] == program and "--self-test" not in passes["plain"][k]["args"]:
                found.append({name: passes[name][k] for name in COPIES if name in passes})
    if not found:
        sys.exit(f"{study}: no run of {program}")
    return max(found, key=lambda runs: sum(r["code"] == 0 for r in runs.values()))      # a page can fill in one command in two ways


def printed(step):
    """The values of every JSON that a run has printed or written"""
    found = {}
    for name, text in {"": step["out"], **step["files"]}.items():
        if "cases" not in name:
            try:
                found.update((name + k, v) for k, v in flat(json.loads(text)))
            except ValueError:
                pass
    return found


def pick(values, copy, end):
    found = {v for k, v in values[copy].items() if k.endswith(end)}
    assert len(found) == 1, f"{end} on {copy}: {found}"
    return found.pop()


def main():
    if len(sys.argv) != 6:
        sys.exit(__doc__ if sys.argv[1:] != ["--help"] else print(__doc__))
    work, answered, inputs, fix, out = sys.argv[1:]
    with open(HERE / "studies.csv", newline="") as f:
        moved = {r["study"]: r["outcome"] for r in csv.DictReader(f)}
    studies, values = {}, {}
    for study in sorted(check.MAIN):
        runs = main_runs(work, study)
        said = {name: printed(r) for name, r in runs.items() if r["code"] == 0}
        if study == SHAPE:
            said = {name: dict(flat(json.loads(Path(answered, f"shape-{name}.json").read_text()))) for name in COPIES}
        values[study] = {name: said.get(name, said.get("plain")) for name in COPIES if name in said or name not in runs}
        if "plain" not in said or "once" not in said and "once" in runs:
            bad = runs["plain"] if runs["plain"]["code"] != 0 else runs["once"]
            studies[study] = {"class": "cannot run", "why": "more than 600 seconds" if bad["code"] == "time" else "stops"}
            continue
        now = values[study].get("once", said["plain"])
        turned = sorted(k for k, v in said["plain"].items() if VERDICT.search(k) and now.get(k) != v)
        studies[study] = {"class": "verdict changes" if turned else moved[study]}
        if turned:
            studies[study]["verdicts"] = {k: {n: v[k] for n, v in values[study].items()} for k in turned}

    turns = {}
    for study, said in values.items():
        if studies[study]["class"] != "cannot run":
            for k, v in said["plain"].items():
                other = {name: s.get(k) for name, s in said.items() if name != "plain" and s.get(k) != v}
                if VERDICT.search(k) and other:
                    turns.setdefault(study, {})[k] = other

    def over(study, end):
        return {name: pick(values[study], name, end) for name in COPIES if name in values[study]}
    rhythm, order, jitter = "rhythm-ratio-quantization", "coda-transition-irreversibility", "recheck-interior-jitter-type"
    block = "recheck-s782m-shared-type-regional-rhythm-block-transfer"
    items = {"rhythm: verdict": over(rhythm, "summary/overall_verdict"),
             "rhythm: S782M H2 p": over(rhythm, "datasets/S782M/h2_noniso_4/cross_coda_null/p_value"),
             "transition: S782M_BAL p_rev_tv": over(order, "cohorts/S782M_BAL/rev_null/p_rev_tv"),
             "jitter: verdict": over(jitter, "/verdict"),
             "jitter: gain": over(jitter, "/primary/gain"),
             "jitter: interval low": over(jitter, "/ci95/0"),
             "jitter: interval high": over(jitter, "/ci95/1"),
             "regional: decision": over(block, "/primary/decision"),
             "regional: matched": over(block, "/primary/matched"),
             "regional: scored": over(block, "/primary/scored"),
             "shape: S782M uneven score": over(SHAPE, "/catalogues/S782M/legacy/uneven/3")}
    control = {}
    for name, table in (("published", Path(inputs, "med.csv")), ("once", Path(fix, "once", "med.csv"))):
        days = one_day.by_day(one_day.fives(table), 5)[0]
        control[name] = {"mean": round(mean(days.values()), 2), "31 July 2004": round(days["7/31/2004"], 1), "rows": len(table.read_bytes().splitlines()) - 1}
    with open(HERE / "commands.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    result = {"classes": dict(Counter(s["class"] for s in studies.values())), "studies": studies, "verdicts that another copy turns": turns, "items": items, "control": control,
              "commands": dict(Counter(r["result"] for r in rows)),
              "changed on the same bytes under another path": sum(r["nothing"].startswith(("differs", "stops")) for r in rows)}
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
