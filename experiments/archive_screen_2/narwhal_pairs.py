"""Do any two Acousonde narwhals of Zenodo 7991775 (Marques et al.) overlap in time?

Usage: python3 -I experiments/archive_screen_2/narwhal_pairs.py DIR

Fetches README.md and originaldata.txt of Zenodo record 7991775 (CC0; the
open mirror of Dryad doi:10.5061/dryad.zcrjdfnj2) into DIR if missing, via a
temporary name and Zenodo's MD5. A verified file is reused. Any other file of the
same name is left unchanged and stops the script before any download. Then prints the columns, each whale's time
span and row count as read, and the overlap of every pair of whales.
Times are parsed as the file gives them (format guessed from the README and
the authors' 01_data_processing.Rmd, which uses m/d/y H:M:S and, for Freya,
d/m/y). Pairs are only compared on that clock; nothing else is assumed.
"""
import csv
import datetime as dt
import hashlib
import itertools
import os
import shutil
import sys
import urllib.request

REC = "https://zenodo.org/records/7991775/files/"
FILES = {"README.md": "1897441a6f5d0c97d1b37dc6b0175c53",
         "originaldata.txt": "f87166eb197b31c4a5d8abad484d7e6f"}
UA = {"User-Agent": "whales2human-archive-screen/1.0"}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def place(tmp, dest, want, digest):
    """Give tmp its final name without ever replacing a file already there."""
    try:
        try:
            os.link(tmp, dest)  # fails if dest exists, unlike os.replace
        except FileExistsError:
            raise
        except OSError:  # no hard links here (exFAT, some network drives)
            with open(tmp, "rb") as src, open(dest, "xb") as out:  # "x" refuses an existing name
                shutil.copyfileobj(src, out)
    except FileExistsError:
        if not (os.path.isfile(dest) and digest(dest) == want):
            sys.exit(f"{dest} appeared during the download with other contents. It was left "
                     "unchanged; use an empty folder.")
    finally:
        os.remove(tmp)


def have(dest, want, digest):
    """True for a verified file, False for none; stop on any other file."""
    if not os.path.lexists(dest):
        return False
    if os.path.isfile(dest) and digest(dest) == want:
        return True
    sys.exit(f"{dest} exists but is not the expected file. It was left "
             "unchanged; use an empty folder.")


def fetch(d):
    todo = [n for n, ref in FILES.items() if not have(os.path.join(d, n), ref, md5)]  # all names first
    for name in todo:
        dest, ref = os.path.join(d, name), FILES[name]
        tmp = dest + f".part-{os.getpid()}"
        with urllib.request.urlopen(urllib.request.Request(REC + name + "?download=1", headers=UA), timeout=600) as r, \
                open(tmp, "wb") as f:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                f.write(b)
        if md5(tmp) != ref:
            os.remove(tmp)
            sys.exit(f"MD5 mismatch {name}")
        place(tmp, dest, ref, md5)
    for name in FILES:
        p = os.path.join(d, name)
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        print(h, " ", name, " md5 OK")


def parse(s, dayfirst=False):
    s = s.strip().strip('"')
    fmts = ["%d/%m/%y %H:%M:%S", "%d/%m/%Y %H:%M:%S"] if dayfirst else \
        ["%m/%d/%y %H:%M:%S", "%m/%d/%Y %H:%M:%S", "%m/%d/%y %H:%M", "%Y-%m-%d %H:%M:%S"]
    for f in fmts:
        try:
            return dt.datetime.strptime(s, f)
        except ValueError:
            pass
    return None


def main():
    d = sys.argv[1]
    os.makedirs(d, exist_ok=True)
    fetch(d)
    path = os.path.join(d, "originaldata.txt")
    # R write.table output: space-separated, strings in double quotes
    with open(path, encoding="utf-8", errors="replace", newline="") as f:
        rd = csv.reader(f, delimiter=" ", quotechar='"')
        header = next(rd)
        print("columns:", header)
        wi = [i for i, h in enumerate(header) if h.strip('"').lower() == "whale"][0]
        ti = [i for i, h in enumerate(header) if h.strip('"').lower() in ("date.time", "datetime", "date_time")][0]
        di = header.index("Depth")
        span = {}
        bad = {}
        minute = {}  # whale -> {minute timestamp: [sum depth, n]}
        for row in rd:
            w = row[wi].strip('"')
            t = parse(row[ti], dayfirst=(w == "Freya"))
            if t is None:
                bad[w] = bad.get(w, 0) + 1
                continue
            lo, hi, n = span.get(w, (t, t, 0))
            span[w] = (min(lo, t), max(hi, t), n + 1)
            try:
                z = float(row[di])
            except ValueError:
                continue
            m = minute.setdefault(w, {}).setdefault(t.replace(second=0), [0.0, 0])
            m[0] += z
            m[1] += 1
    for w, (lo, hi, n) in sorted(span.items(), key=lambda x: x[1][0]):
        print(f"{w:8s} {lo} .. {hi}  rows {n}  unparsed {bad.get(w, 0)}")
    print("pairs with any overlap on the file clock:")
    k = 0
    for a, b in itertools.combinations(sorted(span), 2):
        lo = max(span[a][0], span[b][0])
        hi = min(span[a][1], span[b][1])
        if hi > lo:
            k += 1
            print(f"   {a} & {b}: {lo} .. {hi}  ({(hi - lo).total_seconds() / 3600:.1f} h)")
            assoc(minute[a], minute[b], a, b)
    print("overlapping pairs:", k)
    print("total rows read (parsed + unparsed):", sum(v[2] for v in span.values()) + sum(bad.values()))


def assoc(ma, mb, a, b):
    """Descriptive only: Pearson r of 1-min mean depth of two whales at lags
    -30..+30 min (b shifted), and at +/-12 h as a reference for unrelated
    dive cycles. Uses only minutes with >= 30 s of depth in both."""
    import math
    A = {t: s / n for t, (s, n) in ma.items() if n >= 30}
    B = {t: s / n for t, (s, n) in mb.items() if n >= 30}

    def r_at(lag_min):
        sh = dt.timedelta(minutes=lag_min)
        xs, ys = [], []
        for t, za in A.items():
            zb = B.get(t + sh)
            if zb is not None:
                xs.append(za)
                ys.append(zb)
        if len(xs) < 30:
            return None, len(xs)
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        sxx = sum((x - mx) ** 2 for x in xs)
        syy = sum((y - my) ** 2 for y in ys)
        return (sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else None), len(xs)

    r0, n0 = r_at(0)
    best = max(((r_at(L)[0] or -9, L) for L in range(-30, 31)))
    r12p, _ = r_at(720)
    r12m, _ = r_at(-720)
    print(f"      depth r at lag 0: {r0:.3f} (n={n0} min); best r {best[0]:.3f} at lag {best[1]:+d} min;"
          f" r at +12 h {r12p if r12p is None else round(r12p, 3)}, at -12 h {r12m if r12m is None else round(r12m, 3)}")


if __name__ == "__main__":
    main()
