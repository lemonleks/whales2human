"""Fetches five-minute files of both hydrophones again, one at a time, and keeps them outside the checkout, joined and lined up as pair.py does.

    python3 fetch.py SOUND $(cat dev.txt) $(cat slots.txt)

OOI's page on fetching this archive with a program:
https://oceanobservatories.org/knowledgebase/how-do-i-download-an-entire-raw-data-directory/"""
import csv, gzip, os, re, sys, time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "..", "oregon-pair"))
import pair

if __name__ == "__main__":
    out, want, pages = sys.argv[1], sys.argv[2:], {}
    os.makedirs(out, exist_ok=True)
    known = {r["file"]: r["sha256"] for r in csv.DictReader(gzip.open(os.path.join(HERE, "..", "inputs.csv.gz"), "rt"))}
    for s in want:
        path = f"{out}/{s}.npz"
        if os.path.exists(path):
            continue
        t0, got, d = time.time(), [], s[:10]
        for u in (105, 110):
            folder = f"HYDBBA{u}/{d.replace('-', '/')}/"
            if folder not in pages:
                pages[folder] = sorted({x.replace("%3A", ":").removeprefix("./") for x in re.findall(r'href="([^"]*mseed)"', pair.get(folder).decode())})
            f = [x for x in pages[folder] if f"T{s[11:13]}:{s[13:]}:" in x][-1]
            got.append((f, *pair.read(folder + f, known.get(f))))              # stops if the SHA-256 is not the one of the first reading
        (a, x, la, _, ha), (b, y, lb, _, hb) = got
        y = pair.line_up(y, lb - la)
        n = min(len(x), len(y))
        np.savez(f"{out}/part.npz", x=np.round(x[:n]).astype("i4"), y=np.round(y[:n]).astype("i4"), late=la, later=lb, names=[a, b], sha=[ha, hb])
        os.rename(f"{out}/part.npz", path)
        print(s, round(n / pair.FS, 2), "s of sound,", "same as before" if a in known and b in known else "not in inputs.csv.gz", f"({time.time() - t0:.0f} s)", flush=True)
