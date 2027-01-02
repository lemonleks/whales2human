"""On which days do OOI's own daily spectrograms show the false samples? Reads about 0.6 GB into memory, writes one table.

    pip install numpy h5py
    python3 spectrograms.py OUT.csv

135 false samples a second make lines near 134, 269 and 403 Hz. For each minute: the mean level there less the mean level at 202 and 336 Hz, between them.
"""

import csv
import datetime as dt
import hashlib
import io
import sys
import urllib.error
import urllib.request

import h5py
import numpy as np

URL = "https://ooi-hmb-data.s3.us-west-2.amazonaws.com/hmb/2022/{0}/{0}_{1:%Y%m%d}.nc"
LINES, BETWEEN, CLEAR = (134, 269, 403), (202, 336), 20  # Hz, Hz, dB
FIRST, DAYS = dt.date(2022, 1, 23), 24  # the fault is from 27 January to 10 February, the days around it are the control


def minutes(raw):
    with h5py.File(io.BytesIO(raw)) as f:
        hz, level, time = f["frequency"][:], f["psd"][:, :500].astype(float), f["time"]
        unit, start = time.attrs["units"].split(" since ")
        when = [dt.datetime.fromisoformat(start[:19]) + dt.timedelta(**{unit: float(t)}) for t in time[:]]
    level[level < -1000] = np.nan
    mean = [np.mean([level[:, np.argmin(abs(hz - z))] for z in some], axis=0) for some in (LINES, BETWEEN)]
    return when, mean[0] - mean[1]


if __name__ == "__main__":
    with open(sys.argv[1], "x", newline="") as out:
        table = csv.writer(out, lineterminator="\n")
        table.writerow(["hydrophone", "date", "minutes", "minutes_with_lines", "median_db", "first", "last", "bytes", "sha256"])
        for hydrophone in ("HYDBBA102", "HYDBBA105", "HYDBBA302"):
            for day in (FIRST + dt.timedelta(d) for d in range(DAYS)):
                try:
                    raw = urllib.request.urlopen(URL.format(hydrophone, day), timeout=120).read()
                except urllib.error.HTTPError as e:
                    if e.code != 404:
                        raise
                    continue  # no spectrogram of this day
                when, above = minutes(raw)
                hit = np.flatnonzero(above > CLEAR)
                ends = [f"{when[i]:%H:%M}" for i in hit[[0, -1]]] if len(hit) else ["", ""]
                table.writerow([hydrophone, day, np.isfinite(above).sum(), len(hit), f"{np.nanmedian(above):.1f}", *ends, len(raw), hashlib.sha256(raw).hexdigest()])
                out.flush()
