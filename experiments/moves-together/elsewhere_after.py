"""Could a current explain why whales on the same way click alike? Exploratory.    python3 elsewhere_after.py whales-elsewhere.csv

If pace depends on swimming with or against the water, two whales on the same way are alike as long as the current keeps its direction. A steady current
keeps it for days. The main tide turns round after 6.2 hours and is back after 12.4. So the advantage of the same way should then fall below 0 and return."""
import sys

import numpy as np

import elsewhere as E

D = E.read(sys.argv[1], "ADEON 2017-2018+ADEON 2018-2019+AEON 2021-2025")
T = E.kinds(D)
north = np.char.startswith(D["unit"], "aeo")[T["i"]]
for name, k in (("Gulf of Maine, strong tides", north), ("ADEON", ~north)):
    print(name)
    for lo, hi in ((0, 1.5), (1.5, 3), (3, 5.2), (5.2, 7.2), (7.2, 11.4), (11.4, 13.4), (13.4, 24), (24, 72)):
        E.show(f"  {lo} to {hi} hours apart", D, T, k & T["clear"] & (T["gap"] <= hi) & (T["gap"] >= lo))
