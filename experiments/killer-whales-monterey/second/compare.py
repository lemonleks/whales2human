"""Our score and the second program on the same 26 made-up worlds.

python3 second/compare.py TABLE   TABLE as in worlds.py. Prints compare.txt
"""

import pathlib
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import second
import silence
import worlds

WORLDS = [  # name and number of encounters
    ("nothing", 200),
    ("nothing", 60),
    ("silent", 200),
    ("silent for one hour", 200),
    ("half as active", 200),
    ("silent from 45 min before the first call", 120),
    ("calls after 10 silent minutes, clicking before", 200),
    ("weeks with few whales", 200),
    ("a day with whales turns quiet", 120),
    ("half the encounters 6 dB louder", 200),
    ("clicks hide half of the calls", 200),
    ("five calls each, clicks hide half of them", 300),
    ("humpback whales sing for days and hide a fifth of the clicks", 200),
    ("silent for one hour, humpback whales sing for days", 200),
    ("something hides a sixth of the clicks, real and laid", 200),
    ("all encounters on 60 following days", 60),
    ("all encounters on 60 following days, half as active", 60),
    ("alone, whales there", 50),
    ("alone, the sperm whales are about to stop", 50),
    ("alone, the sperm whales were about to stop an hour before", 50),
    ("alone, calls 30 minutes after the last click", 50),
    ("alone, whales there, always 2.5 dB louder", 50),
    ("alone, whales there, half of them silent for an hour", 50),
    ("alone, whales there, a fifth of them silent for an hour", 50),
    ("alone, silent for 5 minutes", 50),
    ("alone, whales there, clicks hide a fifth of the calls", 50),
]


def world(record, n):
    """World n, with laid whales that are often missed, whales of any loudness, humpback whales near the limit for hours, and 30 days without a recording."""
    name, k = WORLDS[n]
    rng = np.random.default_rng([99, n, k])
    z = worlds.world(record, rng, k, **worlds.worlds(record)[name])
    z["level"] = np.rint(rng.normal(-880, 80, record.n)).astype(np.int16)
    often = np.repeat(rng.choice([0, 0.08, 0.1, 0.12], record.n // 300 + 1), 300)[: record.n]
    z["song"] = np.maximum(z["song"], rng.binomial(silence.TICK, often))
    for d in rng.integers(0, record.n // 1440, 30):
        z["whale"][d * 1440 : (d + 1) * 1440] = -1
    return z


def same(a, b):
    """Our result against that of the second program."""
    if a is None or not b["encounters"]:
        return a is None and not b["encounters"]
    exact = (a["encounters"], a["moves"], [int(t) for t in a["when"]]) == (b["encounters"], b["moves"], b["t"])
    ours = [a["ratio"], a["low"], a["high"], a["p"], a["moved"], a["spread"], *a["heard"]]
    return exact and np.allclose(ours, [b["ratio"], *b["interval"], b["p"], b["moved"], max(1, b["spread"] or 1), *b["heard"]], rtol=0, atol=1e-9)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    record, good = worlds.Record(sys.argv[1]), 0
    for n, (name, k) in enumerate(WORLDS):
        z = world(record, n)
        with tempfile.TemporaryDirectory() as d:
            np.savez(f"{d}/world.npz", **z)
            theirs = second.verdict(pathlib.Path(d) / "world.npz")
        ours = silence.verdict(silence.Minutes(z), say=lambda x: None)
        for number, q in zip("12", silence.QUESTIONS):
            a, b = ours[q], theirs[number]
            said = silence.answer(a).split(",")[0]
            fits = same(a, b) and said == b["answer"]
            good += fits
            print(
                f"{name}, {k} encounters, {q}: {said} / {b['answer']}, {a['encounters'] if a else 0} / {b['encounters']} count: {'the same' if fits else 'DIFFERENT'}",
                flush=True,
            )
    print(f"{good} of {2 * len(WORLDS)} the same")
