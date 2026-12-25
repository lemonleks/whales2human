"""The input table of bryde.py from one public file, instead of the OBIS interface. Added after the score, on 24 December 2026.

  curl -o brydes.parquet https://obis-open-data.s3.amazonaws.com/occurrence/b267a13a-f251-4bc8-90cc-5ddbdca96ba8.parquet
  python3 -I from_bucket.py brydes.parquet CALLS_CSV      (Python 3.11+, pyarrow)

The file is 1,802,599 bytes, dated 9 October 2025. The program says whether the result is the pinned table."""
import csv
import hashlib
import sys

import pyarrow.parquet as pq

FILE = "f6c7f33249fe62db27a22454ec3351361818da53d3c294218a651a71ea4879b1"
TABLE = "b9b2b29bb8954b8be2e4ff8b182e9e65e684127d02fdd2824f6a90c9be906845"


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


source, target = sys.argv[1:3]
print("file:", "the one we read" if digest(source) == FILE else "another version than ours")
t = pq.ParquetFile(source).read(columns=["source.catalogNumber", "source.eventDate", "source.decimalLatitude", "source.decimalLongitude"])
rows = {}
for r in t.column("source").to_pylist():
    place = [f"{float(r[k]):.6f}".rstrip("0").rstrip(".") for k in ("decimalLatitude", "decimalLongitude")]
    rows[int(r["catalogNumber"].split("_")[-1])] = (r["eventDate"], *place)
with open(target, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["oid", "time_utc", "lat", "lon"])
    w.writerows([k, *rows[k]] for k in sorted(rows))
print(len(rows), "rows,", "the pinned table" if digest(target) == TABLE else "NOT the pinned table")
