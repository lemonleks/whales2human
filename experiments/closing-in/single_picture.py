"""Draws single.png: the same moments with four hydrophones and with one. Of the firm buzzes the first two of the key that both readers see with one as well, and the first two that they see with four only

    python3 single_picture.py [FOLDER with the recordings, else they are fetched]"""

import csv
import pathlib
import sys

import hunt
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
said, order = {}, []
for r in csv.DictReader(open(HERE / "single.csv")):
    if r["kind"] == "buzz":
        said.setdefault(r["buzz"], {})[r["hydrophones"]] = r["one"] + r["two"] == "BB", r["channel"]
        if r["buzz"] not in order:
            order.append(r["buzz"])
rows = {r["buzz"]: r for r in csv.DictReader(open(HERE / "buzzes.csv"))}
order = [b for b in order if rows[b]["firm"]]
both = [b for b in order if said[b]["four"][0] and said[b]["one"][0]][:2]
only = [b for b in order if said[b]["four"][0] and not said[b]["one"][0]][:2]
f, ax = plt.subplots(4, 2, figsize=(15, 11), layout="constrained", sharex=True, sharey=True)
for line, name in zip(ax, both + only):
    r = dict(rows[name], lasts_s=0)
    if len(sys.argv) > 1:
        r["recording"] = str(pathlib.Path(sys.argv[1]) / r["recording"].rsplit("/", 1)[1])
    for a, one in zip(line, (None, int(said[name]["one"][1]) - 1)):
        hunt.draw(a, *hunt.beam(r, before=12, after=12, one=one))
        a.set(xlabel="", ylabel="", xlim=(-12, 12))
        a.set_title(f"{rows[name]['place'].removeprefix('Gulf of Maine: ')}, {rows[name]['start_utc'][:10]}, " + ("four hydrophones" if one is None else "one hydrophone: " + ("seen as well" if name in both else "not seen")), fontsize=11)
for a in ax[-1]:
    a.set_xlabel("seconds from the start of the buzz")
for a in ax[:, 0]:
    a.set_ylabel("Hz")
f.savefig(HERE / "single.png", dpi=60)
print(both, only)
