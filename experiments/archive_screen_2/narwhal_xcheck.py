"""Post hoc after review: cross-check the two narwhal releases and pair coverage.

Usage: python3 -I experiments/archive_screen_2/narwhal_xcheck.py CLICKS_DIR CALLS_DIR

1. For Eistla and Thora (in both releases): seconds present in each, seconds
   shared by time stamp, and agreement of depth on shared seconds (exact and
   within 0.5 m). Also the best whole-second shift (-120..+120 s) by depth
   agreement on a 20,000-second sample, to detect a clock offset between files.
2. Balder rows whose time does not parse: first and last raw strings, and
   where they fall (row index range) relative to the parseable rows.
3. For each pair: seconds at which both whales have a parseable row (true
   common coverage, not the min/max span).
"""
import csv
import datetime as dt
import sys


def p_mdy(s):
    for f in ("%m/%d/%y %H:%M:%S", "%m/%d/%Y %H:%M:%S", "%m/%d/%y %H:%M"):
        try:
            return dt.datetime.strptime(s.strip(), f)
        except ValueError:
            pass
    return None


def load_clicks(path):
    ser, bad = {}, {}
    with open(path, encoding="utf-8", errors="replace", newline="") as f:
        rd = csv.reader(f, delimiter=" ", quotechar='"')
        next(rd)
        for i, row in enumerate(rd):
            w = row[4]
            t = dt.datetime.strptime(row[0].strip(), "%d/%m/%y %H:%M:%S") if w == "Freya" else p_mdy(row[0])
            if t is None:
                b = bad.setdefault(w, [i, i, row[0], row[0], 0])
                b[1], b[3], b[4] = i, row[0], b[4] + 1
                continue
            try:
                z = float(row[1])
            except ValueError:
                z = None
            ser.setdefault(w, {})[t] = (z, i)
    return ser, bad


def load_calls(path):
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        next(f)
        for line in f:
            p = line.rstrip("\n").split("\t")
            out[dt.datetime.strptime(p[0].strip(), "%m/%d/%y %H:%M:%S")] = float(p[1])
    return out


def main():
    ser, bad = load_clicks(sys.argv[1] + "/originaldata.txt")
    for w in ("Eistla", "Thora"):
        a, b = ser[w], load_calls(f"{sys.argv[2]}/{w}_FS.txt")
        shared = [t for t in b if t in a]
        exact = sum(1 for t in shared if a[t][0] is not None and abs(a[t][0] - b[t]) < 1e-6)
        near = sum(1 for t in shared if a[t][0] is not None and abs(a[t][0] - b[t]) <= 0.5)
        only_calls = [t for t in b if t not in a]
        print(f"{w}: clicks-file {len(a)} s, calls-file {len(b)} s, shared {len(shared)}, depth equal {exact},"
              f" within 0.5 m {near}; calls-file seconds absent from clicks-file {len(only_calls)}"
              + (f" ({min(only_calls)} .. {max(only_calls)})" if only_calls else ""))
        print(f"   clicks-file span {min(a)} .. {max(a)}; calls-file span {min(b)} .. {max(b)}")
        ts = sorted(b)[::max(1, len(b) // 20000)]
        best = []
        for sh in range(-120, 121):
            d = dt.timedelta(seconds=sh)
            m = sum(1 for t in ts if (t + d) in a and a[t + d][0] is not None and abs(a[t + d][0] - b[t]) <= 0.5)
            best.append((m, sh))
        best.sort(reverse=True)
        print(f"   best shifts (matches within 0.5 m of {len(ts)} sampled s): {best[:3]}")
    for w, (i0, i1, s0, s1, n) in bad.items():
        idx = sorted(v[1] for v in ser[w].values())
        print(f"{w}: {n} unparsed rows, row index {i0}..{i1} (parseable rows {idx[0]}..{idx[-1]}); first '{s0}', last '{s1}'")
    for a, b in (("Mara", "Thora"), ("Balder", "Eistla"), ("Jonas", "Mutti")):
        both = len(set(ser[a]) & set(ser[b]))
        print(f"pair {a} & {b}: seconds with a parseable row on both: {both} ({both / 3600:.1f} h)")


if __name__ == "__main__":
    main()
