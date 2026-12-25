"""python3 hours.py FOLDER     pickles of ../deep-gulf/scan.py -> hours.csv.gz, one row for every hour that was read"""
import glob
import gzip
import pickle
import re
import sys
from datetime import datetime
from pathlib import Path

out = []
for path in sorted(glob.glob(f"{sys.argv[1]}/*/*.pkl")):
    for q in pickle.load(open(path, "rb")):
        if "error" not in q:
            m = re.search(r"_(\d{8})_(\d{6})Z", q["file"])
            h = (datetime.strptime(m[1] + m[2], "%Y%m%d%H%M%S") - datetime(2018, 1, 1)).total_seconds() / 3600
            out.append((Path(path).parent.name, h, q["clicks"], q["noise"]))
out.sort()
with gzip.GzipFile(Path(__file__).with_name("hours.csv.gz"), "wb", mtime=0) as z:
    z.write(("recorder,hour,clicks,noise\n" + "".join(f"{r},{h:.2f},{c},{n:.1f}\n" for r, h, c, n in out)).encode())
print(len(out), "hours")
