"""mend.py: write a copy of S19A in which every click counts once and every coda has a row of its own.

  python3 -I mend.py S19A.csv OUT.csv              both repairs
  python3 -I mend.py S19A.csv OUT.csv --clicks     only the clicks that are entered twice
  python3 -I mend.py S19A.csv OUT.csv --by-time    a new row stands behind the row it is cut from, not at the end
  python3 -I mend.py S19A.csv OUT.csv --s01 FILE   a new row starts at the time that sperm-whale-dialogues.csv gives

S19A.csv is dswp-2014-2016-retagged-maor-2025.csv. OUT.csv holds source data: keep it outside the repository.

1. The gaps of a row are the first ones that add up to its Duration, whatever nClicks says. The rest is set to 0.
2. A click that follows the one before by less than 1 ms is that click again. It is left out, and the row is counted anew.
3. A row that rows.csv cuts becomes one row for each part. The first part keeps the line, the others go to the end, so
   no other line moves. A new row starts at the sum of the gaps before it. That is up to 0.3 ms from its start in S01
   (line 3228: 0.65 s). A program that looks S01 up by the exact time needs --s01. Its codaNUM2018 is new, from 900001 on.
4. A changed row gets the guy_coda_type that most of the five unchanged codas with as many clicks and the most similar
   gaps carry. If there is none, the field is empty.
Coda, decision_tree_coda_type and the columns from past_codas to reverse_non_overlap_pair stay as listed."""
import csv, hashlib, io, sys
from collections import Counter, defaultdict
from pathlib import Path

SOURCE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
ONE = .001                                                      # seconds. Less than this is one click entered twice.


def listed(row):
    """rule 1: the gaps of a row in seconds"""
    every = [float(row[f"ICI{i}"] or 0) for i in range(1, 41)]
    return every[:max((i for i in range(1, 41) if every[i - 1] > 0 and sum(every[:i]) < float(row["Duration"]) + 1e-4), default=0)]


def once(row):
    """rule 2: the times of its clicks from its start, each click once, and which of the listed clicks they are"""
    at, which = [0.], [1]
    for i, gap in enumerate(listed(row), 2):
        if gap < ONE: continue
        at.append(at[-1] + gap); which.append(i)
    return at, which


def again(row):
    """how many clicks the row counts more than once"""
    return max(int(float(row["nClicks"])), len(listed(row)) + 1) - len(once(row)[0])


def mend(rows, cuts, what="both"):
    """the changed rows as {line: [first part, …]}; line 1 is the header"""
    alike = defaultdict(list)
    for row in rows:
        gap = listed(row)
        if gap and min(gap) >= ONE and len(gap) == int(float(row["nClicks"])) - 1: alike[len(gap)].append((gap, row["guy_coda_type"]))
    out, number = {}, 900000
    for line, row in enumerate(rows, 2):
        at, which = once(row); parts = cuts.get(line, [len(at)]) if what == "both" else [len(at)]
        stray = any(float(row[f"ICI{i}"] or 0) for i in range(len(listed(row)) + 1, 41))
        if len(parts) == 1 and not again(row) and not stray: continue
        if sum(parts) != len(at): sys.exit(f"line {line}: {len(at)} clicks, but rows.csv cuts it into {parts}")
        out[line], first = [], 0
        for part in parts:
            t = at[first:first + part]; gap = [b - a for a, b in zip(t, t[1:])]
            near = sorted((sum((x - y) ** 2 for x, y in zip(gap, g)), k) for g, k in alike[len(gap)])[:5]
            new = dict(row, nClicks=part, Duration=round(t[-1] - t[0], 10), guy_coda_type=Counter(k for _, k in near).most_common(1)[0][0] if near else "")
            if first: number += 1; new |= dict(TsTo=round(float(row["TsTo"]) + t[0], 6), codaNUM2018=number)
            for i in range(1, 41):
                new[f"ICI{i}"] = round(gap[i - 1], 10) if i <= len(gap) else 0.0
                k = which[first + i - 1] if i <= part else 99
                new[f"IPI{i}"] = row[f"IPI{k}"] if k <= 40 else "" if i <= part else 0.0
            out[line].append(new); first += part
    return out


def main(source, target, what="both", by_time=False, s01=None):
    raw = Path(source).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE: sys.exit(f"{source} is another version. rows.csv names lines of {SOURCE}")
    text = raw.decode("utf-8").splitlines(); reader = csv.DictReader(io.StringIO(raw.decode("utf-8"), newline="")); rows = list(reader)
    cuts = {int(r["line"]): [int(n) for n in r["clicks"].split()] for r in csv.DictReader(open(Path(__file__).with_name("rows.csv"), newline="")) if " " in r["clicks"]}
    changed = mend(rows, cuts, what); late = []
    if s01:                                                     # the row of the same tag and Whale with the same first gaps and the nearest start
        voice = defaultdict(list)
        for r in csv.DictReader(open(s01, encoding="utf-8-sig", newline="")): voice[r["REC"][:6], r["Whale"]].append(r)
        off = lambda r, new: sum(abs(float(r[f"ICI{i}"] or 0) - new[f"ICI{i}"]) > .002 for i in (1, 2, 3))
        for new in (n for v in changed.values() for n in v[1:]):
            new["TsTo"] = min(voice[new["Tag"], new["Whale"]], key=lambda r: (abs(float(r["TsTo"]) - new["TsTo"]) > 1, off(r, new), abs(float(r["TsTo"]) - new["TsTo"])))["TsTo"]

    def write(row):
        out = io.StringIO(); csv.DictWriter(out, reader.fieldnames, lineterminator="").writerow(row); return out.getvalue()
    with open(target, "w", newline="\n", encoding="utf-8") as f:
        f.write(text[0] + "\n")
        for line in range(2, len(text) + 1):
            new = [write(r) for r in changed.get(line, [])] or [text[line - 1]]
            f.write("\n".join(new if by_time else new[:1]) + "\n"); late += [] if by_time else new[1:]
        f.write("".join(r + "\n" for r in late))
    print(f"{len(rows)} rows, {len(changed)} changed: {sum(len(v) > 1 for v in changed.values())} cut, {sum(len(v) - 1 for v in changed.values())} new. Written: {target}")


if __name__ == "__main__":
    args = sys.argv[1:]; i = args.index("--s01") if "--s01" in args else len(args); s01 = args[i + 1:i + 2]; args = args[:i] + args[i + 2:]
    a = [x for x in args if not x.startswith("--")]
    if len(a) != 2 or i < len(sys.argv) - 1 and not s01 or set(x for x in args if x.startswith("--")) - {"--clicks", "--by-time"}: sys.exit(print(__doc__))
    main(*a, what="clicks" if "--clicks" in args else "both", by_time="--by-time" in args, s01=s01[0] if s01 else None)
