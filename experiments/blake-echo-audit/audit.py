"""Retrospective Blake audit. Run from a clean checkout with assertions enabled."""
import argparse
import itertools
import statistics
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
E = HERE.parent
PIN = "9d359f3acc23e6c5b003edc1489df3cf0dbfdd4c"
PARENT = E / "unmarked-blake"
sys.path.insert(0, str(PARENT))
import source  # #5229 validates the roster and hashes of its detector dependencies
from source import links, probe, read

FS = links.FS
MS = FS // 1000
CAL = source.prior.CAL["384"]
MAIN = "transfer last median mean trend mirror".split()
TIMES = ("transfer", "early", "late")
SETTINGS = {"nominal": (0, 4), "lean-5": (-5, 4), "lean+5": (5, 4),
            "lag2": (0, 2), "lag6": (0, 6)}
SHIFTS = (0, -20, 20)


def verify():
    files = [PARENT / name for name in (
        "hits.csv", "proposals.csv", "withheld.csv", "views.csv", "marks.csv",
        "source.py", "roster.py", "inputs.sha256")]
    files += [E / "whale-minutes/moved.csv", E / "neither-day/rebuild.py"]
    for path in files:
        name = path.relative_to(E.parent).as_posix()
        data = subprocess.check_output(["git", "show", f"{PIN}:{name}"], cwd=E.parent)
        assert data == path.read_bytes().replace(b"\r\n", b"\n"), name


def index(name, fields):
    rows = read(PARENT / name)
    by_key = {tuple(r[f] for f in fields): r for r in rows}
    assert len(by_key) == len(rows), name
    return by_key


def doubled(p, end, wave):
    if not end:
        return False
    anchor = int(p["t4"])
    d = int(p["next_w"]) - int(p["w4"])
    gap = int(end) - anchor
    h = statistics.median(np.diff([int(p[f"t{i}"]) for i in range(5)]))
    if abs(d-h)*5 > h or abs(gap-2*h)*5 > 2*h:
        return False
    for m in TIMES:
        if int(wave[m]["near"]):
            return False
        for edge in (-64, 64):
            left = int(p[m]) + edge - anchor
            if any(5*abs(side-h) > 2*h for side in (left, gap-left)):
                return False
    return True


def select():
    keys = ["target", "t4"]
    proposals = index("proposals.csv", keys)
    refs = index("withheld.csv", keys)
    hits = index("hits.csv", keys + ["method"])
    assert refs.keys() == {k for k, p in proposals.items() if p["transfer"]}
    assert hits.keys() == {(*k, m) for k, p in proposals.items()
                           for m in MAIN + ["early", "late", "reverse"] if p[m]}
    gaps, unlisted = {}, {}
    for k, ref in refs.items():
        p = proposals[k]
        wave = {m: hits[(*k, m)] for m in MAIN + ["early", "late"]}
        for m, row in wave.items():
            assert row["center"] == p[m] and row["hit"] in ("0", "1")
            assert int(row["near"]) == (abs(int(row["nearest"])-int(p[m])) <= 64)
        q = int(p["t4"]) + int(p["next_w"]) - int(p["w4"])
        assert [int(p[m]) for m in TIMES] == [q, q-1920, q+1920]
        case = p, ref["reference"], wave
        if doubled(*case):
            gaps[k] = case
        if all(wave[m]["near"] == "0" for m in MAIN):
            unlisted[k] = case
    assert Counter(k[0][0] for k in gaps) == {"R": 24, "F": 1}
    assert Counter(k[0][0] for k in unlisted) == {"R": 109, "F": 12}
    used = {k[0] for k in gaps}
    grouped = defaultdict(list)
    for k, case in gaps.items():
        grouped[k[0]].append(("gap", case))
    for k, case in unlisted.items():
        if k[0] not in used:
            grouped[k[0]].append(("other", case))
    return grouped


def fit(y, peak):
    """Force one delay fit at the archived peak, bypassing power and spacing."""
    # Same Hann window, six cross-correlations and local quadratic refinement
    # as adeon/lander.py. Zero-padding evaluates the 1/16-sample lag grid.
    L = links.lander
    z = y[:, peak-24:peak+72] * np.hanning(96).astype("f4")
    f = np.fft.rfft(z, 256)
    en = np.linalg.norm(z, axis=1)
    if not np.all(en > 0):
        return None
    tau = []
    for i, j in L.PAIRS:
        cross = f[j] * f[i].conj()
        base = np.argmax(np.fft.irfft(cross)[np.arange(-9, 10)]) - 9
        cross[-1] *= 0.5
        r = np.fft.irfft(cross, 4096)[16*base + np.arange(-16, 17)] * 16
        if r.max() / (en[i]*en[j]) <= 0.4:
            return None
        b = int(np.clip(r.argmax(), 1, 31))
        l, c, h = r[b-1:b+2]
        den = l - 2*c + h
        adj = np.clip(0.5*(l-h)/den, -1, 1) if den else 0
        tau.append(base + (b-16+adj)/16)
    v = -(L.PINV @ tau) * (L.C / FS)
    err = np.sqrt(np.mean((tau + L.DELTA @ v * (FS/L.C))**2))
    u = CAL["T"] @ v.astype("f4").astype(float)
    norm = np.linalg.norm(u)
    if err < 0.5 and 0.4 < np.linalg.norm(v) < 1.6 and abs(norm-1) < 0.12:
        return u/norm
    return None


def vertical(day, change):
    moves = [row for row in read(E / "whale-minutes/moved.csv")
             if row["recorder"] == "BLE2018-384" and row["from"] <= day.replace("-", "")]
    row = max(moves, key=lambda r: r["from"])
    a, b = np.deg2rad([float(row["lean"])+change, float(row["toward"])])
    return np.array([np.sin(a)*np.cos(b), np.sin(a)*np.sin(b), np.cos(a)])


def compatible(az, el, direction):
    a, e = direction
    return (abs((az-a+180) % 360 - 180) <= 6) & (el <= e-5)


def flag(t, az, el, left, right, tol):
    # No waveform, witness or recovered peak enters this function.
    candidates = []
    for b in (left, right):
        dt = t[b]-t
        window = (dt >= 15*MS) & (dt <= 600*MS)
        if t[b] < 600*MS or not np.isfinite(az[b]+el[b]) or not np.isfinite((az+el)[window]).all():
            return "unknown", None
        candidates.append(np.flatnonzero(window & compatible(az, el, (az[b], el[b]))))
    pairs = [(i, j) for i, j in itertools.product(*candidates)
             if i != j and abs((t[left]-t[i])-(t[right]-t[j])) <= tol*MS]
    if len(pairs) != 1:
        return ("multiple" if pairs else "none"), None
    return "unique", pairs[0]


def match(t, az, el, left, right, pair, peak, direction, tol):
    i, j = pair
    lag = (t[left]-t[i]+t[right]-t[j])/2
    center = peak - lag
    pad = (20+tol)*MS
    if center-pad < 0 or center+pad >= 180*FS:
        return None
    allowed = t < peak
    allowed[[left, right, i, j]] = False
    aligned = compatible(az, el, direction) if direction is not None else np.zeros_like(allowed)
    counts = []
    partner_lags = []
    for shift in SHIFTS:
        window = allowed & (abs(t-center-shift*MS) <= tol*MS)
        counts.append((int(window.any()), int((window & aligned).any())))
        if shift == 0:
            partner_lags = sorted((peak - int(x)) / MS for x in t[window & aligned])
    return partner_lags, tuple(zip(*counts))


def measure(cache, name, cases):
    raw, _ = source.decode(cache, name, fetch=True)
    marks = links.detect(raw, CAL, 0)
    t = marks.t
    assert source.flac.digest(t.astype("<i8")) == source.EXPECTED[name]["times_sha256"]
    day = source.VIEWS[name]["date"]
    check = probe.Probe(raw, 0)
    up = {d: vertical(day, d) for d in (-5, 0, 5)}
    angles = {d: links.lander.azel(marks.u, u) for d, u in up.items()}
    for group, (p, end, wave) in cases:
        prev, anchor = int(p["t3"]), int(p["t4"])
        a, b = t.searchsorted([prev, anchor])
        assert (t[a], t[b]) == (prev, anchor)
        pairs = [(group, a, b)]
        if group == "gap":
            c = t.searchsorted(int(end))
            assert t[c] == int(end)
            pairs = [("gap", b, c), ("history", a, b)]
        hit, delta = check.score(int(p["transfer"]), marks.v[[a, b]].mean(0))[:2]
        assert (hit, delta) == (int(wave["transfer"]["hit"]), int(wave["transfer"]["delta"]))
        peak = int(p["transfer"])+delta
        u = fit(check.y, peak) if hit else None
        if u is None:
            quality = "invalid" if hit else "miss"
        else:
            quality = "in" if u @ marks.u[b] >= links.CONE else "off"
        for setting, (d, tol) in SETTINGS.items():
            az, el = angles[d]
            direction = None
            if quality == "in":
                direction = tuple(x[0] for x in links.lander.azel(u[None], up[d]))
            for sample, left, right in pairs:
                status, pair = flag(t, az, el, left, right, tol)
                timing = aligned = (0, 0, 0)
                lags = None
                if pair and hit:
                    result = match(t, az, el, left, right, pair, peak, direction, tol)
                    if result is None:
                        status = "unknown"
                    else:
                        observed, (timing, aligned) = result
                        i, j = pair
                        lags = ((int(t[left])-int(t[i])) / MS, (int(t[right])-int(t[j])) / MS, observed)
                yield dict(sample=sample, panel=name[0], date=day, key=(name, anchor),
                           setting=setting, flag=status, quality=quality, lags=lags, timing=timing,
                           aligned=aligned, votes=tuple(int(wave[m]["hit"]) for m in TIMES))


def sums(rows, field):
    return tuple(sum(r[field][i] for r in rows) for i in range(3))


def describe(rows):
    hits = [r for r in rows if r["votes"][0]]
    unique = [r for r in hits if r["flag"] == "unique"]
    print("n, transfer, early, late", len(rows), *sums(rows, "votes"))
    for label, subset in (("all hits", hits), ("flagged hits", unique)):
        print(label, len(subset), "fit", sorted(Counter(r["quality"] for r in subset).items()))
    print("flag n transfer early late")
    for status in ("none", "unique", "multiple", "unknown"):
        group = [r for r in rows if r["flag"] == status]
        if group:
            print(status, len(group), *sums(group, "votes"))
    print("timing", *sums(rows, "timing"), "aligned", *sums(rows, "aligned"))
    for row in unique:
        if row["aligned"][0]:
            print("match", row["key"][0], "two input lags and observed lag(s) in ms", row["lags"])
    print("date n transfer early late flagged_hits aligned minus20 plus20")
    dates = sorted({r["date"] for r in rows})
    deletions = []
    for d in dates:
        sub = [r for r in rows if r["date"] == d]
        print(d, len(sub), *sums(sub, "votes"), sum(r["date"] == d for r in unique), *sums(sub, "aligned"))
        keep = [r for r in hits if r["date"] != d]
        if keep:
            y, e, l = sums(keep, "aligned")
            deletions.append((y/len(keep), (y-max(e, l))/len(keep)))
    print("undefined deletions", len(dates)-len(deletions))
    for label, values in zip(("fraction", "advantage"), zip(*deletions)):
        print(label, round(min(values), 5), round(max(values), 5))
    if len(deletions) != len(dates) or len({r["date"] for r in hits if r["aligned"][0]}) < 2:
        return "inconclusive"
    y, e, l = sums(rows, "aligned")
    return "descriptive excess" if y > max(e, l) and min(d for _, d in deletions) > 0 else "no excess"


def report(data):
    for panel in ("R", "F"):
        for sample in ("gap", "history", "other"):
            rows = [r for r in data if (r["panel"], r["sample"]) == (panel, sample)]
            print(panel, sample, "cuts", len({r["key"][0] for r in rows}))
            print("decision", describe([r for r in rows if r["setting"] == "nominal"]))
            print("setting flagged_hits timing minus20 plus20 aligned minus20 plus20")
            matches = []
            for setting in SETTINGS:
                group = [r for r in rows if r["setting"] == setting]
                matches.append({r["key"] for r in group if r["aligned"][0]})
                print(setting, sum(r["flag"] == "unique" and r["votes"][0] for r in group),
                      *sums(group, "timing"), *sums(group, "aligned"))
            print("same match at every setting", len(set.intersection(*matches)))


def main():
    if not __debug__ or sys.byteorder != "little":
        raise SystemExit("Use little-endian Python with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    args = parser.parse_args()
    cache = args.cache.resolve()
    if cache.is_relative_to(E.parent) or (cache / "clips").resolve().is_relative_to(E.parent):
        parser.error("Keep audio outside the checkout")
    verify()
    grouped = select()
    (cache / "clips").mkdir(exist_ok=True, parents=True)
    rows = []
    for name, cases in sorted(grouped.items()):
        rows.extend(measure(cache, name, cases))
    print("verified cuts", len(grouped))
    report(rows)


if __name__ == "__main__":
    main()
