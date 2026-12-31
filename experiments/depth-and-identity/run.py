"""From the 16 pinned inputs to a cross-recorder forecast report. Writes aggregates only."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from minute import check_files, read, sample, fit, verify, predict, R70, FIRST, LAST
from linkage import clocks, link
from score import blocks, panel, groups
from identity import tables
from challenge import challenges
from completion import complete
from selective import selective
from prefix import check_prefixes
from clock_check import stress as clock_check


def joined(files, links, issues, models, shift=0):
    group = blocks(r["day"] for r in issues if r["file"][0] == R70 and FIRST <= r["day"] < LAST)
    out = []
    for a in links:
        copy = dict(a["row"])
        assert copy["file"][0] == R70 and copy["m"] == 6
        for field in ("A", "last", "prev", "now", "y"):
            if copy[field] is not None:
                copy[field] += shift
        for name, model in models.items():
            copy[name] = predict(model, copy)
        a0, a1 = copy["prev"], copy["now"]
        diff = a1 - a0 if a0 is not None and a1 is not None else None
        target = files[a["second"]]
        before = target.depth(a["local"], 0)
        after = target.depth(a["local"], 2)
        copy.update(
            pre=before,
            post=after,
            linear=None if diff is None else a1 + diff,
            linear90=None if diff is None else a1 + 1.5 * diff,
            pre_P=None if before is None else before + copy["P"] - copy["H"],
            pre_Q=None if before is None else before + copy["Q"] - copy["E"],
            count=a["coincidences"],
            holdout=a["validation"],
            block=group[copy["day"]],
        )
        out.append(copy)
    return out


def process(repo, folder):
    check_files(repo, folder)
    files = read(repo)
    issues = sample(files)
    models = fit(issues)
    base = verify(issues, models)
    clicks = clocks(folder)
    info, matched = link(files, issues, clicks)
    for k in ("at_31", "at_71", "at_51"):
        info.setdefault(k, 0)
    prefix_controls = check_prefixes(files, issues, models, clicks, matched)
    rows = joined(files, matched, issues, models)
    stress = {
        "held_out": [r for r in rows if r["holdout"] >= 3],
        "twenty": [r for r in rows if r["count"] >= 20],
        "oct28_nov04": [r for r in rows if r["day"] < "20191105"],
        "nov05_on": [r for r in rows if r["day"] >= "20191105"],
        "reference_900m": joined(files, matched, issues, models, 32),
    }
    details = {}
    for day, part in sorted(groups(rows, "day").items()):
        s = panel(part, False)
        details[day] = dict(
            links=len(part),
            files=s["files"],
            scored=s["later"]["n"],
            pre_post=s["HP"]["n"],
            missing705_recovered=s["recovered"]["n"],
            HP=s["later"].get("HP"),
            EQ=s["later"].get("EQ"),
            HP_diff=s["HP"].get("delta"),
            EQ_diff=s["EQ"].get("delta"),
        )
    audit = tables(files, issues, rows, models)
    return dict(
        prefix_controls=prefix_controls,
        clock_check=clock_check(folder, files, matched, rows),
        recovery=selective(files, issues),
        completion=complete(files, issues, rows),
        challenge=challenges(files, issues, rows, models),
        identity=audit,
        replay=base,
        linkage=info,
        dates=details,
        primary=panel(rows),
        stress={k: panel(v, False) for k, v in stress.items()},
    )


def main():
    if not __debug__:
        raise RuntimeError("Please enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("parquet", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    out = args.out.resolve()
    if any((p / ".git").exists() for p in out.parents) or any(
        out.is_relative_to(p.resolve()) for p in (args.repo, args.parquet, Path(__file__).parent)
    ):
        parser.error("choose a fresh file outside the study, data and checkout")
    if out.exists():
        parser.error("output file exists")
    result = process(args.repo, args.parquet)
    with out.open("x") as f:
        json.dump(result, f, indent=1, sort_keys=True, allow_nan=False)
        f.write("\n")
    print("verified original fit", result["replay"])
    print("links", result["linkage"])
    for k, r in result["primary"].items():
        if isinstance(r, dict):
            print(k, {a: v for a, v in r.items() if "checks" not in a})


if __name__ == "__main__":
    main()
