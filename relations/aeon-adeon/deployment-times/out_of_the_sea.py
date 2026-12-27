"""Which files of the AEON archive begin before the drop of the recorder or after its recovery or its last recording in the sea? python3 out_of_the_sea.py > out-of-the-sea.csv

Compares the start time in the name of each file with "dropDate", "dropTime", "endDate" and "endTime" in the deployment tables of the University of New Hampshire (figshare 28400843).
Where these do not fit the sound (times.csv, from drops.py), the time by the sound is taken. No sound is fetched, only lists of names"""

import collections
import concurrent.futures
import csv
import datetime
import io
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request

TABLES = (55904795, 55904792, 55904789, 55904771, 72105064, 72105070)
BUCKET = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?"
WHEN = ("%d-%b-%y %H:%M:%S", "%Y-%m-%d %H:%M:%S", "%m/%d/%y %H:%M:%S", "%m/%d/%Y %H:%M:%S")


def time(day, clock):
    for w in WHEN:
        try:
            return datetime.datetime.strptime(f"{day.strip()} {clock.strip()}", w)
        except ValueError:
            pass
    raise ValueError(f"{day} {clock}")


def floor():
    """(recorder, stream) -> [(station, on the floor, up again)]"""
    out = collections.defaultdict(set)
    for number in TABLES:
        text = urllib.request.urlopen(f"https://ndownloader.figshare.com/files/{number}").read().decode("utf-8-sig")
        head = []
        for r in csv.reader(io.StringIO(text)):
            if "recorderId" in r:
                head = r
            elif r and r[0] == "recorder":
                v = dict(zip(head, r))
                serial, stream = re.match(r"AMAR(\d+)\.(.+?)(?:\[\d\])?$", v["recorderId"]).groups()
                out[serial, stream].add((v["stationId"], time(v["dropDate"], v["dropTime"]), time(v["endDate"], v["endTime"])))
    return out


def ask(**query):
    token = {}
    while token is not None:
        d = json.load(urllib.request.urlopen(BUCKET + urllib.parse.urlencode({**query, **token, "maxResults": 1000}), timeout=120))
        yield d
        token = {"pageToken": d["nextPageToken"]} if "nextPageToken" in d else None


def by_the_sound(known):
    """The same with the times that the sound gives, where the table does not fit"""
    other = {}
    for r in csv.DictReader((pathlib.Path(__file__).resolve().parent / "times.csv").open()):
        if r["fits"] == "no":
            other[r["recorder"], r["end"]] = datetime.datetime.fromisoformat(r["from" if r["end"] == "down" else "until"])
    out = collections.defaultdict(set)
    for (serial, stream), stays in known.items():
        for station, down, up in stays:
            name = f"{station[:5]}-{serial}-{down:%Y}"
            out[serial, stream].add((station, other.get((name, "down"), down), other.get((name, "up"), up)))
    return out


def count(folder, stays):
    """One line for each deployment in this folder: all files, and those that begin before the drop or after the end"""
    got = collections.defaultdict(lambda: [0, [], [], 0])
    for d in ask(prefix=folder, fields="items(name,size),nextPageToken"):
        for i in d.get("items", []):
            s = re.search(r"AMAR\d+\.(\d{8}T\d{6})Z\.\w+$", i["name"])
            if s:
                t = datetime.datetime.strptime(s[1], "%Y%m%dT%H%M%S")
                # the deployment in which the file lies, or the one nearest to it
                stay = min(stays, key=lambda k: max(k[1] - t, t - k[2], datetime.timedelta(0)))
                g = got[stay]
                g[0] += 1
                if t < stay[1] or t >= stay[2]:
                    g[1 if t < stay[1] else 2].append(s[1])
                    g[3] += int(i["size"])
    return [
        [folder, station, down, up, n, len(before), min(before, default=""), max(before, default=""), len(after), min(after, default=""), max(after, default=""), f"{size / 1e9:.2f}"]
        for (station, down, up), (n, before, after, size) in sorted(got.items())
    ]


if __name__ == "__main__":
    known, jobs = by_the_sound(floor()), []
    for site in (p for d in ask(prefix="aeon/audio/", delimiter="/") for p in d.get("prefixes", [])):
        for folder in (p for d in ask(prefix=site, delimiter="/") for p in d.get("prefixes", [])):
            m = re.search(r"_amar(\d+)\.(.+)/$", folder)
            if m and known[m[1], m[2]]:
                jobs.append((folder, known[m[1], m[2]]))
            else:
                print("no deployment known for", folder, file=sys.stderr)
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        rows = [r for some in pool.map(lambda j: count(*j), jobs) for r in some]
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow("folder,station,in_the_sea_from,until,files,files_before,first_before,last_before,files_after,first_after,last_after,gigabytes_outside".split(","))
    w.writerows(sorted(rows, key=lambda r: -(r[5] + r[8])))
