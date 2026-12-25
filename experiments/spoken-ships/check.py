"""Second count, written without spoken.py: plain dictionaries of dates, from the text of plan.md.
Also: do the two sources agree on the voyages that both hold? python -I check.py COML ATLAS"""
import csv
import datetime as dt
import glob
import json
import re
import sys

HUNT = {"Sperm", "Right", "Bowhead", "Humpback", "Gray", "Whale"}


def table(name):
    with open(f"{sys.argv[1]}/coml_{name}_download_20180104.txt", encoding="utf-8", errors="replace") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def day(r):
    try:
        return r["VoyageID"], dt.date(int(r["Year"]), int(r["Month"]), int(r["Day"]))
    except ValueError:
        return None


def coml():
    sea, talk, ship, whale, fin, seen = set(), set(), set(), set(), set(), set()
    for r in table("locations"):
        k = day(r)
        if k and k not in seen:  # first row of a date
            seen.add(k)
            if r["Location"].startswith("AtSea"):
                sea.add(k)
    for r in table("spoken"):
        k, c = day(r), r["Commentx"].lower()
        ship.add(k)
        told = any(r[x].strip() not in ("", "NA") for x in ("MonthsSpo", "SpermSpo", "WhaleSpo", "Unspecified"))
        words = re.search(r"\bgam|\bspoke|on board|aboard|captain|capt\.|report|letters|\bclean\b|no oil|nothing|no thing|no whales|no new|seen no", c)
        if told or words:
            talk.add(k)
    for r in table("whales"):
        if r["Enc"] != "Dead":
            if r["Species"] in HUNT:
                whale.add(day(r))
            if r["Species"] in ("Finback", "Blue"):
                fin.add(day(r))
    return sea, talk, ship, whale, fin


def atlas():
    sea, talk, ship, whale, fin = set(), set(), set(), set(), set()
    for p in glob.glob(f"{sys.argv[2]}/voyages/*.json"):
        v = json.load(open(p, encoding="utf-8"))
        for x in v["days"]:
            k, text = (v["id"], dt.date.fromisoformat(x["date"])), (x.get("entry") or "").lower()
            if text and x.get("where") in ("at sea", "near land") and not {"missing", "covered_by", "through"} & set(x):
                sea.add(k)
            met = [m for m in x.get("moments", []) if m["kind"] == "ship"]
            if met:
                ship.add(k)
                if any(m.get("months_out") is not None for m in met) or re.search(r"\bspo[ck]k?e|\bgam|\bmonths? out|\breport|(came|went) on ?board", text):
                    talk.add(k)
            for e in x["events"]:
                (fin if e["species"] in ("finback", "blue") else whale if e["species"] in (None, "sperm", "right", "bowhead", "humpback", "gray") else set()).add(k)
    return sea, talk, ship, whale, fin


def gain(sets, name, only=None):
    sea, talk, ship, whale, fin = sets
    n = a = b = fa = fb = 0
    for v, d in talk:
        if only and v not in only:
            continue
        near = [(v, d + dt.timedelta(i)) for i in range(-3, 4)]
        if all(k in sea for k in near):
            n += 1
            b += sum(k in whale for k in near[:3])
            a += sum(k in whale for k in near[4:])
            fb += sum(k in fin for k in near[:3])
            fa += sum(k in fin for k in near[4:])
    print(f"{name}: talks {n}, whale days before {b}, after {a}, gain {2 * (a - b) / (a + b):+.4f}; finbacks {fb}, {fa}")


A, B = coml(), atlas()
va, vb = {k[0] for k in A[0]}, {k[0] for k in B[0]}
gain(A, "first set")
gain(B, "second set", vb - va)

both = va & vb
common = {k for k in A[0] & B[0] if k[0] in both}
print(f"\nvoyages in both sources {len({k[0] for k in common})}, days at sea in both {len(common)}")
for i, name in ((2, "another ship"), (1, "talk"), (3, "hunted whales"), (4, "finbacks")):
    x, y = A[i] & common, B[i] & common
    print(f"  {name:14s} first {len(x):5d}  second {len(y):5d}  same day in both {len(x & y):5d}")
    one = dt.timedelta(1)
    y1 = {(v, d + one) for v, d in y}
    y2 = {(v, d - one) for v, d in y}
    print(f"  {'':14s} second moved a day later {len(x & y1)}, a day earlier {len(x & y2)}")
