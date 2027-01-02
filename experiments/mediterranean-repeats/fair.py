"""Twenty fairer draws of 33 other rows: does a result hang on the repeats, or does it move as easily without other codas like them?

  python3 -I fair.py tables S782M.csv INPUTS FIX      the three tables in INPUTS without 33 other rows, in FIX/fair01 to FIX/fair20
  python3 -I fair.py count OUT.csv WORK ...           after `again.py run WORK INPUTS once=... fair01=... fair20=...`: each printed number that gets a mark
                                                      without the repeats, and how many of the draws give the same mark to the same number. The marks
                                                      are a sign that turns, a p that crosses .05, .025 or .01, and another word of verdict. A line can
                                                      hold several statistics, so each of its numbers is looked at alone. `numbers` marks a line that
                                                      holds more or fewer numbers than before. A line with a tab is a single case and left out, and so
                                                      is a command that stops on a table. Two gains of T-782 and one number of T-1237 cross no limit and get
                                                      no mark. For them it counts the draws that move the number at least as far, up or down ("as far")

The draws sham1 to sham3 of repeats.csv hold no clean coda of five clicks or more, the 33 repeats hold eight. Here each second row has a stand-in of its
own: a row of the same region with the same number of clicks and the same mark of contamination, from a recording that holds no repeat. Python's
random draws it, with the number of the draw as the seed. Start it in the root of a checkout. Only the standard library is needed.
"""
import csv
import hashlib
import json
import os
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parents[2] / "tools"), str(HERE.parent)]
DRAWS = [f"fair{n:02d}" for n in range(1, 21)]
FAR = {"experiments/typeexpiry_med.py": ("wide, local, gain,", 3, 2),    # T-782's two gains: the third number of the first two such lines
       "experiments/coda_1237.py": ("limit S782M True ", 5, 1)}           # the most that T-1237's rule could gain
LIMITS = .05, .025, .01
YEAR = re.compile(r"\((\d{4}), (?:np\.float64\()?(?=[-+]?\d*\.?\d)")      # "(2014, -0.0042)" in a list of omissions: the value of that year


def drawn(table):
    """repeats.csv with one more column for each draw: the codanum of the row that goes in place of the second one."""
    import repeats
    with open(table, newline="", encoding="utf-8-sig") as f:
        rows = {r["codanum"]: r for r in csv.DictReader(f)}
    pairs = repeats.listed()
    like = {c: (r["loc"], r["nclicks"], r["codacontam"].strip().lower()) for c, r in rows.items()}
    marked = {rows[p[k]]["file"] for p in pairs for k in ("first", "second")}
    for n, name in enumerate(DRAWS, 1):
        chance, taken = random.Random(n), set()
        for p in pairs:
            p[name] = chance.choice([c for c in rows if like[c] == like[p["second"]] and rows[c]["file"] not in marked and c not in taken])
            taken.add(p[name])
    return pairs


def tables(table, inputs, fix):
    import again
    import repeats
    pairs = drawn(table)
    repeats.listed = lambda: pairs
    for folder, _, files in os.walk(inputs, followlinks=True):
        for path in (Path(folder, f) for f in files):
            if path.suffix in (".csv", "") and path.stat().st_size < 2e7 and hashlib.sha256(path.read_bytes()).hexdigest() in again.HASHES:
                for name in DRAWS:
                    to = Path(fix, name, path.relative_to(inputs))
                    to.parent.mkdir(parents=True, exist_ok=True)
                    repeats.write(path, to, name, quiet=True)


def tied(a, b):
    """{number of the line in a: (line of a, line of b)}. With another number of lines the words before the first number tie them."""
    a, b = a.splitlines(), b.splitlines()
    if len(a) == len(b):
        return dict(enumerate(zip(a, b)))

    def label(line):
        return re.split(r"[-+]?\d*\.\d+", line)[0]
    found, both = defaultdict(list), {}
    for line in b:
        found[label(line)].append(line)
    for n, line in enumerate(a):
        if found[label(line)]:
            both[n] = line, found[label(line)].pop(0)
    return both


def placed(line):
    """{place: number} for the numbers of a line. The place is the how-manieth number it is, or the year for a value in a list of years,
    because a draw can add a year to such a list or take one out."""
    import rerun
    years = {m.end(): m for m in YEAR.finditer(line)}
    given, place = {}, 0
    for number in rerun.NUMBER.finditer(line):
        if number.start() in years:
            given["year " + years[number.start()][1]] = number
        elif not any(m.start() <= number.start() < m.end() for m in years.values()):
            place += 1
            given[place] = number
    return given


def marks(x, y):
    """{(place in the line, mark): (from, to)} for two versions of one line. Each number and each word of verdict is compared with its own counterpart."""
    import rerun
    if x == y:
        return {}
    given, a, b = {}, placed(x), placed(y)
    if {k for k in a if isinstance(k, int)} != {k for k in b if isinstance(k, int)}:
        return {("-", "numbers"): (str(len(a)), str(len(b)))}              # nothing ties the numbers of the two lines
    of_a_p = [{m.start(1) for m in rerun.P.finditer(line)} for line in (x, y)]
    for k in a.keys() & b.keys():
        u, v = a[k], b[k]
        p, q = float(u[0]), float(v[0])
        if p * q < 0 and max(abs(p), abs(q)) > 1e-4:
            given[str(k), "sign"] = u[0], v[0]
        if u.start() in of_a_p[0] and v.start() in of_a_p[1]:
            given.update({(str(k), f"p at {limit}"): (u[0], v[0]) for limit in LIMITS if (p <= limit) != (q <= limit)})
    for k, (u, v) in enumerate(zip(rerun.WORD.findall(x), rerun.WORD.findall(y)), 1):
        if u.lower() != v.lower():
            given[str(k), "word"] = u, v
    return given


def moved(program, text):
    """[(number, line)] for the numbers of FAR"""
    start, place, most = FAR[program]
    return [(float(placed(line)[place][0]), line) for line in text.splitlines() if line.startswith(start)][:most]


def count(out, *works):
    seen = {}
    for path in (p for work in works for p in sorted(Path(work, "runs").glob("*.json"))):
        block = json.loads(path.read_text())
        passes = block["passes"]
        for k, step in enumerate(block["steps"]):
            have = [d for d in DRAWS if d in passes and passes[d][k]["code"] == 0]
            if step["id"] is None or not have or any(d not in passes or passes[d][k]["code"] != 0 for d in ("plain", "once")):
                continue                                                  # a command that stops has no whole output to compare
            plain, program = passes["plain"][k]["out"], step["program"]
            if program in FAR:
                others = [moved(program, passes[d][k]["out"]) for d in have]
                for n, ((was, x), (now, y)) in enumerate(zip(moved(program, plain), moved(program, passes["once"][k]["out"]))):
                    far = sum(abs(g[n][0] - was) >= abs(now - was) for g in others)
                    seen[program, n, x, str(FAR[program][1]), "as far"] = was, now, far, len(have), y
            draws = [tied(plain, passes[d][k]["out"]) for d in have]
            for n, (x, y) in tied(plain, passes["once"][k]["out"]).items():
                if "\t" in x:
                    continue
                for (place, mark), (was, now) in marks(x, y).items():
                    seen[program, n, x, place, mark] = was, now, sum(n in d and (place, mark) in marks(*d[n]) for d in draws), len(have), y
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("program", "mark", "same_mark", "draws", "number", "published", "without_repeats", "published_line", "line_without_repeats"))
        for (program, n, x, place, mark), (was, now, same, draws, y) in sorted(seen.items()):
            w.writerow((program, mark, same, draws, place, was, now, x.strip(), y.strip()))
            print(f"{same:2} of {draws}  {program.removeprefix('experiments/')}  {mark}: {was} -> {now}   [{x.strip()[:90]}]")

if __name__ == "__main__":
    words = sys.argv[1:]
    if words[:1] == ["tables"] and len(words) == 4:
        tables(*words[1:])
    elif words[:1] == ["count"] and len(words) > 2:
        count(*words[1:])
    else:
        sys.exit(__doc__ if words != ["--help"] else print(__doc__))
