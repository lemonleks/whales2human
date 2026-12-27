"""Tests 7 and 8 once more, after the count: the bands of the authors, windows that begin earlier, more tags, each animal once, without lists known to be short

    python3 again.py clall.txt ListOfTagsUsed.txt"""

import sys

import numpy as np
import pandas as pd
from bands import BANDS, rows
from slow import LEAST as LEAST_SHARE
from slow import SMALL, hours, say, slow_share
from tags import MALES, share

# sw19_243a holds the clicks of sw19_241a, sw19_248a sat on the same animal as sw19_248b (../buzz-marks/README.md, SOURCES.md S164F)
TWICE = {"sw19_243a", "sw19_248a"}
# lists that miss more than a fifth of the buzzes that a person marked (../buzz-marks/README.md)
SHORT = set("sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw10_147a sw10_149a sw17_186a sw19_241b sw19_243a sw19_245a sw19_248a sw19_259b".split())
# Fork and TBB wore three tags, Sam, Soph, Jocasta and Laius two: the later ones (names in S19A of SOURCES.md, and in table 1 of Tonnesen and others 2018)
WORN_AGAIN = set("sw15_085a sw15_090b sw15_091a sw15_097a sw15_091b sw15_100b sw16_133a sw16_134ad".split())

times = {tag: np.unique(v) for tag, v in pd.read_csv(sys.argv[1], sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"]).groupby("tag").t}
sex = pd.read_csv(sys.argv[2], sep=" ", header=None, skiprows=1, names=["row", "tag", "place", "year", "sex", "duration", "clicks", "rate", "dives"]).set_index("tag")
females = list(sex.index[sex.sex.isin(["F", "AF"])])
more = [t for t in times if t not in sex.index and t not in TWICE]
draw = np.random.default_rng(1)


print("ROWS OF FIVE WINDOWS. Tags with such a row as a social group / midsize / an adult male. In brackets: the same if the windows begin one, two, three and four minutes earlier")
GROUPS = (
    ("17 on grown males", MALES),
    ("   without two short lists", [t for t in MALES if t not in SHORT]),
    (f"{len(more)} more on males off Norway that met sonar", more),
    ("   without the short lists", [t for t in more if t not in SHORT]),
    ("38 on females", females),
    ("   each known animal once", [t for t in females if t not in WORN_AGAIN]),
    ("22 on small whales of unknown sex, Azores and Gulf of Mexico", SMALL),
    ("8 in the Mediterranean, sex unknown", list(sex.index[sex.place == "Mediterranean"])),
)
for name, bands in BANDS.items():
    print(name)
    for group, tags in GROUPS:
        found = ["/".join(map(str, np.sum([rows(times[t], bands, e)[1] > 0 for t in tags], axis=0))) for e in (0, 60, 120, 180, 240)]
        v = [(t, n) for t in tags if (n := rows(times[t], bands)[0]).sum()]
        m, low, high = share([n / n.sum() for _, n in v], [t[:8] for t, _ in v], draw)
        print(f"   {group}: {len(tags)} tags, {found[0]} ({', '.join(found[1:])}). Of the windows with a class {m[0]:.0%} ({low[0]:.0%} to {high[0]:.0%}) social group, {m[2]:.0%} ({low[2]:.0%} to {high[2]:.0%}) adult male")
print("Without the gaps within 30 s of a catch, ten or more gaps in a row under 0.22 s")
for name, bands in BANDS.items():
    print(f"   {name}: " + ", ".join(f"{group} " + "/".join(map(str, np.sum([rows(times[t], bands, away=30)[1] > 0 for t in tags], axis=0))) for group, tags in GROUPS if not group.startswith("  ")))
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


def late(t, skip):
    """The hours of a whale, and whether the rule says male if the first seconds after a silence of five minutes are left out. An hour with 100 gaps or more left"""
    begins, out = np.r_[t[0], t[1:][np.diff(t) > 300]], []
    for q in hours(t):
        gap = np.diff(q)
        keep = q[1:] - begins[np.searchsorted(begins, q[1:], side="right") - 1] >= skip
        if np.sum(keep & (gap >= 0.3) & (gap < 2.5)) >= 100:
            out.append(slow_share(np.cumsum(np.r_[0, np.where(keep, gap, 0)])) >= LEAST_SHARE)
    return out


print("\nThe same rule without the first minutes after a silence of five minutes, the way down of a dive. Found on all these tags, so not tested")
suckled = ["pm10_222a", "pm10_226a", "pm10_230a"]  # females by table II.I of Oliveira 2014 (SOURCES.md, S300Z), of unknown sex in S429C
for name, tags in (("17 on grown males", MALES), ("30 more on males off Norway", more), ("38 on females", females), ("22 on small whales", SMALL), ("   three of these, females by Oliveira 2014", suckled), ("8 in the Mediterranean", list(sex.index[sex.place == "Mediterranean"]))):
    found = []
    for skip in (0, 300, 600):
        v = [(t[:8], [np.mean(x)]) for t in tags if (x := late(times[t], skip))]
        m, low, high = share([x for _, x in v], [d for d, _ in v], draw)
        found.append(f"{skip // 60} minutes {m[0]:.0%} ({low[0]:.0%} to {high[0]:.0%})")
    print(f"{name}: {', '.join(found)}")
