"""What people hear. The rule is in plan.md, public before anybody had listened

    python3 count.py ANSWERS...     the texts that the pages give at the end, one file for each
    python3 count.py try            how often made-up listeners get which verdict

Needs numpy and scipy"""

import base64
import collections
import csv
import pathlib
import re
import sys

import numpy as np
from scipy import stats

HERE = pathlib.Path(__file__).resolve().parent
HEAD = re.compile(r"by ear, set (\d+), (\S+), listener (\w+), name: (.*), knows the sound: (.+)")
KINDS, WORDS, EXPERT, FEWEST = ("both", "between", "none", "empty"), {"buzz", "no buzz", "cannot tell"}, "works with it", 5
with open(HERE / "sets.csv") as f:
    SOUNDS = {(int(r["set"]), int(r["sound"])): r for r in csv.DictReader(f)}


def read(path):
    head, letters = pathlib.Path(path).read_text().strip().split("\n", 1)
    n, when, code, name, knows = HEAD.fullmatch(head.strip()).groups()
    rows = [r.split(",") for r in base64.b64decode(letters).decode().splitlines()[1:]]
    assert sorted(int(r[0]) for r in rows) == list(range(1, 31)), f"{path}: not the 30 sounds of a set"
    assert {w for r in rows for w in r[1:3]} <= WORDS | {""} and all(r[1] for r in rows), f"{path}: an answer that the page does not know"
    return dict(set=int(n), when=when, who={code} | ({name.strip().lower()} - {"none given"}), name=name, knows=knows, ear={int(r[0]): r[1] for r in rows}, picture={int(r[0]): r[2] for r in rows if r[2]})


def said(x, kind, word="buzz", how="ear", paired=False):
    """In how many sounds of this kind the answer was this word, and how many were judged"""
    k = [w for n, w in x[how].items() if SOUNDS[x["set"], n]["kind"] == kind and (SOUNDS[x["set"], n]["pair"] or not paired)]
    return k.count(word), len(k)


def spread(groups):
    """Variance of the mean over groups of answers, each group one person or one sound"""
    means = [np.mean(g) for g in groups]
    return np.var(means, ddof=1) / len(means), len(means)


def share(people, word):
    """The share of the sounds that both models call a buzz in which people say this word, and between which numbers it lies with 95%. People differ and sounds differ, both count: rather too wide than too narrow"""
    by_person, by_sound = [], collections.defaultdict(list)
    for x in people:
        mine = {n: w == word for n, w in x["ear"].items() if SOUNDS[x["set"], n]["kind"] == "both"}
        by_person.append(list(mine.values()))
        for n, yes in mine.items():
            by_sound[x["set"], n].append(yes)
    (a, many), (b, sounds) = spread(by_person), spread(by_sound.values())
    m, half = np.mean([np.mean(g) for g in by_person]), stats.t.ppf(.975, many - 1) * (a + b) ** .5
    return m, max(m - half, 0), min(m + half, 1), sounds


def score(people):
    """One set of each person"""
    buzz, none = share(people, "buzz"), share(people, "no buzz")
    more = [np.divide(*said(x, "both", paired=True)) - np.divide(*said(x, "none")) for x in people]
    half = stats.t.ppf(.975, len(more) - 1) * np.std(more, ddof=1) / len(more) ** .5
    more = np.mean(more), np.mean(more) - half, np.mean(more) + half
    return "STANDS" if buzz[1] > .5 and more[1] > 0 else "GOES" if none[1] > .5 else "OPEN", buzz, none, more


def awake(x):
    return said(x, "empty")[0] <= 1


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
    sheets, known, first = sorted((read(p) for p in args), key=lambda x: x["when"]), {}, {}
    for x in sheets:  # one person: the same browser or the same name
        x["person"] = next((known[k] for k in x["who"] if k in known), len(known))
        known |= dict.fromkeys(x["who"], x["person"])
    given = {}
    for x in sheets:  # handed in again, now with the pictures
        same = given.setdefault((x["person"], x["set"], str(sorted(x["ear"].items()))), x)
        same["picture"] = same["picture"] or x["picture"]
    print("listener, set, knows the sound: called a buzz by ear, " + ", ".join(KINDS) + " | with the picture")
    for x in given.values():
        note = "not the first set of this person, does not count" if first.setdefault(x["person"], x) is not x else "" if awake(x) else "a buzz in more than one empty moment, does not count"
        tell = lambda how: ", ".join("{} of {}".format(*said(x, k, how=how)) for k in KINDS)
        print(f"{x['name']}, {x['set']}, {x['knows']}: {tell('ear')}" + (f" | {tell('picture')}" if x["picture"] else "") + (f" | {note}" if note else ""))
    people = [x for x in first.values() if awake(x)]
    for name, k in (("Everybody", people), ("Who works with the sound", [x for x in people if x["knows"] == EXPERT])):
        if len(k) < FEWEST:
            print(f"{name}: {len(k)}, too few")
            continue
        word, buzz, none, more = score(k)
        print(f"{name}, {len(k)} people on {buzz[3]} sounds that both models call a buzz: a buzz in {buzz[0]:.0%} ({buzz[1]:.0%} to {buzz[2]:.0%}), no buzz in {none[0]:.0%} ({none[1]:.0%} to {none[2]:.0%}). "
              f"Against the pairs {100 * more[0]:+.0f} points ({100 * more[1]:+.0f} to {100 * more[2]:+.0f})" + (f'. The word "likely": {word}' if name != "Everybody" else ""))
    heard = collections.defaultdict(list)
    for x in people:
        for n, w in x["ear"].items():
            heard[x["set"], n].append(w)
    pairs = [(a, b) for w in heard.values() for i, a in enumerate(w) for b in w[i + 1:]]
    if pairs:
        print(f"Two people on the same sound: the same answer in {sum(a == b for a, b in pairs)} of {len(pairs)}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
