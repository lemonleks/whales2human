"""Our score and the second program on the same 24 made-up worlds, each with 30 days taken out.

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

NAMES = [
    "nothing",
    "silent",
    "silent for one hour",
    "half as active",
    "silent from 45 min before the first call",
    "calls after 10 silent minutes, clicking before",
    "alone, whales there, a fifth of them silent for an hour",
    "half the encounters 6 dB louder",
    "alone, whales there, always 2.5 dB louder",
    "clicks hide half of the calls",
    "a day with whales turns quiet",
    "weeks with few whales",
]


def world(record, n, k):
    rng = np.random.default_rng([99, n, k])
    z = worlds.world(record, rng, k, **worlds.worlds(record)[NAMES[n]])
    z["laid"] = (rng.random(record.n) < 0.5).astype(np.int8)
    for d in rng.integers(0, record.n // 1440, 30):
        z["whale"][d * 1440 : (d + 1) * 1440] = -1
    return z


def same(a, b):
    """Our result against that of the second program."""
    if a is None or not b["encounters"]:
        return a is None and not b["encounters"]
    exact = (a["encounters"], a["visits"], a["moves"], [int(t) for t in a["when"]]) == (b["encounters"], b["visits"], b["moves"], b["t"])
    return exact and np.allclose(
        [a["ratio"], a["low"], a["high"], a["p"], a["moved"], *a["heard"]], [b["ratio"], *b["interval"], b["p"], b["moved"], *b["heard"]], rtol=0, atol=1e-12
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    record, good = worlds.Record(sys.argv[1]), 0
    for n, name in enumerate(NAMES):
        for k in (200, 120):
            z = world(record, n, k)
            with tempfile.TemporaryDirectory() as d:
                np.savez(f"{d}/world.npz", **z)
                theirs = second.verdict(pathlib.Path(d) / "world.npz")
            ours = silence.verdict(silence.Minutes(z), say=lambda x: None)
            for number, q in zip("12", silence.QUESTIONS):
                a, b = ours[q], theirs[number]
                fits = same(a, b) and silence.answer(a).split(",")[0] == b["answer"]
                good += fits
                print(
                    f"{name}, {k} encounters, {q}: {silence.answer(a)} / {b['answer']}, {a['encounters'] if a else 0} / {b['encounters']} encounters: {'the same' if fits else 'DIFFERENT'}",
                    flush=True,
                )
    print(f"{good} of {4 * len(NAMES)} the same")
