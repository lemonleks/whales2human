"""After the fourth plan, so exploratory: the pauses of tagged males found without a look at the marked buzzes

    python3 pauses_after.py marks.csv clall.txt     as for `pauses.py tags`

pauses.py takes the clicks of marked buzzes out before it looks for pauses. That makes pauses where buzzes are marked. Here a usual click is any with no other within 0.25 s, and the marks come after.
By chance: the same marks moved by three minutes"""

import csv
import pathlib
import sys
from collections import defaultdict

import numpy as np
import pandas as pd

from pauses import ALONE, pauses

HERE = pathlib.Path(__file__).resolve().parent
MOVED = 180  # s


def main(marks, clicks):
    marked = defaultdict(list)
    for r in csv.DictReader(open(marks)):
        marked[r["tag"]].append([float(r[k]) for k in ("start", "length", "first", "last")])
    whole = {r["recording"] for r in csv.DictReader(open(HERE.parent / "buzz-marks" / "recordings.csv")) if r["whole"] == "yes"}
    table = pd.read_csv(clicks, sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"])
    lists = {tag: np.unique(t) for tag, t in table[table.tag.isin(marked)].groupby("tag").t}
    for text, some in (("all 40 lists, as in pauses-tags.txt", set(lists)), ("without sw19_243a, whose clicks are another whale's", set(lists) - {"sw19_243a"}), ("the lists that ../buzz-marks calls whole", set(lists) & whole)):
        print(f"{text}: {len(some)}")
        for how in ("marked buzzes taken out first", "found without the marks"):
            for off in (0, MOVED):
                n, k, each, long = 0, 0, [], [0, 0]
                for tag in sorted(some):
                    start, length, first, last = np.array(marked[tag]).T
                    span = last[0] - first[0]
                    s = np.sort(first[0] + (start - first[0] + off) % span)
                    t = lists[tag]
                    t = t[(t >= first[0]) & (t <= last[0])]
                    if how != "found without the marks":
                        order = np.argsort(first[0] + (start - first[0] + off) % span)
                        i = np.searchsorted(s, t, side="right") - 1
                        t = t[~((i >= 0) & (t <= s[i] + length[order][i]))]
                    gap = np.diff(t)
                    u = t[np.r_[True, gap > ALONE] & np.r_[gap > ALONE, True]]
                    has = np.array([(np.searchsorted(s, b, side="right") > np.searchsorted(s, a - 1), b - a >= 20) for a, b in pauses(u)]).reshape(-1, 2)
                    n, k = n + len(has), k + has[:, 0].sum()
                    long = [long[0] + has[:, 1].sum(), long[1] + (has[:, 0] & has[:, 1]).sum()]
                    each.append(has[:, 0].mean() if len(has) else np.nan)
                print(f"   {how}, {'marks where they are' if not off else 'marks moved by three minutes'}: {k} of {n} pauses hold a buzz, {k / n:.1%}. Middle of the tags {np.nanmedian(each):.0%}. Of those of 20 s and more {long[1] / long[0]:.0%} of {long[0]}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
