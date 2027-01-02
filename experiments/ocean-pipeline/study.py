"""Run one whole split. Keep every seed and all reader contrasts visible. MIT."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from criteria import outcomes
from detector import READERS
from groups import differences, draws, estimate, paired
from observations import collect
from scenes import SEEDS, WORLDS, TRIALS


def summary(split, records, scales):
    seeds = SEEDS[split]
    sample = draws(len(seeds))
    print(split, "groups", len(seeds), "trials_per_arm", len(seeds)*TRIALS)
    print("case reader both soft_only loud_only neither D lo hi omit_min omit_max dominant_seed")
    for w in WORLDS:
        variants = [("truth", records[w, "mean"].truth)]
        variants.extend((name, records[w, name].hit) for name in READERS)
        variants.extend((name+"_exact", records[w, name].exact) for name in READERS)
        for label, flags in variants:
            e = estimate(flags, sample)
            fmt = (e.value, e.lower, e.upper, e.without_min, e.without_max)
            print(w, label, *paired(flags), *(f"{v:+.7f}" for v in fmt), seeds[e.dominant])
    print("case reader arm planted exact echo other missed empty_without_alarm")
    for (w, reader), obs in records.items():
        categories = obs.partition()
        for j, arm in enumerate(("soft", "loud")):
            print(w, reader, arm, obs.truth[..., j].sum(),
                  *(arr[..., j].sum() for arr in categories.values()))
    print("group scale soft_minus_loud_counts",
          *(w+"_"+r for w in WORLDS for r in READERS))
    matrix = [differences(records[w, r].hit) for w in WORLDS for r in READERS]
    for i, seed in enumerate(seeds):
        print(seed, scales[i], *(col[i] for col in matrix))
    for scale in (1, 2):
        subset = scales == scale
        if subset.any():
            for w in ("null", "positive"):
                subset_n = int(subset.sum())*TRIALS
                print("scale", scale, w, "pairs", subset_n, "mean median fixed differences",
                      *(differences(records[w, r].hit[subset]).sum() for r in READERS))
    for label, gates in outcomes(records, sample).items():
        print(split, label, "pass", int(all(gates.values())),
              *(f"{key}={int(val)}" for key, val in gates.items()))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=list(SEEDS))
    split = parser.parse_args().split
    summary(split, *collect(split))
