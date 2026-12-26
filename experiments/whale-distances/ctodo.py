"""The water at the recorders themselves, water/deep.csv: python3 ctodo.py FOLDER

Beside each recorder of AEON a Sea-Bird SBE37 noted temperature and salinity every hour, some also the pressure (University of New Hampshire, https://doi.org/10.6084/m9.figshare.28400843).
The files are fetched to FOLDER, about 0.5 MB each. Of three we take the raw numbers, raw_hex.py turns these into degrees, salinity and metres"""

import pathlib
import re
import subprocess
import sys

import numpy as np
import pandas as pd
import raw_hex
import rays
import water

HERE = pathlib.Path(__file__).resolve().parent
URL = "https://ndownloader.figshare.com/files/"
# file there, first and last month in which the recorder was down. A file belongs to the recorder that was started in the same hour. The first holds two places, the second of them is ours
HOLDS = {
    "AEON4-504": ("52307435.hex", "202201", "202212"),
    "AEON4JOB-929": ("53247455.cnv", "202212", "202312"),
    "AEON5WIB-696": ("53247476.cnv", "202212", "202312"),
    "AEON2-507": ("52307414.hex", "202201", "202302"),
    "AE22023-705": ("53247512.cnv", "202302", "202404"),
    "AEON2ECS-507": ("55909871.cnv", "202404", "202504"),
    "2022": ("52307402.hex", "202201", "202302"),
    "2023": ("53247494.cnv", "202302", "202404"),
    "2024": ("55909850.cnv", "202404", "202504"),
}


def number(x):
    try:
        return float(x)
    except ValueError:
        return np.nan


def read(f, latitude):
    """A file that the maker's program has converted: columns by the names in its head, one line an hour from the start"""
    text = f.read_text(errors="replace")
    names = [m[1].strip() for m in re.finditer(r"# name \d+ = (\S+?):", text)]
    start = re.search(r"# start_time = (\w+ \d+ \d+ [\d:]+)", text)[1]
    step = float(re.search(r"# interval = seconds: (\S+)", text)[1])
    rows = [[number(x) for x in line.split()] for line in text.split("*END*")[-1].split("\n") if line.strip()]
    d = pd.DataFrame([r for r in rows if len(r) == len(names)], columns=names)
    time = pd.Timestamp(start) + pd.to_timedelta(np.arange(len(d)) * step, unit="s")
    t, s = (next(d[c] for c in names if c.startswith(k)) for k in ("tv", "sal"))
    d = pd.DataFrame({"time": time, "t": t, "s": s} | ({"z": raw.depSM} if (raw := d).get("depSM", pd.Series([0])).any() else {}))
    if "z" in d:  # the maker's program took the pull of the earth at the equator
        d["z"] *= raw_hex.pull(0) / raw_hex.pull(latitude)
    return d


def monthly(f, first, last, depth, latitude):
    d = (raw_hex.read if f.suffix == ".hex" else read)(f, latitude)
    d = d[(d.s > 30) & (d.s < 36.5) & (d.t > 2) & (d.t < 15)]  # in the water
    m = (
        pd.DataFrame({"month": d.time.dt.strftime("%Y%m"), "c": rays.speed(d.t, d.s, depth)})
        .groupby("month")
        .c.agg(["median", "size", lambda v: v.quantile(0.05), lambda v: v.quantile(0.95)])
    )
    m.columns = ["c", "hours", "low", "high"]
    return m[(m.hours >= 200) & (m.index >= first) & (m.index <= last)].round(1), d


if __name__ == "__main__":
    folder, out = pathlib.Path(sys.argv[1]), []
    folder.mkdir(parents=True, exist_ok=True)
    for recorder, (name, first, last) in HOLDS.items():
        f = folder / name
        if not f.exists():
            subprocess.run(
                ["curl", "-sSL", "--fail", "-o", str(f), URL + f.stem], check=True
            )  # figshare turns urllib away. No --retry: with it some versions of curl hide a failure
        m, d = monthly(f, first, last, water.FLOOR[recorder], float(water.ROWS[recorder]["latitude"]))
        deep = f", {d.z[d.time.dt.strftime('%Y%m').between(first, last)].median():.1f} m deep by the pressure" if "z" in d else ", no pressure gauge"
        print(f"{recorder}: {len(m)} months, sound on the floor {m.c.min()} to {m.c.max()} m/s{deep}")
        out.append(m.reset_index().assign(recorder=recorder)[["recorder", "month", "c", "low", "high", "hours"]])
    pd.concat(out).to_csv(HERE / "water" / "deep.csv", index=False)
