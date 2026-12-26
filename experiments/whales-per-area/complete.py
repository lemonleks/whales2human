"""Before the one count: is everything there? python3 complete.py FOLDER, where FOLDER holds the tables of the PC in count/ and final/. Says what is missing and looks at no result.

A program that fails in the queue still lets the next one start, and table.py starts from the distances: a recording that was lost would look like one without whales."""

import gzip
import json
import pathlib
import sys

import pandas as pd

F = pathlib.Path(sys.argv[1]).resolve()
E = pathlib.Path(__file__).resolve().parent.parent
A, D, O = E / "whales-per-area", E / "whale-distances", F / "count"
KEY = ["recorder", "recording", "whale"]
sys.path[:0] = [str(D), str(A)]
from count import noisy  # noqa: E402

wrong = []


def read(name):
    return pd.read_csv(O / name, dtype={"recorder": str})


def ask(what, ok, more=""):
    print(("ok      " if ok else "MISSING ") + what, more)
    if not ok:
        wrong.append(what)


sample = pd.read_csv(A / "sample.csv.gz", dtype={"recorder": str})
heard = read("heard.csv.gz")
use = sample[~noisy(sample.recorder, sample.recording)]
ask("sample as planned", len(use) == 33647 and round(use.weight.sum()) == 214128, f"{len(use)} recordings, weight {use.weight.sum():.0f}")
ask("no recording twice in heard.csv.gz", not heard.duplicated(["recorder", "recording"]).any())
m = use.merge(heard, on=["recorder", "recording"], how="left")
lost = m[m.seconds.isna()]
ask("recordings of the sample heard", len(lost) <= 0.01 * len(use), f"{len(use) - len(lost)} of {len(use)}, lost by recorder {lost.recorder.value_counts().to_dict()}")
again = pd.read_csv(A / "again.csv", dtype={"recorder": str})
other = again.drop_duplicates(["recorder", "other"]).merge(heard.rename(columns={"recording": "other"}), on=["recorder", "other"], how="left")
ask("recordings of again.csv heard", other.seconds.isna().mean() <= 0.01, f"{other.seconds.notna().sum()} of {len(other)}")

for name, distance, bearing in (("count", ["../final/distance.csv", "../final/distance-aligned.csv", "count-distance.csv"], ["../final/bearings.csv", "../final/bearings-inside.csv", "count-bearings.csv"]),
                                ("mixtures", ["mixed-distance.csv"], ["mixed-bearings.csv"])):  # fmt: skip
    d, b = (pd.concat([read(f) for f in files]).drop_duplicates(KEY) for files in (distance, bearing))
    d, b = (x[~noisy(x.recorder, x.recording)] for x in (d, b))
    both = d.merge(b[KEY], on=KEY, how="outer", indicator=True)._merge.value_counts().to_dict()
    ask(f"{name}: each followed whale has a line in both tables", both.get("left_only", 0) + both.get("right_only", 0) == 0, both)

whales = read("whales.csv.gz")
whales = whales[whales.recorder.isin(sample.recorder)]  # the table also has a recorder that is not counted here
per = whales[~noisy(whales.recorder, whales.recording)].groupby(["recorder", "recording"]).size()
said = heard[~noisy(heard.recorder, heard.recording)].set_index(["recorder", "recording"]).whales
both = pd.concat([said.rename("said"), per.rename("found")], axis=1).fillna(0)
off = both[both.said != both.found]
ask("as many whales in the table as heard.py says", len(off) == 0, f"{len(off)} recordings differ" + (f", {(off.said - off.found).sum():.0f} whales lost" if len(off) else ""))

mixed, host = read("mixed.csv"), read("mixed-heard.csv.gz")
have = mixed.merge(host.rename(columns={"recording": "host"})[["recorder", "host", "seconds"]], on=["recorder", "host"], how="left")
ask("all mixtures heard", have.seconds.notna().all(), f"{have.seconds.notna().sum()} of {len(have)}")
first = json.loads(gzip.open(A / "sample-2.json.gz").read())["take"]
ask("second lot", True, f"{len(first)} asked for")
print("\nCOMPLETE" if not wrong else "\nNOT COMPLETE: " + "; ".join(wrong))
sys.exit(bool(wrong))
