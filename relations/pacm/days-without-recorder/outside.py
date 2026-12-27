"""Days of NOAA's Passive Acoustic Cetacean Map on which the recorder was not recording: python3 outside.py [TABLES] > outside.txt

Reads the twenty tables of whales that the public map loads (some 180 MB, from the folder TABLES, or fetched into a new one) and writes recorders.csv, one line for a recorder and the dates of its analysis. A day counts as outside if it lies more than one day before the start or after
the end of the recording, by the dates in the same table"""

import collections
import csv
import datetime
import hashlib
import json
import pathlib
import sys
import tempfile
import urllib.request

SITE = "https://passiveacoustics.fisheries.noaa.gov/pacm/data"
TABLES = "narw blue humpback fin sei minke gray brwh beaked sperm kogia kiwh hapo nbhf dolphin risso bodo pwdo pilot unid".split()
LARGEST = 100_000_000  # bytes. The largest table has 35 MB
ONE = datetime.timedelta(days=1)


def get(table, name):
    path = keep / f"{table}-{name}"
    if not path.exists():
        with urllib.request.urlopen(f"{SITE}/{table}/{name}", timeout=120) as f:
            data = f.read(LARGEST + 1)
        if len(data) > LARGEST:
            sys.exit(f"{table}/{name} is larger than expected")
        path.write_bytes(data)
    return path


def day(text):
    return datetime.date.fromisoformat(text[:10]) if text else None


if __name__ == "__main__":
    keep = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp())
    said, outside, why, lines = collections.Counter(), collections.Counter(), collections.Counter(), collections.defaultdict(list)
    drift, odd = collections.Counter(), collections.Counter()
    for table in TABLES:
        runs = {r["analysis_id"]: r for r in json.loads(get(table, "deployments.json").read_text())}
        inside, rows = collections.defaultdict(set), collections.Counter()
        odd["recorders that end before they start"] += sum(r.get("monitoring_end_datetime", "9") < r.get("monitoring_start_datetime", "") for r in runs.values())
        with get(table, "detections.csv").open(newline="") as f:
            for r in csv.DictReader(f):
                run, d, word = runs[r["analysis_id"]], day(r["date"]), r["presence"]
                rows[r["analysis_id"], r["species"], d] += 1
                odd["days in the future"] += d > datetime.date.today()
                start, end = day(run.get("monitoring_start_datetime")), day(run.get("monitoring_end_datetime"))
                if not (start and end):
                    said["recorder without dates", word] += 1
                    continue
                said["all", word] += 1
                out = d < start - ONE or d > end + ONE
                who = run["deployment_organization_code"]
                said[who, word] += 1
                if start <= d <= end:
                    inside[r["analysis_id"], r["species"]].add(d)
                if out:
                    outside["all", word] += 1
                    outside[who, word] += 1
                    a, b = day(run.get("analysis_start_date")), day(run.get("analysis_end_date"))
                    if word != "na":
                        lines[r["deployment_id"], who, run["source"], start, end, a, b].append((d, word, r["species"]))
                    how = "outside the dates of the analysis too" if not (a and b and a <= d <= b) else f"inside the dates of the analysis, which span {'more than a year' if (b - a).days + 1 > 366 else 'a year or less'}"
                    why[run["source"], word, how] += 1
        odd["days listed twice"] += sum(v > 1 for v in rows.values())
        for (a, s), days in inside.items():  # drifting recorders of PIFSC: days recorded and days listed
            r = runs[a]
            if r["deployment_organization_code"] == "PIFSC" and r["platform_type"] == "DRIFTING_BUOY":
                drift["listed"] += len(days)
                drift["recorded"] += (day(r["monitoring_end_datetime"]) - day(r["monitoring_start_datetime"])).days + 1
                drift["recorders", r["deployment_id"]] = 1
    n = lambda c, word, who="all": c[who, word]
    fetched = [datetime.datetime.fromtimestamp(p.stat().st_mtime, datetime.timezone.utc) for p in keep.iterdir()]
    print(f"Tables fetched {min(fetched):%Y-%m-%d %H:%M} to {max(fetched):%H:%M} UTC:", ", ".join(TABLES))
    print("Rows (one recorder, one analysis, one code of a whale or sound, one day):", {w: n(said, w) for w in ("n", "y", "m", "na")}, "| no dates of the recorder:", {w: v for (k, w), v in said.items() if k == "recorder without dates"})
    print("Outside the recording by more than a day:", {w: n(outside, w) for w in ("n", "y", "m", "na")}, f"| {n(outside, 'n') / n(said, 'n'):.1%} of all rows with n, at {len({k[0] for k, v in lines.items() if any(x[1] == 'n' for x in v)})} recorders")
    print("Looked for and in order if 0:", dict(odd))
    print("Where these days come from, by source of the table. In PARS the dates of the analysis are the first and the last row, in MAKARA they are dates that somebody entered")
    for (source, word, how), v in sorted(why.items()):
        print(f"  {source} {word:2s} {how}: {v}")
    print("By who put the recorder out, rows with n outside, of all their rows with n")
    for (who, word), v in sorted(outside.items(), key=lambda x: -x[1]):
        if word == "n" and who != "all":
            print(f"  {who}: {v} of {said[who, word]} ({v / said[who, word]:.1%})")
    print("Drifting recorders of PIFSC:", sum(1 for k in drift if k[0] == "recorders"), "| days inside the recording, counted for each code:", drift["recorded"], "| of these in the tables:", drift["listed"])
    with open("recorders.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("recorder,organization,source,recording_from,recording_to,analysis_from,analysis_to,days_n,rows_n,rows_y_or_m,first_day_n,last_day_n,codes".split(","))
        for key, v in sorted(lines.items(), key=lambda x: (-sum(r[1] == "n" for r in x[1]), x[0][0])):
            no = sorted(d for d, word, _ in v if word == "n")
            w.writerow([*key, len(set(no)), len(no), len(v) - len(no), no[0] if no else "", no[-1] if no else "", " ".join(sorted({s for *_, s in v}))])
    for p in sorted(keep.glob('*-de*.*')):
        print(hashlib.sha256(p.read_bytes()).hexdigest(), p.name)
