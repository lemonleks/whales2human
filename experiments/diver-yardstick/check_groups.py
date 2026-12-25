"""After the review: the score without whales 14, 15 and 16, counted by the reviewer's own program (review_check.py), which shares no code with yardstick.py.

    python -I check_groups.py INPUTS
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_check as r  # noqa: E402

folder, rng = Path(sys.argv[1]), np.random.default_rng(7)
cover, dives = r.logs(folder)
Z = r.build(folder, {k: v for k, v in r.TOGETHER.items() if k != "ca11"}, cover, dives, 800)
f = r.forecast(Z, 9990, rng)
print(f"forecast: {f['cases']} cases {f['each']}, gain {f['gain']:+.1f} ({f['lo']:+.1f} to {f['hi']:+.1f}), 9990 moved copies, p {f['p']:.3f}")
r.report("joint moves", r.joint(Z, rng=r.moved(Z, 199, rng)), rng)
