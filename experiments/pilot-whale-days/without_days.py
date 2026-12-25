"""Findings from the recorders of ADEON and AEON once more, without the days on which most animals were probably not sperm whales.

  python3 without_days.py [open]     needs numpy, scipy and numba. A few minutes. With "open" the days that cannot be told are left out as well

The published tables are copied to a temporary folder, once as they are and once without the rows of those days (kind "other" in whale-minutes/days.csv). The published programs then
run on both, unchanged but for the check that a table is the published one. Course and depth take the tables with the right range (adeon/corrected), "side by side" has none of its own.
Every row with an interval is printed twice, before and after. A star marks one in which an interval includes zero in one of the two only. The last line counts them."""

import csv
import gzip
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
FORMATION = """
import csv, numpy as np
from heading import boot
rows = list(csv.DictReader(open("formation-recordings.csv")))
s, ci, days, *_ = boot(np.array([r["station_day"] for r in rows]), np.array([float(r["score_sum"]) for r in rows]), np.array([float(r["weight"]) for r in rows]))
print(f"  ahead (+1) or beside (-1)  {s:+.3f}  95% [{ci[0]:+.3f}, {ci[1]:+.3f}]  {days} station-days")
"""
UNTIL = "hat=20191019", "chb=20191031", "jax=20200112"
RIGHT = "adeon-right"  # adeon with the tables of adeon/corrected in their places
RUNS = (
    ("Shared course and its forecasts (T-1254)", RIGHT, ["heading_tables.py", "replay"]),
    ("Side by side (T-1256)", "adeon", ["-c", FORMATION]),
    ("Shared depth, 2019-2020 (T-1257)", RIGHT, ["vertical_tables.py", "replay"]),
    ("Shared depth against strangers at the same range, 2019-2020 (T-1257)", RIGHT, ["same_range.py"]),
    ("The same, 2018-2019", RIGHT, ["same_range.py", "first"]),
    ("Shared depth, every day alike (#2713)", "depth-equal-days", ["depth.py", "--score"]),
    ("Neighbours and the next two minutes, three seasons (T-1522)", RIGHT, ["season_tables.py", "replay"]),
    ("Shared course at four other places, 2018-2019 (T-1782)", "adeon", ["far.py", "score", "far-test.csv.gz", "--spent", "far-spent.csv", "--until", *UNTIL]),
    ("The same, 2019-2020", "adeon", ["far.py", "score", "far-development.csv.gz"]),
    ("Shared pace, 2018-2020 (T-1978)", "adeon", ["pace.py", "score", "pace-development.csv"]),
    ("Shared pace, the planned test at Savannah and Wilmington (T-1978)", "adeon", ["pace.py", "score", "pace-test-third.csv"]),
    ("What lasts an hour (T-2097)", "moves-together", ["hour.py", "score", "range-fix/test-whales.csv"]),
    ("Three kilometres apart (T-2150)", "moves-together", ["reach.py", "range-fix/test-whales.csv"]),
    ("Pace and course at the Northeast Channel, 2022, and at the second site (T-2022)", "aeon", ["aeon.py", "score", "sides-tracks.csv.gz", "sides-pace.csv"]),
    ("The same, 2023, and at Wilmington", "aeon", ["aeon.py", "score", "tracks.csv.gz", "pace.csv"]),
    ("The same, 2024 to 2025", "aeon", ["aeon.py", "score", "last-tracks.csv.gz", "last-pace.csv"]),
    ("Pace and company (T-2564)", "crowd-pace", ["even.py"]),
)
FOLDERS = {f for _, f, _ in RUNS} - {RIGHT} | {"adeon", "gulf-pace"}
NUMBER = r"([+-]?\d*\.?\d+)%?"
INTERVAL = re.compile(rf"\s*[\[(]{NUMBER}(?:,| to) {NUMBER}[\])]")


def leave_out(folder, days):
    """Drop the rows of these days, told by the name of the recording (AMAR384.20190406T...) or, where a table has none, by station_day (ble20190406)"""

    def drop(r):
        m = re.search(r"AMAR\d+\.\d{8}(?=T)", r.get("recording") or "")
        return (m[0] if m else r.get("station_day")) in days

    for p in sorted(folder.rglob("*.csv*")):
        op = gzip.open if p.suffix == ".gz" else open
        with op(p, "rt", newline="") as f:
            text = f.readlines()
        keep = [line for line, r in zip(text[1:], csv.DictReader(text)) if not drop(r)]
        if len(keep) < len(text) - 1:
            with op(p, "wt", newline="") as f:
                f.writelines([text[0], *keep])
    for p in folder.rglob("*.py"):  # programs that insist on the published table
        t = p.read_text(encoding="utf-8")
        new = re.sub(r"(?m)^( +)if (?:hashlib\.sha256\(.+?\.hexdigest\(\) != .+|got != expected):$", r"\1if False:", t)
        if new != t:
            p.write_text(new, encoding="utf-8")


def zeros(line):
    """For every interval of a row: does it include zero? By the sign, which a number that is rounded to 0.0 still has"""
    return [m[1].startswith("-") and not m[2].startswith("-") for m in INTERVAL.finditer(line)]


if __name__ == "__main__":
    kinds = {"other", ""} if sys.argv[1:] == ["open"] else {"other"}
    if sys.argv[1:] not in ([], ["open"]):
        sys.exit(__doc__)
    about = {r["recorder"]: r for r in csv.DictReader((ROOT / "whale-minutes" / "recorders.csv").open())}
    rows = [r for r in csv.DictReader((ROOT / "whale-minutes" / "days.csv").open()) if about[r["recorder"]]["samples_per_s"] == "16000"]
    gone = [r for r in rows if r["kind"] in kinds]
    days = {r["recorder"][:3].lower() + r["day"] for r in gone} | {f"{about[r['recorder']]['amar']}.{r['day']}" for r in gone}
    print("recorder-days left out, of all with tracks")
    for place in dict.fromkeys(about[r["recorder"]]["place"] for r in rows):
        here = [r for r in rows if about[r["recorder"]]["place"] == place]
        print(
            f"  {place:26s} {sum(r['kind'] in kinds for r in here):3d} of {len(here):3d}, with {sum(int(r['whales']) for r in here if r['kind'] in kinds):4d} of {sum(int(r['whales']) for r in here):5d} tracks"
        )
    printed = before = compared = changed = 0
    with tempfile.TemporaryDirectory() as tmp:
        sides = pathlib.Path(tmp) / "all", pathlib.Path(tmp) / "without"
        for side in sides:
            for f in FOLDERS:
                shutil.copytree(ROOT / f, side / f, ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copy(ROOT / "adeon-listener.sha256", side)
            shutil.copytree(side / "adeon", side / RIGHT)
            for p in (side / RIGHT / "corrected").glob("*.csv"):
                if (side / RIGHT / p.name).exists():
                    shutil.copy(p, side / RIGHT)
        leave_out(sides[1], days)
        for title, folder, command in RUNS:
            out = [subprocess.run([sys.executable, "-W", "ignore", *command], check=False, cwd=side / folder, capture_output=True, text=True) for side in sides]
            print(f"\n{title}")
            for q in out:
                if q.returncode:
                    sys.exit(q.stderr)
            a, b = (q.stdout.splitlines() for q in out)
            if len(a) != len(b):
                print(f"  the outputs have {len(a)} and {len(b)} lines, matched by their labels")
                label = lambda s: re.split(r"\s+[+-]?\d|\s{3,}", s.strip())[0]
                left = {label(s): s for s in b}
                b = [left.get(label(s), "") for s in a]
            for x, y in zip(a, b):
                if zeros(x):
                    both = list(zip(zeros(x), zeros(y)))
                    assert len(both) in (0, len(zeros(x))), (x, y)
                    other = sum(p != q for p, q in both)
                    printed, before, compared, changed = printed + 1, before + len(zeros(x)), compared + len(both), changed + other
                    mark = "*" if other else " "
                    print(f"{mark} before {x.strip()}\n{mark} after  {y.strip()}")
                elif not re.search(r"\d", x):
                    print(f"  {x.strip()}")
    print(
        f"\n{printed} rows with {before} intervals. {before - compared} have no pairs left after. Of the other {compared}, {changed} include zero in one of the two only"
    )
