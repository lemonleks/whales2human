"""Could the rows of two recorders be exchanged in NOAA's table for 2023? On the days on which we followed a whale at a recorder, whose rows say "whales"? python3 rows.py FOLDER > rows.txt

FOLDER holds heard-2023.csv.gz of the western end of Georges Basin. The three others come from ../counted/heard.csv.gz"""

import io
import pathlib
import sys
import urllib.request

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
DAYS = "https://passiveacoustics.fisheries.noaa.gov/pacm/data/sperm/detections.csv"
OURS = {"2023": "AEON1-NEC", "AE22023-705": "AEON2-ECS", "AEON3-679": "AEON3-GEB", "AEON4JOB-929": "AEON4-JOB"}

if __name__ == "__main__":
    d = pd.read_csv(io.BytesIO(urllib.request.urlopen(DAYS).read()), dtype=str)
    d = d[(d.species == "SPWH") & d.deployment_id.str.contains("2022-12_AEON")]
    d["row"], d["day"] = d.deployment_id.str.extract(r"(AEON\d-\w+)-HF")[0], d.date.str.replace("-", "")
    table = d.pivot_table(index="day", columns="row", values="presence", aggfunc="first")
    heard = pd.concat([pd.read_csv(p, dtype={"recorder": str}) for p in (HERE.parent / "counted" / "heard.csv.gz", pathlib.Path(sys.argv[1]) / "heard-2023.csv.gz") if p.exists()])
    heard["day"] = heard.recording.str[:8]
    for recorder, name in OURS.items():
        days = heard[(heard.recorder == recorder) & heard.day.between("20230214", "20231220")].groupby("day").whales.max() > 0
        if not days.any():
            print(f"{name}: no day with a whale that we followed")
            continue
        fit = {}
        for row in table:
            said = table[row].reindex(days.index)
            said, whale = said[said.isin(["y", "n"])] == "y", days[said.isin(["y", "n"])]
            a, b, c, e = (said & whale).sum(), (~said & whale).sum(), (said & ~whale).sum(), (~said & ~whale).sum()
            fit[row] = f"{(a + 0.5) * (e + 0.5) / (b + 0.5) / (c + 0.5):.1f} ({a} of {a + b}, {c} of {c + e})"
        print(f"{name}: we followed a whale on {days.sum()} of {len(days)} days. Odds ratio by row (table says y on our days with a whale, on the others)")
        for row, x in fit.items():
            print(f"  {row}: {x}{'  <- its own row' if row == name else ''}")
