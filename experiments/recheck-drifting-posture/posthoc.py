"""POST HOC (written after results.txt was seen). For the B3 dives that did not support the plan cleanly
(133a dive 6, 091a dive 2, 103a dive 1): per 300 s window, r2 of the nose fit, spread of ascent speed, mean depth,
angle to the first window and to the file's nose. Not a test; it says whether odd windows are poorly determined fits.

  python3 -I experiments/recheck-drifting-posture/posthoc.py --data D/S06 --out experiments/recheck-drifting-posture/posthoc.txt
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recheck as rc  # noqa: E402

CASES = [("sw16_133a", None), ("sw15_091a", 2), ("sw16_103a", 1)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    deploy = {row["tag"]: (float(row["on_whale_s"]), float(row["off_whale_s"]))
              for row in csv.DictReader(open(rc.ROOT / "experiments/behaviour-labels/deployments.csv"))}
    out = ["POST HOC diagnostics of B3 windows (after results.txt)"]
    for tag, dive in CASES:
        f = next(Path(a.data).glob(tag + "prh*.mat"))
        r = rc.load(f, deploy)
        dl = rc.dives(r)
        if dive is None:
            turns = [float(np.degrees(np.arccos(np.clip((rc.unit(r["R"][i][:, 0, :]) @ rc.unit(r["R"][i][:, 0, :]).T).min(), -1, 1)))) for i in dl]
            dive = int(np.argmax(turns)) + 1
        idx = dl[dive - 1]
        use = idx[r["good"][idx]]
        ok, nose, r2 = rc.readable(r["g"][use], r["v"][use])
        out.append("%s dive %d: whole-dive r2 %.3f, readable %s" % (tag, dive, r2, ok))
        out.append("   t_mid    r2  sd_v(m/s)  depth(m)  to_first  to_file")
        n0 = None
        for s in range(0, len(idx) - 60 + 1, 12):
            w = idx[s:s + 60]
            w = w[r["good"][w]]
            nz, q = rc.fit_nose(r["g"][w], r["v"][w])
            mid = idx[s + 30]
            if nz is None:
                continue
            flag = "" if q >= 0.6 else "  (r2 < 0.6, not used in B3)"
            if n0 is None and q >= 0.6:
                n0 = nz
            tf = rc.angle(nz, n0) if n0 is not None else np.nan
            out.append("  %6.0f  %5.2f  %8.3f  %8.0f  %8.1f  %7.1f%s" % (
                r["t0"][mid], q, np.nanstd(r["v"][w]), np.nanmean(r["d"][w]), tf, rc.angle(nz, rc.unit(r["R"][mid][0])), flag))
    Path(a.out).write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
