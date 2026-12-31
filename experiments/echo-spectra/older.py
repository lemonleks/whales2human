"""Select pre-existing T-5195 edges on dates disjoint from T-5195, without accessing waveforms."""
import csv
import hashlib
from datetime import datetime, timezone
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
import sys

EXP = Path("experiments")
GULF = EXP / "group-turns"


def read(path, pin):
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(path)
    with path.open(encoding="utf8", newline="") as source:
        return list(csv.DictReader(source))


def eligible(r, h):
    v = D(r["way"])
    l, u = D(r["ms"]) - 30*v, D(r["ms"]) + 30*v
    return v >= D(".3") and l > 3 and (u+3)*1450 < 2000*h and u-3 > l+3 and (
        2*h*((u-3)/(l+3)).ln() > D(120*1450)/1448)


def gap(r, t):
    return D(r["ms"]) + D(r["way"])*(t-int(r["at"]))


def independent_dates(new, known):
    # Sort by UTC start and merge closed intervals of touched calendar dates.
    components = []
    through = -1
    for r in sorted(new + known, key=lambda row: D(row["clock"])):
        clock = D(r["clock"])
        if "s9" in r["deployment"]:
            assert clock + 4320 < datetime(2020, 4, 2, tzinfo=timezone.utc).timestamp()
        if (clock - 4080)//86400 > through:
            components.append([])
        components[-1].append(r)
        through = int((clock + 4320)//86400)
    reserved = {r["call"] for r in new}
    assert len(reserved) == len(new)
    assert not reserved.intersection(r["call"] for r in known)
    return [r for rows in components if not any(x["call"] in reserved for x in rows) for r in rows]


def all_windows():
    depth = {r["deployment"]: int(r["depth_m"]) for r in read(
        EXP / "gulf-fast-start/deployments.csv", "3546563e0e06c66ff98c9a58d9aa6fba84fdd5a55991693ec6ebc30bc90cbedb")}
    depth["dep01_s6"] = 685
    new = read(GULF / "new/encounters.csv", "2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58")
    known = read(GULF / "known/encounters.csv", "f83497f2de8ebe8ef2c362d2660df09523bc133599b03c1ab36539629584cbed")
    pieces = read(GULF / "known/pieces.csv", "372b7e8d91c32ec4e98d681df778a3c17b52fed0e1d1f1b623d0cdf7a2277285")
    objects = read(EXP / "gulf-fast-start/recordings.csv", "4616871ae55c77f954e9f2d076b41762d03f16b6c6cc94c7ff51c901759ba775")
    assert len(new) == 73 and len(known) == 87 and not any(r["holes"] for r in new+known)
    meta = independent_dates(new, known)
    assert len(meta) == 69
    inventory = {(x["deployment"], x["start"]) for x in objects}
    assert len(inventory) == len(objects)
    assert all((r["deployment"],r["call"].split("@")[0]) in inventory for r in meta)
    result = []
    through, group, total, marked = -1, -1, 0, 0
    for r in sorted(meta, key=lambda x: D(x["clock"])):
        clock, dep = D(r["clock"]), r["deployment"]
        if "s9" in dep:
            assert clock + 4320 < datetime(2020, 4, 2, tzinfo=timezone.utc).timestamp()
        if (clock - 4080)//86400 > through:
            group += 1
        through = int((clock + 4320)//86400)
        fits = [(k,p) for k,p in enumerate(pieces, 1) if p["encounter"] == r["encounter"]
                and 360 < int(p["at"]) <= 1080 and eligible(p, depth[dep]-10)]
        found = False
        for (i,a),(j,b) in combinations(fits, 2):
            t, u = int(a["at"]), int(b["at"])
            l, h = max(360, t-30, u-30), min(1080, t+30, u+30)
            if h-l < 30:
                continue
            diffs = [gap(a,x)-gap(b,x) for x in (l,h)]
            if not (min(diffs)>28 or max(diffs)<-28):
                continue
            found = True
            total += 1
            # Require one hourly file with three seconds' context at both ends.
            for obj in objects:
                if obj["deployment"] != dep:
                    continue
                # T-2886 has one row per whole archived object, not per call.
                if not obj["md5"] or len(obj["sha256"]) != 64:
                    continue
                stamp = obj["file"][-21:-6]
                assert stamp == obj["start"]
                epoch = int(datetime.strptime(stamp, "%Y%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp())
                if clock + l - 3 >= epoch and clock + h + 3 <= epoch + 3600:
                    lo, hi = (a,b) if max(diffs)<0 else (b,a)
                    quality = min(D(a["score"]),D(b["score"]))
                    rank = -quality, l-h, -D(a["score"])-D(b["score"]), int(r["encounter"]), i, j
                    item = dict(encounter=int(r["encounter"]), date=datetime.fromtimestamp(float(clock),timezone.utc).date(),
                                origin=clock-epoch, start=l, end=h, min_score=quality,
                                a=lo["at"], ya=lo["ms"], va=lo["way"], b=hi["at"], yb=hi["ms"], vb=hi["way"],
                                file=obj["file"], bytes=obj["bytes"], md5=obj["md5"], sha256=obj["sha256"])
                    result.append((rank,group,item))
                    break
        marked += found
    assert (group+1,total,marked)==(57,318,21)
    return sorted(result)


def selected():
    taken = set()
    for rank,group,item in all_windows():
        if group not in taken:
            yield item
            taken.add(group)
        if len(taken)==12:
            break


if __name__ == "__main__":
    data = list(selected())
    writer = csv.DictWriter(sys.stdout, list(data[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
