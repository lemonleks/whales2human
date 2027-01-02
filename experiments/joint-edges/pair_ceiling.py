"""T-5373. Post hoc bounds on complete-pair coverage from the published #5373 counts."""

import argparse
import csv
import io
import sys
import hashlib
import json
from itertools import product
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SHA256 = "2741bdba5cdf1da9f621ff2103bf9603838887ab8801daa450bafee1e6d94948"
N, TARGET = 400, 360
OTHERS = ("J1", "J2", "J3", "L")
CELLS = tuple(f"{m}/{f}" for m in ("solo", "weak", "burst", "both", "drift", "mixed")
              for f in ("W2", "P5"))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_source():
    raw = (ROOT / "primary.txt").read_bytes().replace(b"\r\n", b"\n")
    require(hashlib.sha256(raw).hexdigest() == SHA256, "Unexpected primary.txt bytes")
    return json.loads(raw)


def bounds(n, h, gains):
    """All gains are sets in the complement of the H400 success set."""
    require(0 <= h <= n and gains and all(0 <= g <= n-h for g in gains), "bad sizes")
    return h + max(gains), min(n, h + sum(gains))


def with_cross(n, h, gains, losses, j2_only_vs_l):
    """Secondary constraint from J2-L, separate from the four H400 comparisons."""
    # J2 and L successes inside H400, and outside H400.
    u, v = h - losses["J2"], h - losses["L"]
    a, b = gains["J2"], gains["L"]
    common = u + a - j2_only_vs_l
    feasible = []
    for outside in range(min(a, b) + 1):
        inside = common - outside
        # All four regions of each two-set diagram must fit in its stratum.
        if 0 <= inside <= min(u, v) and u + v - inside <= h and a + b - outside <= n - h:
            feasible.append(bounds(n, h, [a + b - outside, gains["J1"], gains["J3"]]))
    require(feasible, "J2-L incompatible with the H400 contrasts")
    return min(x[0] for x in feasible), max(x[1] for x in feasible)


def checked_cc(counts, where):
    joint = [counts[a+b] for a, b in product("CRW", repeat=2)]
    require(all(type(x) is int and x >= 0 for x in joint) and sum(joint) == N,
            f"{where}: nine outcomes must sum to {N}")
    require(type(counts["pairs"]) is int and counts["CC"] == counts["pairs"], f"{where}: pairs != CC")
    return counts["CC"]


def checked_change(data, cell, a, b, cc):
    key = f"{a}-{b}"
    row = data["contrasts"][key]["cells"][cell]
    gain, loss = row["gained"], row["lost"]
    tag = f"{cell} {key}"
    require(type(gain) is int and type(loss) is int
            and 0 <= gain <= N - cc[b] and 0 <= loss <= cc[b], f"{tag}: invalid counts")
    require(cc[a] - cc[b] == gain - loss, f"{tag}: CC delta != gained - lost")
    require(row["delta_pp"]["pairs"][0] == 100 * (gain - loss) / N,
            f"{tag}: wrong pair-rate difference")
    return gain, loss


def decision(upper):
    return max(0, TARGET - upper), int(upper < TARGET)


def calculate(data):
    methods = ("H400",) + OTHERS
    require((data["task"], data["key"], data["n"]) == ("primary", 26371301, N),
            "unexpected panel")
    require(set(data["tables"]) == set(methods), "unexpected readers")
    require(set(data["contrasts"]) == {m+"-H400" for m in OTHERS} | {"J2-L"},
            "unexpected contrasts")
    for table in [*data["tables"].values(), *(v["cells"] for v in data["contrasts"].values())]:
        require(set(table) == set(CELLS), "unexpected cells")

    rows = []
    for cell in CELLS:
        cc = {m: checked_cc(data["tables"][m][cell]["counts"], f"{cell} {m}")
              for m in methods}
        h = cc["H400"]
        row = dict(cell=cell, n=N, target=TARGET, CC_H400=h)
        gains, losses = {}, {}
        for m in OTHERS:
            gains[m], losses[m] = checked_change(data, cell, m, "H400", cc)
            row[f"CC_{m}"] = cc[m]
            row[f"gained_{m}"] = gains[m]
            row[f"lost_{m}"] = losses[m]
        lo, hi = bounds(N, h, list(gains.values()))
        deficit, impossible = decision(hi)
        row.update(lower=lo, upper=hi, deficit_to_360=deficit, impossible=impossible)

        gain, loss = checked_change(data, cell, "J2", "L", cc)
        low, high = with_cross(N, h, gains, losses, gain)
        require(max(cc.values()) <= lo <= low <= high <= hi <= N, f"{cell}: nesting")
        gap, flag = decision(high)
        row.update(gained_J2_vs_L=gain, lost_J2_vs_L=loss, lower_with_J2_L=low,
                   upper_with_J2_L=high, deficit_with_J2_L=gap, impossible_with_J2_L=flag)
        rows.append(row)
    return rows


def csv_bytes(rows):
    """Emit canonical ASCII, comma separated, LF terminated, even on Windows."""
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="store_true", help="write only ceiling.csv to standard output")
    args = parser.parse_args()
    rows = calculate(read_source())
    if args.csv:
        sys.stdout.buffer.write(csv_bytes(rows))
        return
    print("cell        H400   lower..upper   deficit   with J2-L   deficit")
    for r in rows:
        print("{cell:10}  {CC_H400:3}    {lower}..{upper}      {deficit_to_360:3}"
              "      {lower_with_J2_L}..{upper_with_J2_L}      {deficit_with_J2_L:3}".format(**r))
    print("Below target even at upper bound:", sum(r["impossible"] for r in rows), "/", len(rows))
    print("Maximum possible gain over L:", max(r["upper_with_J2_L"]-r["CC_L"] for r in rows))


if __name__ == "__main__":
    main()
