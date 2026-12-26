"""Which recordings are listened to, so that whales can be counted. python3 draw.py HEARD.txt SAMPLE.json.gz SAMPLE.csv.gz

HEARD.txt: "RECORDER TIME" of each recording that had been listened to before, whatever the reason. They count as they are (weight 1). From all others one is drawn in
every six hours of every whole day that the recorder lay on the sea floor, and stands for all others of these six hours (weight: how many they are). The order is by lot too, so that
listening can stop anywhere."""

import collections
import csv
import datetime
import gzip
import json
import random
import re
import sys
import urllib.parse
import urllib.request

API = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o"
SEED = 20261226
# folder, first and last whole day on the floor (one day inside START_DATE and END_DATE of NOAA's metadata)
STAY = {
    "2022": ("aeon1/aeon_aeon1_amar511", "20220108", "20230209"),
    "2023": ("aeon1-nec/aeon_aeon1-nec_amar700", "20230213", "20240219"),
    "2024": ("aeon1-nec/aeon_aeon1-nec_amar370", "20240410", "20250414"),
    "AEON2-507": ("aeon2/aeon_aeon2_amar507", "20220107", "20230209"),
    "AE22023-705": ("aeon2-ecs/aeon_aeon2-ecs_amar705", "20230214", "20240220"),
    "AEON2ECS-507": ("aeon2-ecs/aeon_aeon2-ecs_amar507", "20240410", "20250409"),
    "AEON4-504": ("aeon4/aeon_aeon4_amar504", "20220112", "20221211"),
    "AEON4JOB-929": ("aeon4-job/aeon_aeon4-job_amar929", "20221213", "20231220"),
}


def listing(folder):
    """AMARnnn.TIME -> (file, MD5, bytes) of the four hydrophones at 16 kHz, FLAC before WAV"""
    out, token = {}, None
    while True:
        q = {"prefix": f"aeon/audio/{folder}.1-2-3-4.16000/audio/", "fields": "items(name,size,md5Hash),nextPageToken", "maxResults": 1000} | (
            {"pageToken": token} if token else {}
        )
        with urllib.request.urlopen(API + "?" + urllib.parse.urlencode(q), timeout=60) as f:
            page = json.load(f)
        for x in page.get("items", []):
            m = re.search(r"/(AMAR\d+\.\d{8}T\d{6}Z)\.(wav|flac)$", x["name"])
            if m and (m[1] not in out or m[2] == "flac"):
                out[m[1]] = (x["name"], x["md5Hash"], int(x["size"]))
        token = page.get("nextPageToken")
        if not token:
            return out


if __name__ == "__main__":
    heard = {tuple(line.split()) for line in open(sys.argv[1])}
    lot, take, rows = random.Random(SEED), [], []
    for recorder, (folder, first, last) in STAY.items():
        blocks, files = collections.defaultdict(list), listing(folder)
        for name in sorted(files):
            stamp = name.split(".")[1]
            if first <= stamp[:8] <= last:
                blocks[stamp[:8], int(stamp[9:11]) // 6].append(name)
        for (day, quarter), names in sorted(blocks.items()):
            new = [n for n in names if (recorder, n.split(".")[1]) not in heard]
            rows += [(recorder, n.split(".")[1], 1, "before") for n in names if n not in new]
            if new:
                one = lot.choice(new)
                take.append([recorder, one, [files[one]]])
                rows.append((recorder, one.split(".")[1], len(new), "drawn"))
        days = (datetime.datetime.strptime(last, "%Y%m%d") - datetime.datetime.strptime(first, "%Y%m%d")).days + 1
        mine = [r for r in rows if r[0] == recorder]
        print(
            recorder,
            days,
            "days,",
            sum(map(len, blocks.values())),
            "recordings,",
            sum(r[3] == "before" for r in mine),
            "heard before,",
            sum(r[3] == "drawn" for r in mine),
            "drawn, weights add up to",
            sum(r[2] for r in mine),
        )
    lot.shuffle(take)
    with open(sys.argv[2], "wb") as f, gzip.GzipFile("", "wb", 9, f, 0) as z:
        z.write(json.dumps({"take": take}).encode())
    with open(sys.argv[3], "wb") as f, gzip.GzipFile("", "wb", 9, f, 0) as z:
        z.write("\n".join([",".join(("recorder", "recording", "weight", "why")), *(",".join(map(str, r)) for r in rows)]).encode() + b"\n")
    print(len(take), "to hear,", round(sum(t[2][0][2] for t in take) / 1e9), "GB")
