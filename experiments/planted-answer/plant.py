"""Write copies of the main coda tables with a planted answer, or with a sham of the same size.

  python3 -I plant.py D OUT KIND SHARE SEED [--sham]     KIND is time or type (after the score: soon or heard)
  python3 -I plant.py --test                              made-up whales only

D holds S01/sperm-whale-dialogues.csv, S01/DominicaCodas.csv and the retagged table S19A/dswp-2014-2016-retagged-maor-2025.csv.
OUT gets the same three files at the same places. Prints what was changed. The rules are in plan.md.
"""
import bisect
import csv
import io
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

S01, DOM, S19 = "S01/sperm-whale-dialogues.csv", "S01/DominicaCodas.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv"
QUIET, FAR, LOW, HIGH, REST = 4.0, 60.0, 2.0, 4.0, 0.3   # seconds, see plan.md
ICIS = [f"ICI{k}" for k in range(1, 29)]
JITTER = 0.01                                            # a copied rhythm is copied to about 1%


def table(path):
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    bom, text = text.startswith("\ufeff"), text.removeprefix("\ufeff")
    end = "\r\n" if "\r\n" in text else "\n"
    rows = list(csv.reader(io.StringIO(text, newline="")))
    return dict(head=rows[0], rows=[dict(zip(rows[0], r)) for r in rows[1:]], bom=bom, end=end, last=text.endswith("\n"))


def save(t, path):
    out = io.StringIO()
    w = csv.writer(out, lineterminator=t["end"])
    w.writerow(t["head"])
    w.writerows([r[h] for h in t["head"]] for r in t["rows"])
    text = out.getvalue()
    if not t["last"]:
        text = text[:-len(t["end"])]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((("\ufeff" if t["bom"] else "") + text).encode("utf-8"))


def rhythm(r):
    return tuple(round(float(r[k] or 0), 4) for k in ICIS)


def link(a, b):
    """S01 row number -> S19A row number, by the click rhythm inside one tag. The same codas stand in both tables. A row whose rhythm
    differs between the tables is found by its time."""
    at, when = defaultdict(list), defaultdict(list)
    for i, r in enumerate(b):
        at[r["REC"][:6], rhythm(r)].append(i)
        when[r["REC"][:6], round(float(r["TsTo"]), 4)].append(i)
    twin = {j: at[r["REC"][:6], rhythm(r)][0] for j, r in enumerate(a) if len(at[r["REC"][:6], rhythm(r)]) == 1}
    used = set(twin.values())
    for j, r in enumerate(a):
        same = when[r["REC"][:6], round(float(r["TsTo"]), 4)]
        if j not in twin and len(same) == 1 and same[0] not in used:
            twin[j] = same[0]
            used.add(same[0])
    return twin


class Coda:
    __slots__ = ("row", "t", "d", "who", "rec", "moved")

    def __init__(self, row, t, d, who, rec):
        self.row, self.t, self.d, self.who, self.rec, self.moved = row, t, d, who, rec, False


def groups(rows, extra):
    """Codas by recording, in time order. A recording is cut where the other table cuts it, so that no coda changes its recording."""
    found = defaultdict(list)
    for i, r in enumerate(rows):
        c = Coda(i, float(r["TsTo"]), float(r["Duration"]), r["Whale"], (r["REC"], extra.get(i, "")))
        found[c.rec].append(c)
    for v in found.values():
        v.sort(key=lambda c: (c.t, c.row))
    return found


def room(line, c, t):
    """Can coda c start at t? Not on or before the whale's own neighbours, and not before the recording starts."""
    if t < line[0].t:
        return False
    own = [x for x in line if x.who == c.who and x is not c]
    before = [x for x in own if (x.t, x.row) < (c.t, c.row)]
    after = [x for x in own if (x.t, x.row) > (c.t, c.row)]
    return (not before or max(x.t + x.d for x in before) + REST <= t) and (not after or t + c.d + REST <= min(x.t for x in after))


def chances(line, quiet=QUIET):
    """(cue, next coda of another whale) for cues after which every other whale is silent for QUIET seconds and one speaks within FAR."""
    out = []
    for k, a in enumerate(line):
        n = next((b for b in line[k + 1:] if b.who != a.who and b.t > a.t), None)
        if n and quiet < n.t - a.t <= FAR:
            out.append((a, n))
    return out


def plant_time(found, share, rng, quiet=QUIET, low=LOW, high=HIGH):
    """Walk through each recording. After a cue that would stay unanswered, with chance `share`, the next coda of the partner starts
    2 to 4 s after the start of the cue. Returns the moves (coda, seconds) and the number of chances."""
    moves, seen = [], 0
    for rec in sorted(found):
        line, done = found[rec], set()
        while True:
            pair = next(((a, n) for a, n in chances(line, quiet) if id(a) not in done), None)
            if not pair:
                break
            a, n = pair
            done.add(id(a))
            seen += 1
            if n.moved or rng.random() >= share:
                continue
            t = a.t + rng.uniform(low, high)
            if room(line, n, t):
                moves.append((n, n.t - t))
                n.t, n.moved = t, True
                line.sort(key=lambda c: (c.t, c.row))
    return moves, seen


def sham_time(found, moves, rng):
    """The same number of moves by the same seconds in the same recordings, each given to a coda drawn at random."""
    out, lost = [], 0
    for rec, d in moves:
        line = found[rec]
        order = [c for c in line if not c.moved]
        rng.shuffle(order)
        c = next((c for c in order if room(line, c, c.t - d)), None)
        if c is None:                                    # none fits here: another recording of the same tag, then any
            others = [r for r in sorted(found) if len({x.who for x in found[r]}) > 1]
            rng.shuffle(others)
            others.sort(key=lambda r: r[0][:6] != rec[0][:6])
            for r in others:
                order = [c for c in found[r] if not c.moved]
                rng.shuffle(order)
                c = next((c for c in order if room(found[r], c, c.t - d)), None)
                if c:
                    line = found[r]
                    break
        if c is None:
            lost += 1
            continue
        c.t, c.moved = c.t - d, True
        line.sort(key=lambda x: (x.t, x.row))
        out.append((c, d))
    return out, lost


def pairs(line):
    """(cue, next coda of another whale within FAR seconds), whatever lies between."""
    out = []
    for k, a in enumerate(line):
        n = next((b for b in line[k + 1:] if b.who != a.who and b.t > a.t), None)
        if n and n.t - a.t <= FAR:
            out.append((a, n))
    return out


def clean(r):
    """Is the coda written in full? Its gaps are all at least 1 ms, there are as many as its clicks ask for, and they add up to its duration."""
    g = [float(r[k] or 0) for k in ICIS]
    n = int(float(r["nClicks"]))
    return 2 <= n <= 29 and min(g[:n - 1]) >= 0.001 and not any(g[n - 1:]) and abs(sum(g) - float(r["Duration"])) < 0.001


def fits(line, c, d):
    after = [x.t for x in line if x.who == c.who and (x.t, x.row) > (c.t, c.row)]
    return not after or c.t + d + 0.05 <= min(after)


def run(tables, kind, share, seed, sham):
    a, dom, b = tables["a"]["rows"], tables["dom"]["rows"], tables["b"]["rows"]
    twin = link(a, b)
    back = defaultdict(list)
    for j, i in twin.items():
        back[i].append(j)
    found = groups(b, {i: a[j]["REC"] for i, js in back.items() for j in js})
    rng, info = random.Random(f"{kind} {share} {seed}"), {}
    if kind in ("time", "soon"):                         # soon, chosen after the score: 0.3 to 1.5 s after a coda left alone for 1.5 s
        moves, seen = plant_time(found, share, rng) if kind == "time" else plant_time(found, share, rng, 1.5, 0.3, 1.5)
        info = dict(chances=seen, answers=len(moves), codas=len(b), in_company=sum(len(v) for v in found.values() if len({c.who for c in v}) > 1))
        if sham:
            plan = [(c.rec, d) for c, d in moves]
            found = groups(b, {i: a[j]["REC"] for i, js in back.items() for j in js})
            moves, lost = sham_time(found, plan, random.Random(f"sham {kind} {share} {seed}"))
            info |= dict(sham_moves=len(moves), sham_lost=lost)
        info["median_shift"] = round(sorted(d for _, d in moves)[len(moves) // 2], 1) if moves else 0
        for c, d in moves:
            old, b[c.row]["TsTo"] = float(b[c.row]["TsTo"]), repr(round(c.t, 4))
            for j in back[c.row]:                        # the two clocks of a coda stay as far apart as they were
                a[j]["TsTo"] = repr(round(round(c.t, 4) + (float(a[j]["TsTo"]) - old), 4))
    else:
        both = [(x, y, v) for v in (found[k] for k in sorted(found)) for x, y in pairs(v)]
        if kind == "heard":                              # chosen after the score: B starts when A has ended, so that B can have heard it all
            both = [(x, y, v) for x, y, v in both if y.t >= x.t + x.d]
        whole = {i for i, r in enumerate(b) if clean(r) and all(clean(a[j]) for j in back[i])}
        other = [(x, y, v) for x, y, v in both if b[x.row]["guy_coda_type"] != b[y.row]["guy_coda_type"] and {x.row, y.row} <= whole]
        done, copies = set(), []
        for x, y, v in other:
            if y.row not in done and x.row not in done and rng.random() < share and fits(v, y, x.d):
                copies.append((x.row, y.row))
                done |= {x.row, y.row}                   # the source of a copy stays as it is
        info = dict(pairs=len(both), other_type=len(other), answers=len(copies), codas=len(b))
        if sham:
            r2, out, used = random.Random(f"sham {kind} {share} {seed}"), [], set()
            sources = {x for x, _ in copies}
            place = {c.row: v for v in found.values() for c in v}
            coda = {c.row: c for v in found.values() for c in v}
            for x, y in copies:
                order = [c for c in place[y] if c.row in whole and c.row not in used and c.row not in sources and b[c.row]["guy_coda_type"] != b[x]["guy_coda_type"]
                         and fits(place[y], c, coda[x].d)]
                if order:
                    c = r2.choice(order)
                    used.add(c.row)
                    out.append((x, c.row))
            info |= dict(sham_moves=len(out), sham_lost=len(copies) - len(out))
            copies = out
        number = {r["codaNUM2018"]: r for r in dom}
        r3 = random.Random(f"jitter {kind} {share} {seed} {sham}")
        for x, y in copies:
            p, q = b[x], b[y]
            new = [float(p[k] or 0) * (1 + r3.gauss(0, JITTER)) for k in ICIS]
            n, long = p["nClicks"], repr(round(sum(new), 7))
            rows = [q] + [a[j] for j in back[y]]
            for r in rows:
                r.update({k: repr(round(v, 7)) if v else ("0.0" if r is q else "0") for k, v in zip(ICIS, new)}, nClicks=n, Duration=long)
            for k in ("guy_coda_type", "decision_tree_coda_type", "ELKI2", "ELKI2name"):
                q[k] = p[k]
            z, w = number.get(q["codaNUM2018"]), number.get(p["codaNUM2018"])
            if z and w and z is not w:
                z.update({f"ICI{k}": repr(round(new[k - 1], 3)) if new[k - 1] else "0" for k in range(1, 10)}, nClicks=n,
                         Duration=repr(round(sum(new), 3)), CodaType=w["CodaType"])
    for t in (tables["a"], tables["b"]):                 # each recording stays where it is in the file, its codas in time order
        at = defaultdict(list)
        for i, r in enumerate(t["rows"]):
            at[r["REC"]].append(i)
        for i in at.values():
            for k, r in zip(i, sorted((t["rows"][k] for k in i), key=lambda r: float(r["TsTo"]))):
                t["rows"][k] = r
    return info


def test():
    rng = random.Random(1)
    head = ["REC", "nClicks", "Duration", *ICIS, "Whale", "TsTo"]

    def made():
        a, b = [], []
        for rec in range(12):
            for who in "12":
                t = rng.uniform(0, 9)
                for _ in range(40):
                    k = rng.choice((3, 4))
                    ici = [round(rng.uniform(.1, .4), 5) for _ in range(k)] + [0] * (28 - k)
                    r = dict(REC=f"sw00{rec % 3}a001_{rec}", nClicks=str(k + 1), Duration=repr(round(sum(ici), 5)), Whale=who, TsTo=repr(round(t, 4)),
                             **{h: repr(v) for h, v in zip(ICIS, ici)})
                    a.append(r)
                    b.append(r | dict(guy_coda_type=f"T{k}", decision_tree_coda_type=f"T{k}", ELKI2="", ELKI2name="", codaNUM2018=str(len(b))))
                    t += rng.uniform(4, 25)
        a.sort(key=lambda r: (r["REC"], float(r["TsTo"])))
        b.sort(key=lambda r: (r["REC"], float(r["TsTo"])))
        return dict(a=dict(rows=a, head=head), b=dict(rows=b), dom=dict(rows=[]))

    def near(rows):
        """Share of codas whose first coda by the other whale starts 2 to 4 s later."""
        by, n = defaultdict(list), 0
        for r in rows:
            by[r["REC"]].append((float(r["TsTo"]), r["Whale"]))
        for v in by.values():
            for t, w in v:
                m = min((u - t for u, x in v if x != w and u > t), default=99)
                n += LOW <= m <= HIGH
        return n / len(rows)

    before = json.dumps(made()["a"]["rows"])
    rng.seed(1)
    for kind in ("time", "type"):
        for share in (0.05, 0.1, 0.3, 1.0):
            for sham in (False, True):
                rng.seed(1)
                t = made()
                assert json.dumps(t["a"]["rows"]) == before
                old, kinds = near(t["b"]["rows"]), sum(r["guy_coda_type"] == "T3" for r in t["b"]["rows"])
                whales = sorted((r["REC"], r["Whale"]) for r in t["b"]["rows"])
                info = run(t, kind, share, 7, sham)
                b = t["b"]["rows"]
                assert whales == sorted((r["REC"], r["Whale"]) for r in b)
                assert sorted((r["REC"], r["TsTo"], r["Duration"], r["Whale"]) for r in b) == sorted((r["REC"], r["TsTo"], r["Duration"], r["Whale"]) for r in t["a"]["rows"])
                by = defaultdict(list)
                for r in b:
                    by[r["REC"], r["Whale"]].append((float(r["TsTo"]), float(r["Duration"])))
                assert all(p[0] + p[1] <= q[0] for v in by.values() for p, q in zip(sorted(v), sorted(v)[1:])), "a whale talks over itself"
                same = sum(b[y]["guy_coda_type"] == b[x]["guy_coda_type"] for x, y in following(b))
                print(kind, share, "sham" if sham else "plant", info, "2 to 4 s: %.3f -> %.3f" % (old, near(b)), "same type", same)
    print("ok")


def following(rows):
    for i, r in enumerate(rows):
        for j in range(i + 1, len(rows)):
            if rows[j]["REC"] != r["REC"]:
                break
            if rows[j]["Whale"] != r["Whale"]:
                yield i, j
                break


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        sys.exit(test())
    d, out, kind, share, seed = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], float(sys.argv[4]), int(sys.argv[5])
    tables = dict(a=table(d / S01), dom=table(d / DOM), b=table(d / S19))
    info = run(tables, kind, share, seed, "--sham" in sys.argv)
    for k, f in (("a", S01), ("dom", DOM), ("b", S19)):
        save(tables[k], out / f)
    print(json.dumps(dict(kind=kind, share=share, seed=seed, sham="--sham" in sys.argv, **info)))
