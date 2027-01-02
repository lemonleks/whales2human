"""T-1577: the planned score with the codas slid only later, only earlier, or either way as the frozen program does.

    direction.py S06 retag.csv [draws] [gap]        with cut/ on PYTHONPATH, MEND=1 and NINE=1 as in the replay

"gap" holds the last depth through the 11 s gap of sw15_091a (next-move/gap.py). Written after @YevgeniyMovsesov asked which way the
codas slide, which the plan does not say. Departures are counted once per whale and time."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "next-move"))
import next_move as n  # noqa: E402

if "gap" in sys.argv:
    import gap  # noqa: E402,F401  repairs next_move.Whale

if __name__ == "__main__":
    model, S = json.loads((Path(n.__file__).parent / "model.json").read_text()), n.dominica(sys.argv[1])
    C, T = n.codas(sys.argv[2], S), n.table(S, model, "leave")
    draws, beta, rng = int(sys.argv[3]) if sys.argv[3:] else 9999, model["leave"]["companion"], np.random.default_rng(11)
    real = n.per_event(n.sound_gain(T, beta, C, dict.fromkeys(C, 0))[0])
    gone = {(r["pair"][0], t) for r in T for t in r["t"][r["y"] > 0]}
    print(f"{len(gone)} departures, gain {real:+.4f} bits per event, {draws} draws each (limit .025)")
    level = {d: n.shift(np.concatenate([r["off"] + n.add(n.states(r["c"], r["t"]), beta) for r in T if r["date"] != d]),
                        np.concatenate([r["y"] for r in T if r["date"] != d])) for d in C if any(r["date"] == d for r in T)}
    rest = {(r["pair"][0], int(r["t"][r["n"] == k][0])): ((1 / (1 + np.exp(-(r["off"] + n.add(n.states(r["c"], r["t"]), beta) + level[r["date"]]))))[r["n"] == k].sum(), int(r["y"][r["n"] == k].sum()))
            for r in T for k in np.unique(r["n"])}
    for what, k in (("most departures expected in one rest", max(rest, key=rest.get)), ("the rest after the gap", ("sw15_091a", 7065))):
        print(f"   {what}, {k[0]} from {k[1]} s: {rest[k][0]:.1f} expected without codas, {rest[k][1]} came")
    for name, signs in (("later", [1]), ("earlier", [-1]), ("either way", [-1, 1])) if draws else ():
        null = np.array([n.per_event(n.sound_gain(T, beta, C, {d: rng.choice(signs) * rng.integers(300, 2401) for d in C})[0]) for _ in range(draws)])
        p = (1 + (null >= real).sum()) / (draws + 1)
        print(f"   codas slid {name:10s}  by chance {null.mean():+.4f}, p {p:.4f} ({max(0, p - 1.96 * np.sqrt(p * (1 - p) / draws)):.4f} to {p + 1.96 * np.sqrt(p * (1 - p) / draws):.4f})", flush=True)
