"""Beluga DTag pair check (NCEI accession 0142174, Castellote & Mooney 2016).

Usage: python3 -I experiments/archive_screen_2/beluga_heads.py OUTDIR

Downloads the accession's small text/XML files and range-reads the first
4,096 bytes of selected .dtg audio files (no full audio). Prints SHA-256 of
every piece. An existing file with other contents is left unchanged and stops
the script. Also prints the DTAG header fields as read with the layout inferred in
experiments/kw-dtag.md (#1949): bytes 0-7 'DTAG 2.0'-style magic, byte 8 tag
number, bytes 9-12 year (2 bytes big-endian), month, day, bytes 13-15
seconds of day (3 bytes big-endian). That layout is inferred, not documented.
"""
import hashlib
import os
import sys
import urllib.request

BASE = "https://www.ncei.noaa.gov/data/oceans/archive/arc0086/0142174/1.1/"
UA = {"User-Agent": "whales2human-archive-screen/1.0"}
SMALL = ["NODC-Readme.txt", "about/journal.txt",
         "data/0-data/Bristol%20Bay%20Beluga%20Dtag_Castellote.xml",
         "data/0-data/Y5DUA9-ISO-19115-2.xml"]
HEADS = ["2011-Whale-1/dl138a011.dtg", "2011-Whale-1/dl138a164.dtg",
         "2014-Whale-2/Dl14_237a001.dtg", "2014-Whale-2/Dl14_237a010.dtg",
         "2014-Whale-3/Dl_238a011.dtg", "2014-Whale-3/Dl_238a023.dtg",
         "2014-Whale-3/Dl_238a037.dtg",
         "2014-Whale-4/Dl_238a023.dtg", "2014-Whale-4/Dl_238a025.dtg",
         "2014-Whale-4/Dl_240a001.dtg", "2014-Whale-4/Dl_240a049.dtg"]


def fetch(url, rng=None):
    h = dict(UA)
    if rng:
        h["Range"] = rng
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=120) as r:
        return r.status, r.read()


def save(path, b):
    """Write a new file; keep an identical one; stop on any other."""
    try:
        with open(path, "xb") as f:
            f.write(b)
    except FileExistsError:
        same = False
        if os.path.isfile(path):
            with open(path, "rb") as f:
                same = f.read() == b
        if not same:
            sys.exit(f"{path} exists with other contents. It was left unchanged; use an empty folder.")


def header(b):
    return {"magic": b[0:8].decode("latin-1", "replace"), "tag": b[8],
            "date": f"{int.from_bytes(b[9:11], 'big')}-{b[11]:02d}-{b[12]:02d}",
            "sec_of_day": int.from_bytes(b[13:16], "big")}


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for p in SMALL:
        st, b = fetch(BASE + p)
        name = p.split("/")[-1].replace("%20", "_")
        save(os.path.join(out, name), b)
        print("small", st, len(b), hashlib.sha256(b).hexdigest(), name)
    for p in HEADS:
        st, b = fetch(BASE + "data/0-data/" + p, "bytes=0-4095")
        name = p.replace("/", "__") + ".head"
        save(os.path.join(out, name), b)
        h = header(b)
        s = h["sec_of_day"]
        print("head", st, len(b), hashlib.sha256(b).hexdigest()[:16], p, h["magic"], "tag", h["tag"],
              h["date"], f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}")


if __name__ == "__main__":
    main()
