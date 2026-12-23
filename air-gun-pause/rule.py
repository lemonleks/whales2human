"""How often does the rule say yes or no? Studies with real whales of the development stations and the shots of other recordings.

  python3 rule.py many TABLES OUT STUDIES           many quick studies: reactions are planted in the click times that were found
  python3 rule.py full TABLES OUT K N               every Nth whale from K on, with the complete search. One line for each and each truth
  python3 rule.py judge FULL                        what the rule says about the lines of full and of "air_gun_pause.py deaf"

No whale here can have reacted to the shots it gets, because they come from another day. A reaction is planted or not.
"""

import collections
import concurrent.futures
import json
import pathlib
import sys

import numpy as np

import air_gun_pause as g

FOUND = 0.35  # share of planted pauses that the complete search finds again
# what the whales do: s by which the next click and all later ones are late, share of shots with a pause, share of the whales that react
TRUTH = {
    "no reaction": (0.0, 0.0, 1.0),
    "2 ms": (0.002, 0.0, 1.0),
    "5 ms": (0.005, 0.0, 1.0),
    "8 ms": (0.008, 0.0, 1.0),
    "a pause after 1 shot in 50": (0.0, 0.02, 1.0),
    "a pause after 1 shot in 25": (0.0, 0.04, 1.0),
    "a pause after 1 shot in 15": (0.0, 1 / 15, 1.0),
    "one whale in ten pauses after 1 shot in 5": (0.0, 0.2, 0.1),
}


def with_shots_of(r, rng):
    """The whale of this recording with the shots of another day."""
    while True:
        s = SHOTS[rng.integers(len(SHOTS))]
        if s["day"] != r["day"]:
            return r | {"shots": s["shots"], "numbers": s["numbers"], "leak": 0.0, "other": s["station"] + s["day"]}


def quick(r, delay, share, rng):
    """A reaction in the click times that were found. A pause is found again with the chance FOUND."""
    arrive = g.arrivals(np.array(r["shots"]), np.array(r["numbers"]), rng)
    return r | {"pieces": [{"tc": g.late(tc, arrive, delay)[g.silent(tc, arrive, share * FOUND, rng)]} for tc in g.trains(r)]}


def study(job):
    name, seed = job
    delay, share, some = TRUTH[name]
    rng = np.random.default_rng([g.a.SEED, seed, g.number(name)])
    rows = []
    for n, k in enumerate(rng.permutation(len(WHALES))):
        r = with_shots_of(WHALES[k], rng)
        days = [r["station"] + r["day"]]
        if n % 2:  # one half plays the whales that heard the shots
            if rng.random() < some:
                r = quick(r, delay, share, rng)
            out = [[g.score(r)]] + [[g.score(quick(r, d, p, rng)) for _ in range(g.TIMES)] for d, p in g.REACTIONS[1:]]
        else:  # the other half the deaf ones
            days = [r["other"]] + days
            out = [[g.score(quick(r, d, p, rng) if d or p else r)] for d, p in g.REACTIONS]
        rows.append({"days": days, "scores": out})
    said = []
    return name, g.verdict(rows, said.append), said


def full(job):
    name, r = job
    delay, share, _ = TRUTH[name]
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
    if step == "many" and len(rest) == 3:
        load(rest[0])
        studies = int(rest[2])
        print(f"{len(WHALES)} whales, {len(SHOTS)} recordings with shots, {studies} studies for each truth", flush=True)
        said = collections.defaultdict(collections.Counter)
        with concurrent.futures.ProcessPoolExecutor(initializer=load, initargs=(rest[0],)) as pool, open(rest[1], "a") as f:
            for name, v, text in pool.map(study, [(n, k) for n in TRUTH for k in range(studies)]):
                f.write(json.dumps({"truth": name, "text": text} | v) + "\n")
                for q in ("delay", "pause", "verdict"):
                    said[name][q, v[q].split(",")[0]] += 1
                if sum(said[name].values()) == 3 * studies:
                    print(f"{name}: " + ", ".join(f"{q} {k} {n / studies:.1%}" for (q, k), n in sorted(said[name].items())), flush=True)
    elif step == "full" and len(rest) == 4:
        rows = load(rest[0])
        jobs = [(f"{n} {r['file']}", (n, r)) for r in rows if g.takes_part(r) for n in ("no reaction", "5 ms", "a pause after 1 shot in 25")]
        g.each(full, jobs[int(rest[2]) :: int(rest[3])], rest[1])
    elif step == "judge" and len(rest) == 1:
        rows = list(g.lines(rest[0]))
        for name in dict.fromkeys(r["truth"] for r in rows if "truth" in r):
            print(f"\nWhat the whales do: {name}")
            g.verdict([r for r in rows if r.get("truth", name) == name and r["leak"] <= g.LEAK])
    else:
        sys.exit(__doc__)
