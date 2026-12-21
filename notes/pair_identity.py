"""Exploratory: on the two 20 May 2018 clip pairs that share codas, does the louder tag agree with the worksheet
Focal labels, and does a coda's pulse interval measured on the *other* whale's tag match its caller's signature?

Shared codas: same click count (>= 3), every gap within 2 ms, offset within 3 s of the modal offset (T-404's rule).
Level: median over clicks of the +-2 ms max of the 2-24 kHz band-passed signal, in dB re the clip's median envelope.
IPI: T-1056's estimator (remote_shortage.py at 8dc0d7c4), imported unchanged by SHA-256."""
import hashlib, sys
from collections import Counter
from pathlib import Path

import numpy as np
import xlrd
from scipy.ndimage import maximum_filter1d

T1056 = "6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3"
PAIRS = (("sw140a_Coda_15", "sw140b_Coda_19"), ("sw140a_Coda_16", "sw140b_Coda_21"))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rows(path):
    sh = xlrd.open_workbook(path).sheet_by_index(0)
    out = []
    for r in range(1, sh.nrows):
        clicks = [float(v) for v in sh.row_values(r)[4:] if v != ""]
        if len(clicks) < 2:
            continue
        f, ipi = sh.cell_value(r, 1), sh.cell_value(r, 3)
        out.append(dict(row=r + 1, focal=None if f == "" else int(float(f)), ipi_sheet=float(ipi) if ipi != "" else None,
                        clicks=clicks))
    return out


def main(data):
    data = Path(data)
    if sha(data / "t1056/remote_shortage.py") != T1056:
        raise SystemExit("SHA-256 mismatch for t1056/remote_shortage.py")
    sys.path.insert(0, str(data / "t1056"))
    import remote_shortage as rs

    sig = {}
    table = []
    for a, b in PAIRS:
        sa, sb = rows(data / f"S04/{a}.xls"), rows(data / f"S04/{b}.xls")
        links = [(cb["clicks"][0] - ca["clicks"][0], ca, cb) for ca in sa for cb in sb
                 if len(ca["clicks"]) == len(cb["clicks"]) >= 3
                 and all(abs((y - x) - (v - u)) <= 0.002 for x, y, u, v in
                         zip(ca["clicks"], ca["clicks"][1:], cb["clicks"], cb["clicks"][1:]))]
        mode = Counter(round(d) for d, _, _ in links).most_common(1)[0][0]
        links = [l for l in links if abs(l[0] - mode) <= 3]
        ya, ra = rs.prep(data / f"S04/{a}.flac")
        yb, rb = rs.prep(data / f"S04/{b}.flac")
        def level(y, rate, clicks):
            env = np.abs(y)
            mx = maximum_filter1d(env, 2 * round(0.002 * rate) + 1)
            idx = np.clip(np.round(np.array(clicks) * rate).astype(int), 0, len(y) - 1)
            return 20 * np.log10(np.median(mx[idx]) / np.median(env))
        for d, ca, cb in sorted(links, key=lambda l: l[1]["clicks"][0]):
            la, lb = level(ya, ra, ca["clicks"]), level(yb, rb, cb["clicks"])
            ia = rs.coda(ya, ra, ca["clicks"]); ib = rs.coda(yb, rb, cb["clicks"])
            table.append(dict(pair=f"{a}/{b}", t=ca["clicks"][0], n=len(ca["clicks"]), fa=ca["focal"], fb=cb["focal"],
                              la=la, lb=lb, ia=ia, ib=ib, sa=ca["ipi_sheet"], sb=cb["ipi_sheet"]))
    # Signatures: median audio IPI of each wearer's reliable own codas on its own tag, from all 19+2 clips of the pair
    # tags is not needed; use T-1059's gate values: sw140a about 3.24 ms, sw140b about 3.35 ms (recorded there).
    print("pair | first click (s, tag a) | clicks | Focal a/b | level a/b (dB) | louder | IPI on a / on b (ms, * = reliable) | sheet IPI a/b")
    for r in table:
        louder = "a" if r["la"] > r["lb"] else "b"
        fmt = lambda c: ("%.3f%s" % (c["ipi"], "*" if c["reliable"] else "")) if c["ipi"] is not None else "-"
        print(f"{r['pair']} | {r['t']:.3f} | {r['n']} | {r['fa']}/{r['fb']} | {r['la']:.1f}/{r['lb']:.1f} | {louder} | "
              f"{fmt(r['ia'])} / {fmt(r['ib'])} | {r['sa']}/{r['sb']}")
    n = len(table)
    both = sum(1 for r in table if r["fa"] == 1 and r["fb"] == 1)
    none = sum(1 for r in table if r["fa"] == 0 and r["fb"] == 0)
    agree = sum(1 for r in table if (r["fa"], r["fb"]) in ((1, 0), (0, 1)) and ((r["la"] > r["lb"]) == (r["fa"] == 1)))
    single = sum(1 for r in table if (r["fa"], r["fb"]) in ((1, 0), (0, 1)))
    gaps = [r["la"] - r["lb"] for r in table]
    print(f"shared codas {n}; credited to both {both}; to neither {none}; to one {single}, of which the louder tag "
          f"agrees {agree}")
    print("level difference a - b (dB): " + ", ".join(f"{g:+.1f}" for g in gaps))
    off = []
    for r in table:
        caller = "a" if r["la"] > r["lb"] else "b"
        off_c = r["ib"] if caller == "a" else r["ia"]   # measured on the non-caller's tag
        on_c = r["ia"] if caller == "a" else r["ib"]
        if off_c["reliable"] and on_c["reliable"]:
            off.append((caller, on_c["ipi"], off_c["ipi"]))
    print("reliable on both tags (caller by louder tag): caller, IPI on caller's tag, IPI on the other tag, difference")
    for c, x, y in off:
        print(f"   {c}: {x:.3f} {y:.3f} {y - x:+.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
