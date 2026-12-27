"""Tests 7 and 8 once more, after the count: windows that begin earlier, more tags, each animal once, without lists known to be short

    python3 again.py clall.txt ListOfTagsUsed.txt"""

import sys

import numpy as np
import pandas as pd
from runs import classes, decided
from slow import SMALL, say
from tags import MALES, share

# sw19_243a holds the clicks of sw19_241a, sw19_248a sat on the same animal as sw19_248b (../buzz-marks/README.md, SOURCES.md S164F)
TWICE = {"sw19_243a", "sw19_248a"}
# lists that miss more than a fifth of the buzzes that a person marked (../buzz-marks/README.md)
SHORT = set("sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw10_147a sw10_149a sw17_186a sw19_241b sw19_243a sw19_245a sw19_248a sw19_259b".split())
# Fork and TBB wore a tag twice (../recipient-sex-plan.md): their second one
WORN_AGAIN = {"sw15_090b", "sw15_091a"}

times = {tag: np.unique(v) for tag, v in pd.read_csv(sys.argv[1], sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"]).groupby("tag").t}
sex = pd.read_csv(sys.argv[2], sep=" ", header=None, skiprows=1, names=["row", "tag", "place", "year", "sex", "duration", "clicks", "rate", "dives"]).set_index("tag")
females = list(sex.index[sex.sex.isin(["F", "AF"])])
more = [t for t in times if t not in sex.index and t not in TWICE]
draw = np.random.default_rng(1)

print("ROWS OF FIVE WINDOWS. Tags with such a row as a social group / midsize / an adult male; the same if the windows begin one, two, three and four minutes earlier")
for name, tags in (
    ("17 on grown males", MALES),
    ("   without two short lists", [t for t in MALES if t not in SHORT]),
    (f"{len(more)} more on males off Norway that met sonar", more),
    ("   without the short lists", [t for t in more if t not in SHORT]),
    ("38 on females", females),
    ("   without the second tag of two of them", [t for t in females if t not in WORN_AGAIN]),
    ("22 on small whales of unknown sex, Azores and Gulf of Mexico", SMALL),
    ("8 in the Mediterranean, sex unknown", list(sex.index[sex.place == "Mediterranean"])),
):
    found = []
    for earlier in (0, 60, 120, 180, 240):
        n = [decided(classes(np.r_[times[t][0] - earlier, times[t]] if earlier else times[t]))[1] > 0 for t in tags]
        found.append("/".join(map(str, np.sum(n, axis=0))))
    print(f"{name}: {len(tags)} tags on {len({t[:8] for t in tags})} days: {found[0]}; {', '.join(found[1:])}")
v = [(t, decided(classes(times[t]))[0]) for t in more]
m, low, high = share([n / n.sum() for t, n in v if n.sum()], [t[:8] for t, n in v if n.sum()], draw)
print(f"The {len(more)} more males, of the windows with a class: " + ", ".join(f"{c} {a:.0%} ({b:.0%} to {d:.0%})" for c, a, b, d in zip(("social group", "midsize", "adult male"), m, low, high)))
for name, tags in (("38 tags on females", females), ("these and the 22 small whales", [*females, *SMALL])):
    n = len({t[:8] for t in tags})
    print(f"No row of an adult male on any of the {n} days of the {name}: up to {1 - 0.05 ** (1 / n):.1%} of such days may still have one (95%)")

print("\nTHE RULE OF SLOW ROWS on tags that had no part in it")
made_on = {t[:8] for t in [*MALES, *females]}
for name, tags in ((f"{len(more)} on males off Norway", more), ("22 on small whales", SMALL)):
    say(name, {t: times[t] for t in tags}, draw)
    say("   without days of the 55", {t: times[t] for t in tags if t[:8] not in made_on}, draw)
    if set(tags) & SHORT:
        say("   without the short lists", {t: times[t] for t in tags if t not in SHORT}, draw)
