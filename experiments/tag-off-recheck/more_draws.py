"""T-1577, codas and staying: the planned score with 9,999 draws of chance instead of 999. more_draws.py S06 retag.csv [seed]
Run it plain, with cut/ on PYTHONPATH, and with MEND=1 as well."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "next-move"))
import next_move as n  # noqa: E402

if __name__ == "__main__":
    model, S = json.loads((Path(n.__file__).parent / "model.json").read_text()), n.dominica(sys.argv[1])
    C, T = n.codas(sys.argv[2], S), n.table(S, model, "leave")
    r, null, p, by, w = n.sound_test(T, model["leave"]["companion"], C, np.random.default_rng(int(sys.argv[3]) if sys.argv[3:] else 5), 9999)
    events = sum({q["pair"][0]: int(q["y"].sum()) for q in T}.values())
    print(f"leaving, {events} events: a coda in the last minute adds {r:+.4f} bits per event, on slid codas {null.mean():+.4f}, p {p:.4f} (limit .025)")
