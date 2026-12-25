"""Could the depth on opposite ways be one whale that turned back, or two days? Asked for in review, no vote, 95% intervals.    python3 company_depth.py whales.csv [...]"""
import sys

import numpy as np

from company_after import read, show, table

np.seterr(all="ignore")
for path in sys.argv[1:]:
    D = read(path)
    T = table(D)
    heavy = np.isin(np.array([d[-8:] for d in D["day"]]), ("20180910", "20180911"))[T["i"]]
    every = np.ones(len(T["i"]), bool)
    print(f"{path}, depth")
    show("as planned", D, T, 1, every)
    show("without 10 and 11 September 2018", D, T, 1, ~heavy)
    show("only 10 and 11 September 2018", D, T, 1, heavy)
    show("the same recording, so two whales for certain", D, T, 1, T["one"])
    show("  and without the two days", D, T, 1, T["one"] & ~heavy)
    show("too far apart to be one whale at 2 m/s", D, T, 1, T["far"])
    show("  and without the two days", D, T, 1, T["far"] & ~heavy)
