"""How often does the rule say yes or no? Studies with real whales of the development stations and the shots of other recordings.

  python3 rule.py many TABLES OUT STUDIES K N       many quick studies: reactions are planted in the click times that were found
  python3 rule.py count MANY                        how often the rule said what in them
  python3 rule.py full TABLES OUT K N               every Nth whale from K on, with the complete search. One line for each and each truth
  python3 rule.py judge FULL                        what the rule says about the lines of full and of "air_gun_pause.py deaf"

No whale here can have reacted to the shots it gets, because they come from another day. A reaction is planted or not.
"""

import collections
import concurrent.futures
import json
import sys

import numpy as np

import air_gun_pause as g

FOUND = 0.35  # share of planted pauses that the complete search finds again
# What the whales do: s by which the next click and all later ones are late, share of shots with a pause, share of the whales that react.
# In the last two they follow a clock of their own instead of the shots. It wanders by a tenth of its pace at every beat.
TRUTH = {
    "nothing": (0.0, 0.0, 1.0, None),
    "4 ms later after every shot": (0.004, 0.0, 1.0, None),
    "8 ms later": (0.008, 0.0, 1.0, None),
    "16 ms later": (0.016, 0.0, 1.0, None),
    "a pause after 1 shot in 50": (0.0, 0.02, 1.0, None),
    "a pause after 1 shot in 25": (0.0, 0.04, 1.0, None),
    "a pause after 1 shot in 12": (0.0, 1 / 12, 1.0, None),
    "one whale in ten pauses after 1 shot in 8": (0.0, 0.125, 0.1, None),
    "a rhythm of their own, 8 to 14 s": (0.03, 0.1, 1.0, (8.0, 14.0)),
    "a rhythm of their own at the pace of the shots": (0.03, 0.1, 1.0, (0.97, 1.03)),
}


def with_shots_of(r, rng):
    """The whale of this recording with the shots of another day."""
    while True:
        s = SHOTS[rng.integers(len(SHOTS))]
        if s["day"] != r["day"]:
            return r | {"shots": s["shots"], "numbers": s["numbers"], "leak": 0.0, "other": s["station"] + s["day"]}


def quick(r, delay, share, rng, clock=None):
    """A reaction in the click times that were found. A pause is found again with the chance FOUND."""
    shots, numbers = np.array(r["shots"]), np.array(r["numbers"])
    arrive = g.arrivals(shots, numbers, rng)
    if clock:
        pace = rng.uniform(*clock) * (1 if clock[0] > 2 else np.median(np.diff(shots) / np.diff(numbers)))
        arrive = np.cumsum(pace * np.maximum(1 + 0.1 * rng.standard_normal(120), 0.3)) - pace * rng.random()
    return r | {"pieces": [{"tc": g.late(tc, arrive, delay)[g.silent(tc, arrive, share * FOUND, rng)]} for tc in g.trains(r)]}


def study(job):
    name, seed = job
    delay, share, some, clock = TRUTH[name]
    rng = np.random.default_rng([g.a.SEED, seed, g.number(name)])
    rows = []
    for whale in WHALES:  # once as a whale that heard the shots, once as a deaf one with other shots
        r = with_shots_of(whale, rng)
        if rng.random() < some:
            r = quick(r, delay, share, rng, clock)
        out = [[g.score(r)]] + [[g.score(quick(r, d, p, rng)) for _ in range(g.TIMES)] for d, p in g.REACTIONS[1:]]
        rows.append({"days": [r["station"] + r["day"]], "scores": out})
        r = with_shots_of(whale, rng)
        out = [[g.score(quick(r, d, p, rng) if d or p else r)] for d, p in g.REACTIONS]
        rows.append({"days": [r["other"], r["station"] + r["day"]], "scores": out})
    said = []
    return name, g.verdict(rows, said.append), said


def full(job):
    name, r = job
    delay, share, *_ = TRUTH[name]
    r = with_shots_of(r, np.random.default_rng([g.a.SEED, g.number(r["file"])]))
    return {"truth": name} | g.heard(g.plant(r, delay, share, 99) if delay or share else r)


def load(folder):
    global WHALES, SHOTS
    rows = [r for r in g.lines(folder) if "short" not in r]
    SHOTS = [{k: r[k] for k in ("station", "day", "shots", "numbers")} for r in rows if g.has_shots(r)]
    WHALES = [r for r in rows if sum(len(tc) for tc in g.trains(r)) > 100]
    return rows


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "many" and len(rest) == 5:
        load(rest[0])
        jobs = [(n, k) for n in TRUTH for k in range(int(rest[2]))][int(rest[3]) :: int(rest[4])]
        with open(rest[1], "a") as f, concurrent.futures.ProcessPoolExecutor(4, initializer=load, initargs=(rest[0],)) as pool:
            f.writelines(json.dumps({"does": name, "text": text} | v) + "\n" for name, v, text in pool.map(study, jobs))
    elif step == "count" and len(rest) == 1:
        said = collections.defaultdict(collections.Counter)
        for r in g.lines(rest[0]):
            for q in ("delay", "pause", "verdict") if "does" in r else ():
                said[r["does"]][q, r[q].split(",")[0]] += 1
        for name in filter(said.get, TRUTH):
            n = sum(said[name].values()) / 3
            print(f"{name} ({n:.0f} studies): " + ", ".join(f"{q} {v} {c / n:.1%}" for (q, v), c in sorted(said[name].items())))
    elif step == "full" and len(rest) == 4:
        rows = load(rest[0])
        jobs = [(f"{n} {r['file']}", (n, r)) for r in rows if g.takes_part(r) for n in ("nothing", "8 ms later", "a pause after 1 shot in 25")]
        g.each(full, jobs[int(rest[2]) :: int(rest[3])], rest[1])
    elif step == "judge" and len(rest) == 1:
        rows = list(g.lines(rest[0]))
        for name in dict.fromkeys(r["truth"] for r in rows if "truth" in r):
            print(f"\nWhat the whales do: {name}")
            g.verdict([r for r in rows if r.get("truth", name) == name and r["leak"] <= g.LEAK])
    else:
        sys.exit(__doc__)
