#!/usr/bin/env python3
"""Which recordings the second test reads: python3 choose_close.py close.csv      (tables of this repository and the archive's list of files, no sound)

close   every recording of ships.csv with a ship within 1 km that the archive holds with four microphones in one file and that the first test (test.csv) did not read
whale   those of them in which @lemonleks' tables also have a sperm whale (T-2986): shown, no vote
quiet   the 30 recordings without a ship of the first test, so known sound. They say how many other lines there are without a ship
"""
import csv, gzip, sys
import choose as c

NEAR = 1000
table = lambda p: list(csv.DictReader(gzip.open(p, "rt") if str(p).endswith(".gz") else open(p)))
key = lambda r: (r["recorder"], r["recording"])

if __name__ == "__main__":
    first = table("test.csv"); had = {key(r) for r in first}; S = [r for r in table("ships.csv") if int(r["nearest_m"]) <= NEAR and key(r) not in had]; F = {rec: c.store(rec) for rec in sorted({r["recorder"] for r in S})}; S = [r for r in S if r["recording"] in F[r["recorder"]]]
    own = {(r["recorder"], r["stamp"]) for n in ("known", "new") for p in (c.UP / "one-against-four" / n).glob("*.csv") for r in table(p) if "stamp" in r} | {tuple(r["recording"].rsplit("_", 1)) for r in table(c.UP / "echo-version-4" / "new" / "atlantic-recordings.csv.gz")} | {key(r) for r in table("rehearsal.csv")}
    assert not own & {key(r) for r in S}, "our echo tools have read one of these"
    whales = {(p.name[:-7], r["recording"]) for p in (c.W / "minutes").glob("*.csv.gz") for r in table(p)}; o, seen = [], set()
    for r in sorted(S, key=lambda r: int(r["nearest_m"])):                                                       # two ships in one recording: the nearer one
        if key(r) in seen: continue
        seen.add(key(r)); f, b, m = F[r["recorder"]][r["recording"]]; o.append(dict(kind="whale" if key(r) in whales else "close", **r, file=f, bytes=b, md5=m))
    o.sort(key=lambda r: (r["kind"], *key(r))); c.write(sys.argv[1], o + [r for r in first if r["kind"] == "quiet"])
    for k in ("close", "whale"): q = [r for r in o if r["kind"] == k]; print(f"{k}: {len(q)} recordings, {len({r['ship'] for r in q})} ships, {len({r['recording'][:8] for r in q})} dates, " + ", ".join(f"{p} {sum(r['recorder'] == p for r in q)}" for p in sorted({r["recorder"] for r in q})) + f"; within 500 m {sum(int(r['nearest_m']) <= 500 for r in q)}; {sum(int(r['bytes']) for r in q) / 1e9:.2f} GB")
    other = {r["ship"] for r in first if r["ship"]}; print(f"ships that the first test had, too (another passage): {len({r['ship'] for r in o} & other)}; dates that it had, too: {len({r['recording'][:8] for r in o} & {r['recording'][:8] for r in first if r['kind'] != 'quiet'})}")
