"""List every recording of AMAR705 that the public bucket holds, with size and MD5.

    python listing.py OUT.csv
"""
import base64, csv, json, sys, urllib.parse, urllib.request

API = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?"
PREFIX = "adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio/"

rows, token = [], ""
while True:
    ask = dict(prefix=PREFIX, fields="items(name,size,md5Hash),nextPageToken", maxResults=1000)
    if token:
        ask["pageToken"] = token
    with urllib.request.urlopen(API + urllib.parse.urlencode(ask), timeout=120) as r:
        page = json.load(r)
    rows += [(x["name"][len("adeon/audio/"):], x["size"], base64.b64decode(x["md5Hash"]).hex())
             for x in page.get("items", []) if x["name"].endswith(".flac")]
    token = page.get("nextPageToken", "")
    if not token:
        break
with open(sys.argv[1], "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(("file", "bytes", "md5")); w.writerows(rows)
print(len(rows), "recordings,", round(sum(int(r[1]) for r in rows) / 1e9, 1), "GB")
