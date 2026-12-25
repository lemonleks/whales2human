"""Read the stored runs with the rules of rules.py and print the table of the plan.

  python3 -I score.py WORK            the plain runs against the published verdicts, then every planted size
Writes pages.csv beside this file.
"""
import csv
import json
import math
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rules  # noqa: E402

SHARES = ("1", "0.6", "0.3", "0.1")
DRAWS = dict(this=(5, 4, 1), near=(3, 3, 0), other=(3, 3, 0))   # plants and shams, least yes with the plant, most with the sham


def wilson(k, n, z=1.959964):
    if not n:
        return "no page"
    p, d = k / n, 1 + z * z / n
    m, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{k} of {n} ({100 * p:.0f}%, {100 * (m - h):.0f} to {100 * (m + h):.0f})"


def got(work, page, name):
    f = work / "out" / page.replace("/", "_") / f"{name}.json"
    return rules.read(page, json.loads(f.read_text())) if f.exists() else None


def state(plant, sham, ask):
    """What one reading says at one size, from the yes answers of the plants and the shams."""
    _, need, most = DRAWS[ask]
    if None in plant or None in sham:
        return "stops"
    if sum(sham) > most and sum(plant) >= need:
        return "fooled"
    return "sees" if sum(plant) >= need else "misses"


def main(work):
    rows, seen = [], {}
    for page, (kind, ask, rule, _) in rules.PAGES.items():
        plain = got(work, page, "plain") if rule else "not run"
        row = dict(page=page, plant=kind, asks=ask, plain_strict="", plain_loose="", number="")
        if not isinstance(plain, tuple):
            row["note"] = plain if rule else rules.PAGES[page][3]
            rows.append(row)
            continue
        row.update(plain_strict="yes" if plain[0] else "no", plain_loose="yes" if plain[1] else "no", number=f"{plain[2]:.5g}")
        for share in SHARES:
            names = [f"{kind}-{share}-{s}" for s in range(1, DRAWS[ask][0] + 1)]
            both = [[got(work, page, n + end) for n in names] for end in ("", "-sham")]
            if None in both[0] or None in both[1]:
                continue
            for i, way in enumerate(("strict", "loose")):
                p, q = ([r[i] if isinstance(r, tuple) else None for r in x] for x in both)
                s = "already yes" if plain[i] else state(p, q, ask)
                seen[page, share, way] = s
                row[f"{way}_{share}"] = f"{s} {sum(map(bool, p))}/{sum(map(bool, q))}"
        rows.append(row)
    names = ["page", "plant", "asks", "plain_strict", "plain_loose", "number", *[f"{w}_{s}" for w in ("strict", "loose") for s in SHARES], "note"]
    with open(HERE / "pages.csv", "w", newline="") as f:
        w = csv.DictWriter(f, names, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("drawn", len(rows), "| not run or not read", sum("note" in r for r in rows))
    for way in ("strict", "loose"):
        for share in SHARES:
            for asks in (("this",), ("near",), ("other",), ("this", "near", "other")):
                c = Counter(s for (p, sh, w), s in seen.items() if (sh, w) == (share, way) and rules.PAGES[p][1] in asks)
                n = c["sees"] + c["misses"] + c["fooled"]
                if n or c:
                    print(f"{way:6} share {share:5} asks {'/'.join(asks):15} sees {wilson(c['sees'], n)}", dict(c))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
