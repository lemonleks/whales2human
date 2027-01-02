"""Which files were used here that T-2565 had not: their number, size and MD5, as NOAA's archive lists them. No sound is fetched. Some ten minutes.

python3 sources.py > sources.txt
"""

import base64
import hashlib
import re

import starts as s
import wide

# isort: split
from listing import objects  # of T-2565


def told(name, rows):
    seal = hashlib.sha256("".join(f"{n} {base64.b64decode(o['md5Hash']).hex()}\n" for n, o in rows).encode()).hexdigest()
    print(f"{name}: {len(rows)} files, {sum(int(o['size']) for _, o in rows) / 1e9:.2f} GB, last changed in the archive on {max(o['updated'] for _, o in rows)[:10]}")
    print(f"  SHA-256 of all names and MD5: {seal}")


if __name__ == "__main__":
    jobs = sorted(s.left_out(), key=lambda j: j[2])
    about = {o["name"]: o for folder in sorted({j[2].rsplit("/", 1)[0] for j in jobs}) for o in objects(folder + "/")}
    for name, some in (("Long recordings that T-2565 left out, stations 13, 15, 17 and 19", s.STATIONS), ("Long recordings of station 7", s.SHALLOW)):
        told(name, [(j[2], about[j[2]]) for j in jobs if j[0] in some])
    for name, stations in (("the test stations", s.STATIONS), ("stations 14 and 16", s.DEVELOPMENT), ("station 7", s.SHALLOW)):
        names = sorted(n for _, (_, some) in wide.jobs(stations) for n in some if n)
        about = {o["name"]: o for folder in sorted({n.rsplit("/", 1)[0] for n in names}) for o in objects(folder + "/")}
        told(f"The 64 s at 250,000 samples a second after each of twelve long recordings, {name}", [(n, about[n]) for n in sorted(set(names))])
    rows = []
    for station in s.STATIONS + s.DEVELOPMENT + s.SHALLOW:
        for folder in s.g.a.listing(s.LEVELS, True):
            if re.fullmatch(station + "[ab]?", folder.split("/")[-2]):
                rows += [(o["name"], o) for o in objects(folder) if re.search(r"_(AMAR\d+)\.1\.8000\..*secondMeans\.csv$", o["name"])]
    told("Sound levels of each minute", sorted(rows, key=lambda r: r[0]))
    for n, o in sorted(rows, key=lambda r: r[0]):
        print(f"  {base64.b64decode(o['md5Hash']).hex()}  {n}")
