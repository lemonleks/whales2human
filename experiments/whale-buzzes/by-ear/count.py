"""What people hear. The rule is in plan.md, public before anybody had listened

    python3 count.py ANSWERS...     the texts that the pages give at the end, one file for each
    python3 count.py try            how often made-up listeners get which verdict

Needs numpy"""

import collections
import csv
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
HEAD = re.compile(r"by ear, set (\d+), (\S+), name: (.*), knows the sound: (.+)")
KINDS, EXPERT = ("both", "between", "none", "empty"), "works with it"
FEWEST, DRAWS = 3, 2000  # listeners and different sets
with open(HERE / "sets.csv") as f:
    SOUNDS = {(int(r["set"]), int(r["sound"])): r for r in csv.DictReader(f)}


def read(path):
    head, _, *rows = pathlib.Path(path).read_text().strip().splitlines()
    n, when, name, knows = HEAD.fullmatch(head.strip()).groups()
    rows = [r.split(",") for r in rows]
    assert sorted(int(r[0]) for r in rows) == list(range(1, 31)), f"{path}: not the 30 sounds of a set"
    return dict(set=int(n), when=when, name=name, knows=knows, ear={int(r[0]): r[1] for r in rows}, picture={int(r[0]): r[2] for r in rows if r[2]})


def called(listener, kind, how="ear"):
    """Sounds of this kind that were judged, and those called a buzz"""
    k = [w for n, w in listener[how].items() if SOUNDS[listener["set"], n]["kind"] == kind]
    return k.count("buzz"), len(k)


def score(listeners):
    """Share of the sounds that both models call a buzz in which people hear one, and how much more often than in their pairs, with 95% from draws of whole dates"""
    day = lambda r: r["buzz"].split("_")[1][:8]
    sums = collections.defaultdict(lambda: np.zeros(6))  # date -> buzz and all: both, both in pairs, none in pairs
    for x in listeners:
        for n, word in x["ear"].items():
            r = SOUNDS[x["set"], n]
            for i, belongs in enumerate((r["kind"] == "both", r["kind"] == "both" and r["pair"], r["kind"] == "none")):
                if belongs:
                    sums[day(r)][2 * i:2 * i + 2] += word == "buzz", 1
    s = np.array(list(sums.values()))
    drawn = np.random.default_rng(4066).multinomial(len(s), np.ones(len(s)) / len(s), DRAWS) @ s
    drawn = drawn[(drawn[:, [1, 3, 5]] > 0).all(1)]
    shares = lambda t: np.stack([t[..., 0] / t[..., 1], t[..., 2] / t[..., 3] - t[..., 4] / t[..., 5]], -1)
    (a, b), (low, high) = shares(s.sum(0)), np.percentile(shares(drawn), (2.5, 97.5), axis=0)
    if len({x["name"] + x["when"] for x in listeners}) < FEWEST or len({x["set"] for x in listeners}) < FEWEST:
        word = "TOO FEW"
    elif low[0] > 0.5 and low[1] > 0:
        word = "HOLDS"
    elif high[0] < 0.5 or high[1] < 0:
        word = "DOES NOT HOLD"
    else:
        word = "OPEN"
    return word, (a, low[0], high[0]), (b, low[1], high[1])


def awake(listener):
    return called(listener, "empty")[0] <= 1


def trial(rng, many, chance, sets=10):
    """Listeners who call each kind a buzz with these chances. The first ones each have a set of their own"""
    return [dict(set=i % sets + 1, when=str(i), name="", knows="", picture={}, ear={n: "buzz" if rng.random() < chance[KINDS.index(SOUNDS[i % sets + 1, n]["kind"])] else "no buzz" for n in range(1, 31)}) for i in range(many)]


def main(args):
    if args == ["try"]:
        rng = np.random.default_rng(1)
        print("chance to call a buzz: both, between, none, empty | listeners: HOLDS, OPEN, DOES NOT HOLD, of 100 tries")
        for chance in ((.71, .4, .15, .02), (.6, .3, .15, .02), (.5, .3, .15, .02), (.35, .2, .1, .02), (.6, .6, .6, .02)):
            row = []
            for many in (3, 5, 10, 20):
                got = collections.Counter(score(trial(rng, many, chance))[0] for _ in range(100))
                row.append(f"{many}: {got['HOLDS']}, {got['OPEN']}, {got['DOES NOT HOLD']}")
            print(chance, "|", " | ".join(row))
        return
    listeners = [read(p) for p in args]
    print("listener, set, knows the sound: called a buzz by ear, " + ", ".join(KINDS) + " | with the picture")
    for x in listeners:
        print(f"{x['name']}, {x['set']}, {x['knows']}: " + ", ".join("{} of {}".format(*called(x, k)) for k in KINDS) + (" | " + ", ".join("{} of {}".format(*called(x, k, "picture")) for k in KINDS) if x["picture"] else "")
              + ("" if awake(x) else " | NOT COUNTED, a buzz in more than one empty moment"))
    good = [x for x in listeners if awake(x)]
    experts = [x for x in good if x["knows"] == EXPERT]
    for name, k in (("Everybody", good), ("Who works with the sound", experts)):
        if k:
            word, a, b = score(k)
            print(f"{name}, {len(k)} times a set: a buzz in {a[0]:.0%} ({a[1]:.0%} to {a[2]:.0%}) of the sounds that both models call one, in the pairs {100 * b[0]:+.0f} points ({100 * b[1]:+.0f} to {100 * b[2]:+.0f}) against those that both call none. {word}")
    twice = collections.defaultdict(list)
    for x in good:
        for n, w in x["ear"].items():
            twice[x["set"], n].append(w)
    pairs = [(a, b) for w in twice.values() for i, a in enumerate(w) for b in w[i + 1:]]
    if pairs:
        print(f"Two people on the same sound: the same answer in {sum(a == b for a, b in pairs)} of {len(pairs)}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
