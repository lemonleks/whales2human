"""Does the search find the study that a new one builds on? Follows plan.md in this folder.

    python3 -I tools/prior-plans/measure.py [--pairs pairs.csv]      # some minutes, about 2 GB of memory
    python3 -I tools/prior-plans/measure.py --groups      # 40 plans joined to a page, to be read by hand
    python3 -I tools/prior-plans/measure.py --prs FILE    # open plans that name another open request first
"""
import argparse
import csv
import posixpath
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import prior_studies as studies  # noqa: E402
import prior_work_scan as pws  # noqa: E402

SEED, EACH, FIRST = 5194, 150, 8


def bare(text):
    """A text without links and their words, addresses, IDs, account names and paths."""
    text = re.sub(r"!?\[(?:[^\[\]]|\[[^\]]*\])*\]\([^)]*\)", " ", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"\[?\b[TWH]-?\d+\b\]?|#\d+|@[\w-]+|\bNNNN\b", " ", text)
    return re.sub(r"[\w.~-]*/[\w./~-]+|\b[\w-]+\.(?:md|py|csv|txt|json)\b", " ", text)


def cases(texts, where):
    """All pairs of a plan and the study its first outside link leads to."""
    folders = defaultdict(list)
    for f in where:
        if studies.is_plan(f):
            folders[posixpath.dirname(f)].append(f)
    out = {"plan only": [], "with page": []}
    for study, shown, title, text in texts:
        if not studies.is_plan(shown):
            continue
        for target in studies.links(shown, text):
            target = target.split("#")[0]
            if target not in where:                  # a folder or its README: the study of its plan.md
                folder = posixpath.dirname(target) if target.endswith("README.md") else target
                target = f"{folder}/plan.md" if folder != "experiments" and f"{folder}/plan.md" in folders.get(folder, ()) else target
            parent = where.get(target)
            if parent and parent != study and posixpath.dirname(target) != posixpath.dirname(shown):
                out["with page" if studies.is_page(parent) else "plan only"].append((shown, study, parent, title, text))
                break
    drawn = {}
    for kind, rows in out.items():
        rows.sort(key=lambda r: r[0])
        random.Random(f"{SEED} {kind}").shuffle(rows)
        seen, keep = set(), []
        for r in rows:
            folder = posixpath.dirname(r[0]) if r[0].count("/") > 1 else r[0]
            if r[2] in seen or folder in seen or len(bare(r[4]).split()) < 30:
                continue
            seen |= {r[2], folder}
            keep.append(r)
        drawn[kind] = (len(rows), keep[:EACH])
    return drawn


def place(hits, parent):
    return next((i for i, h in enumerate(hits, 1) if h["study"] == parent), 0)


def one(job, lists):
    """Places of the parent in each list of texts, for the long and the short query."""
    child, study, parent, title, text = job
    row = [child, study, parent]
    for query, short in ((bare(text), False), (bare(title), True)):
        if short and len(query.split()) < 4:
            row += ["", "", ""]
            continue
        row += [place(studies.rank(t, query, short, study), parent) for t in lists]
    return row


def requests(file):
    """Does the plan of an open request find the other open request that it names first?"""
    snapshot = studies.read_snapshot(file)
    texts, _ = studies.load(ROOT, False, snapshot)
    ready = list(studies.words(t for t in texts if t[0].startswith("#")))
    numbers, places = {pr["number"] for pr in snapshot["pull_requests"]}, []
    for pr in snapshot["pull_requests"]:
        for plan in pr["plans"]:
            named = [int(n) for n in re.findall(r"(?:/pull/|#)(\d+)", plan["text"]) if int(n) != pr["number"]]
            if (ROOT / plan["path"]).exists() or not named or named[0] not in numbers or len(bare(plan["text"]).split()) < 30:
                continue
            places.append(place(studies.rank(ready, bare(plan["text"]), False, f"#{pr['number']}"), f"#{named[0]}"))
            print(f"  #{pr['number']} names #{named[0]} first: place {places[-1]} of {len(numbers) - 1}")
            break
    print(f"{len(numbers)} open requests of {snapshot['captured']:%Y-%m-%d %H:%M} UTC, {len(places)} such plans, among the first {FIRST}: {sum(1 <= p <= FIRST for p in places)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pairs", type=Path)
    parser.add_argument("--groups", action="store_true")
    parser.add_argument("--prs", type=Path)
    args = parser.parse_args()
    if args.prs:
        return requests(args.prs)
    texts, found = studies.load(ROOT, True, None)
    where = {f: s for s, v in found.items() for f in v["files"]}
    if args.groups:
        joined = sorted((f, s) for f, s in where.items() if studies.is_plan(f) and studies.is_page(s))
        for f, s in random.Random(SEED).sample(joined, 40):
            print(f, s, sep="\t")
        return
    drawn = cases(texts, where)
    ready = list(studies.words(texts))
    # pages alone, as today; plans mixed in; only studies that have no page
    lists = ([t for t in ready if studies.is_page(t[1])], ready, [t for t in ready if not studies.is_page(t[0])])
    rows = []
    for kind, (n, jobs) in drawn.items():
        print(f"{kind}: {n} plans link first to such a study, {len(jobs)} drawn", flush=True)
        got = [one(job, lists) for job in jobs]
        rows += [[kind, *r] for r in got]
        for name, at in (("long", 3), ("short", 6)):
            use = [r for r in got if r[at] != ""]
            found = [sum(1 <= r[at + i] <= FIRST for r in use) for i in range(3)]
            print(f"  {name}, {len(use)} queries, parent among the first {FIRST}: pages alone {found[0]}, plans mixed in {found[1]}, "
                  f"list of studies with plans only {found[2]}")
            lost = sum(1 <= r[at] <= FIRST and not 1 <= r[at + 1] <= FIRST for r in use)
            won = sum(1 <= r[at + 1] <= FIRST and not 1 <= r[at] <= FIRST for r in use)
            print(f"    found only without plans {lost}, only with plans {won}")
    if args.pairs:
        with args.pairs.open("w", newline="", encoding="utf-8") as f:
            out = csv.writer(f, lineterminator="\n")
            out.writerow(["kind", "child", "child_study", "parent", "long_pages", "long_mixed", "long_plans_only", "short_pages", "short_mixed", "short_plans_only"])
            out.writerows(rows)


if __name__ == "__main__":
    main()
