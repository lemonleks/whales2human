"""What people hear. The rule is in plan.md, public before anybody had listened

    python3 count.py KEY ANSWERS...     KEY: key.pem, which opens the answers and is published with the count. ANSWERS: the texts that the pages give at the end, one file for each,
                                        named by who sent it, the account on GitHub or the mail address: SENDER.txt, a second one SENDER--2.txt
    python3 count.py try                how often made-up listeners get which verdict

Needs numpy, scipy and the program openssl"""

import base64
import collections
import csv
import pathlib
import re
import subprocess
import sys

import numpy as np
from scipy import stats

HERE = pathlib.Path(__file__).resolve().parent
HEAD = re.compile(r"by ear, set (\d+), (\S+), listener (\w+), name: (.*), knows the sound: ([^,]+)(?:, tried out: (yes|no))?(?:, looked: (.+))?")
KINDS, WORDS, EXPERT, FEWEST = ("both", "between", "none", "empty"), {"b": "buzz", "n": "no buzz", "c": "cannot tell", "": ""}, "works with it", 5
with open(HERE / "sets.csv") as f:
    SOUNDS = {(int(r["set"]), int(r["sound"])): r for r in csv.DictReader(f)}


def opened(key, letters):
    done = subprocess.run(["openssl", "pkeyutl", "-decrypt", "-inkey", key, "-pkeyopt", "rsa_padding_mode:oaep", "-pkeyopt", "rsa_oaep_md:sha256"], input=base64.b64decode(letters), capture_output=True, check=True)
    return done.stdout.decode()


def read(key, path):
    head, letters = pathlib.Path(path).read_text().strip().split("\n", 1)
    n, when, code, name, knows, tried, looked = HEAD.fullmatch(head.strip()).groups()
    rows = [r.split(",") for r in opened(key, letters).splitlines()]
    assert sorted(int(r[0]) for r in rows) == list(range(1, 31)), f"{path}: not the 30 sounds of a set"
    assert {w for r in rows for w in r[1:3]} <= set(WORDS) and all(r[1] for r in rows), f"{path}: an answer that the page does not know"
    return dict(set=int(n), when=when, browser=code, who={"from " + pathlib.Path(path).stem.split("--")[0].lower()} | ({"named " + name.strip().lower()} - {"named none given"}), name=name, knows=knows, tried=tried or "no", looked=looked or "not asked", ear={int(r[0]): WORDS[r[1]] for r in rows}, picture={int(r[0]): WORDS[r[2]] for r in rows if r[2]})


def said(x, kind, how="ear"):
    """How many sounds of this kind were called a buzz, and how many were judged"""
    k = [w for n, w in x[how].items() if SOUNDS[x["set"], n]["kind"] == kind]
    return k.count("buzz"), len(k)


def ranged(people, values):
    """The mean over people of what `values` says of each of their sounds or pairs, between which numbers it lies with 95%, and how many sounds or pairs these are.
    People differ and sounds differ, both count: rather too wide than too narrow"""
    persons, things = [], collections.defaultdict(list)
    for x in people:
        mine = values(x)
        persons.append(np.mean(list(mine.values())))
        for n, v in mine.items():
            things[x["set"], n].append(v)
    things = [np.mean(v) for v in things.values()]
    half = stats.t.ppf(.975, len(persons) - 1) * (np.var(persons, ddof=1) / len(persons) + np.var(things, ddof=1) / len(things)) ** .5
    return np.mean(persons), np.mean(persons) - half, np.mean(persons) + half, len(things)


def score(people):
    """One set of each person"""
    def word(w):
        return ranged(people, lambda x: {n: a == w for n, a in x["ear"].items() if SOUNDS[x["set"], n]["kind"] == "both"})

    def lift(x):
        """For each pair: 1 if only the one that both models call a buzz is a buzz to this person, -1 if only the other one"""
        out = collections.Counter()
        for n, a in x["ear"].items():
            r = SOUNDS[x["set"], n]
            if r["pair"]:
                out[r["pair"]] += (a == "buzz") * (1 if r["kind"] == "both" else -1)
        return out
    buzz, none, more = word("buzz"), word("no buzz"), ranged(people, lift)
    return "STANDS" if buzz[1] > .5 and more[1] > 0 else "GOES" if none[1] > .5 else "OPEN", buzz, none, more


def awake(x):
    return said(x, "empty")[0] <= 1


def counts(x):
    return awake(x) and x["looked"] != "yes"


def trial(rng, many, both, spread, none=.15):
    """People who get a set by lot. Each calls a buzz what both models do with a chance of their own, around `both`"""
    out = []
    while len(out) < many:
        s, own = rng.integers(1, 11), np.clip(rng.choice((both - spread, both + spread)), .01, .99)
        chance = dict(both=own, between=own / 2, none=none, empty=.02)
        x = dict(set=s, ear={n: "buzz" if rng.random() < chance[SOUNDS[s, n]["kind"]] else "no buzz" for n in range(1, 31)})
        if awake(x):
            out.append(x)
    return out


def main(args):
    if args == ["try"]:
        rng = np.random.default_rng(1)
        print("People call a buzz what both models do with this chance, half of them so much less often and half so much more | people: STANDS, OPEN, GOES in 400 tries")
        for both, spread in ((.7, .1), (.7, .25), (.6, .1), (.5, 0), (.5, .1), (.5, .3), (.3, .1)):
            row = []
            for many in (5, 10, 20):
                got = collections.Counter(score(trial(rng, many, both, spread))[0] for _ in range(400))
                row.append(f"{many}: {got['STANDS']}, {got['OPEN']}, {got['GOES']}")
            print(f"{both}, {spread}", "|", " | ".join(row))
        return
    sheets, known, first = sorted((read(args[0], p) for p in args[1:]), key=lambda x: x["when"]), {}, {}
    for n, x in enumerate(sheets):  # one person: the same sender or the same name, also over a third text that shares one with each
        same = {known[k] for k in x["who"] if k in known}
        known = {k: n if v in same else v for k, v in known.items()} | dict.fromkeys(x["who"], n)
    for x in sheets:
        x["person"] = known[min(x["who"])]
    given = {}
    for x in sheets:  # handed in again, now with the pictures
        same = given.setdefault((x["person"], x["set"], str(sorted(x["ear"].items()))), x)
        same["picture"] = same["picture"] or x["picture"]
    print("listener, set, knows the sound, tried out four before, looked into the table: called a buzz by ear, " + ", ".join(KINDS) + " | with the picture")
    shared = collections.defaultdict(set)
    for x in sheets:
        shared[x["browser"]].add(x["person"])
    for x in given.values():
        note = "not the first set of this person, does not count" if first.setdefault(x["person"], x) is not x else "" if counts(x) else "a buzz in more than one empty moment, or has looked, does not count"
        tell = lambda how: ", ".join("{} of {}".format(*said(x, k, how=how)) for k in KINDS)
        print(f"{x['name']}, {x['set']}, {x['knows']}, {x['tried']}, {x['looked']}: {tell('ear')}" + (f" | {tell('picture')}" if x["picture"] else "") + (f" | {note}" if note else "") + (" | another listener used the same browser" if len(shared[x["browser"]]) > 1 else ""))
    people = [x for x in first.values() if counts(x)]
    for name, k in (("Everybody", people), ("Who works with the sound", [x for x in people if x["knows"] == EXPERT])):
        if len(k) < FEWEST:
            print(f"{name}: {len(k)}, too few")
            continue
        word, buzz, none, more = score(k)
        show = lambda v: f"{v[0]:.0%} ({max(v[1], 0):.0%} to {min(v[2], 1):.0%})"
        print(f"{name}, {len(k)} people on {buzz[3]} sounds that both models call a buzz: a buzz in {show(buzz)}, no buzz in {show(none)}. "
              f"Against the pairs {100 * more[0]:+.0f} points ({100 * more[1]:+.0f} to {100 * more[2]:+.0f})" + (f'. The word "likely": {word}' if name != "Everybody" else ""))
    heard = collections.defaultdict(list)
    for x in people:
        for n, w in x["ear"].items():
            heard[x["set"], n].append(w)
    pairs = [(a, b) for w in heard.values() for i, a in enumerate(w) for b in w[i + 1:]]
    if pairs:
        print(f"Two people on the same sound: the same answer in {sum(a == b for a, b in pairs)} of {len(pairs)}")


if __name__ == "__main__":
    if len(sys.argv) < 3 and sys.argv[1:] != ["try"]:
        sys.exit(__doc__)
    main(sys.argv[1:])
