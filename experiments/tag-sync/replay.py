"""Reproduce the two-catalogue screen, writing aggregate rows only."""
from collections import defaultdict, Counter
import csv
from hashlib import file_digest
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tag_sync import S, regular, estimate, matches, compare

HASHES = {"retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
          "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"}


def codas(path):
    trains, masks, original = (defaultdict(list) for _ in range(3))
    starts = {}
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as src:
        for row in csv.DictReader(src):
            tag = "sw"+row["Date"][-2:]+"_"+row["Tag"][2:]
            stamp = row["TagOnTime"]
            value = sum(m*int(x) for m,x in zip((3600,60,1),stamp.split(":"))) if stamp else None
            if starts.setdefault(tag, value) != value:
                raise ValueError("Inconsistent start")
            counts[tag] += 1
            n = int(row["nClicks"])
            gaps = [float(row[f"ICI{k}"]) for k in range(1, min(n,41))]
            start = float(row["TsTo"])
            end = start+max(float(row["Duration"]), sum(gaps))
            shift = 0
            if tag == "sw15_078c" and end >= 16346:
                masks[tag].append((round(start*S)-60*S, 10**15))
                continue
            if tag == "sw15_091a":
                if start < 6432 <= end:
                    masks[tag].append((round(start*S)-60*S, round((end+11.23)*S)+60*S))
                    continue
                if start >= 6432:
                    shift = 11_230_000
            masks[tag].append((round(start*S)+shift-60*S,round(end*S)+shift+60*S))
            if n < 4 or min(gaps[:4]) <= 0:
                continue
            seq = tuple(round((start+sum(gaps[:i]))*S) for i in range(min(n,5)))
            trains[tag].append(tuple(t+shift for t in seq))
            original[tag].append(seq)
    masks["sw15_078c"].append((16346*S, 10**15))
    masks["sw15_091a"].append((6432*S,6443230000))
    return starts, trains, masks, original, counts


def clicks(path, tags):
    data = {tag: set() for tag in tags}
    names = {('"'+t+('d' if t == 'sw16_134a' else '')+'"').encode():t for t in tags}
    with path.open("rb") as f:
        next(f)
        for line in f:
            idx, t, key, z = line.split()
            if key in names:
                data[names[key]].add(round(float(t)*S))
    return data


def write(path, rows):
    with path.open("w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def main(root, dest):
    for name, digest in HASHES.items():
        with (root/name).open("rb") as f:
            if file_digest(f,"sha256").hexdigest() != digest:
                sys.exit("Unexpected input "+name)
    starts, c, masks, raw, counts = codas(root/"retag.csv")
    data = clicks(root/"clall.txt", starts)
    reg = {k:list(regular(v,masks[k])) for k,v in data.items()}
    tags = sorted(starts)
    assert len(tags) == 23
    print("Coda prefixes",sum(map(len,c.values())),"regular sequences",sum(map(len,reg.values())),flush=True)
    dest.mkdir(parents=True,exist_ok=True)
    write(dest/"inventory.csv",[dict(tag=k,codas=counts[k],prefixes=len(c[k]),
            unique_marks=len(data[k]),regular_sequences=len(reg[k])) for k in tags])
    a, b = matches(c), matches(reg)
    rows = []
    for x,y in combinations(tags,2):
        pair = x,y
        ca, rb = (estimate(m.get(pair,[])) for m in (a,b))
        listed = None if None in (starts[x],starts[y]) else starts[y]-starts[x]
        status = compare(ca,rb,listed)
        row = dict(A=x,B=y,same_date=int(x[:-1]==y[:-1]),listed_s=listed,status=status)
        for source, est in (("c",ca),("r",rb)):
            for field in ("status","n","total","delta_s","span_s","mad_ms","max_ms","rival","rival_span_s"):
                row[source+"_"+field] = est.get(field)
        rows.append(row)
        if row["same_date"] or status not in ("insufficient","separate_spans","disagree"):
            print(x,y,listed,status,[(e["status"],e["n"],e.get("delta_s"),e.get("span_s"),e.get("rival")) for e in (ca,rb)])
    write(dest/"pairs.csv",rows)
    print("counts",sorted(Counter((z["same_date"],z["status"]) for z in rows).items()))
    rawpair = ("sw15_091a","sw15_091b")
    print("091 uncorrected",estimate(matches({t:raw[t] for t in rawpair}).get(rawpair,[])))


if __name__ == "__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
