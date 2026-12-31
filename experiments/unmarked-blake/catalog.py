"""Optional network audit of the pre-score duration screen using NOAA's public object list."""
from bisect import bisect_left, bisect_right
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.parse import urlencode
from urllib.request import urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import E, HERE, read, time
from source import flac, prior


def list_stamps(device):
    prefix = f"adeon/audio/ble/adeon_ble_amar{device}.1-2-3-4.16/audio/AMAR{device}."
    query = dict(prefix=prefix, startOffset=prefix+"20191027", endOffset=prefix+"20191119",
                 maxResults=1000, fields="nextPageToken,items(name,size)")
    base = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?"
    while True:
        with urlopen(base+urlencode(query), timeout=60) as response:
            page = json.load(response)
        for item in page["items"]:
            yield item["name"].removeprefix(prefix).removesuffix(".flac")
        if "nextPageToken" not in page:
            break
        query["pageToken"] = page["nextPageToken"]


def pairs(a, b):
    b = sorted(b)
    times = [time(s) for s in b]
    for stamp in sorted(a):
        start = time(stamp)-timedelta(seconds=51)
        lo = bisect_left(times, start-timedelta(seconds=350))
        hi = bisect_right(times, start-timedelta(seconds=310))
        for other in b[lo:hi]:
            yield stamp, other


def duration(device, stamp):
    url = flac.BASE+f"adeon_ble_amar{device}.1-2-3-4.16/audio/AMAR{device}.{stamp}.flac"
    h = prior.get(url, 0, 42)
    assert h[:4] == b"fLaC" and int.from_bytes(h[18:21], "big") == 0x03e807
    return int.from_bytes(h[18:26], "big") % 2**36, sha256(h).hexdigest()


def check(row):
    b, hb = duration("705", row["b"])
    a, ha = duration("384", row["a"]) if b >= 516*16000 else (0, "")
    assert [str(a), str(b), ha, hb] == list(row.values())[2:], row["a"]
    return a >= 180*16000


if __name__ == "__main__":
    assert __debug__
    all_pairs = set(pairs(list_stamps("384"), list_stamps("705")))
    old = {(r["A"], r["B"]) for r in read(E/"ble-label-coverage/coverage.csv")}
    rows = read(HERE/"coverage.csv")
    assert old <= all_pairs and sorted(all_pairs-old) == [(r["a"], r["b"]) for r in rows]
    with ThreadPoolExecutor(4) as pool:
        print(len(all_pairs), len(rows), sum(pool.map(check, rows)))
