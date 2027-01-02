"""Compare the fixed #5159 pairs with earlier unmarked pressure histories."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import re
import sys
import numpy as np

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E / "still-bouts"))
import score as parent

MODES = ("primary", "no-phase", "same-dive", "later-clear", "latest")


def records(root):
    pins = (E / "still-listener-coda/plan.md").read_text(encoding="utf8")
    entries = re.findall(r"`((?:S06/)?[^\s`]+\.(?:csv|mat))` \| `([a-f0-9]{64})`", pins)
    raw = (E / "still-bouts/result.txt").read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == "ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa"
    rows = [line.split() for line in raw.decode().splitlines()]
    keys, = [r[2:] for r in rows if r[:2] == ["all", "pairs"]]
    pairs = [tuple(map(int, k.split("/"))) for k in keys]
    cases = {int(r[2]): r for r in rows if r[:1] == ["case"] and r[1].startswith("sw")}
    flags = {int(r["line"]) for r in parent.table(E / "s19a-rows/rows.csv")}
    deploy = {r["tag"]: r for r in parent.table(E / "behaviour-labels/deployments.csv")}
    wanted = {cases[i][1] for pair in pairs for i in pair}
    paths = {}
    for name, digest in entries:
        if name.endswith(".csv"):
            path = root / "S19A" / name
            tag = "calls"
        else:
            path = root / name
            tag = "sw"+parent.s06.tag_of(path)[5:]
            if tag not in wanted:
                continue
        assert sha256(path.read_bytes()).hexdigest() == digest
        paths[tag] = path
    calls = {}
    for line, row in enumerate(parent.table(paths.pop("calls")), 2):
        if row["Tag"] in wanted:
            a = float(row["TsTo"])
            calls[line] = (row["Tag"], a, a+float(row["Duration"]), row["Focal"])
    assert len(pairs) == 15 and len(wanted) == len(paths) == 6
    for tag, path in sorted(paths.items()):
        full = parent.s06.tag_of(path)
        track = parent.Track(path, deploy[full])
        intervals = [(a, b) for k, a, b, _ in calls.values() if k == tag]
        subset = []
        for pair in pairs:
            if cases[pair[0]][1] != tag:
                continue
            two = []
            for role, i in enumerate(pair):
                k, _, t, f = calls[i]
                assert k == tag and float(f) == role and track.history(t) == "still"
                assert track.covered(t-30, t+30)
                z = track.at(t)
                trend, change = z-track.at(t-30), track.at(t+30)-z
                assert max(abs(trend-float(cases[i][6])), abs(change-float(cases[i][7]))) < 1e-6
                two.append((i, t, z, trend, change-trend, cases[i][4] == "1" and i not in flags))
            subset.append(two)
        yield full, track, intervals, subset


def match(tr, intervals, pairs):
    assert tr.fs == 10
    # Mask a reference if its preceding interval touches any listed coda.
    u = np.arange(120, min(int(tr.off), len(tr.z)//10)-30)
    u = u[u >= tr.on+120]
    bad = ~np.isfinite(tr.z)
    for left, right in tr.bad:
        bad[max(0, left):right+1] = True
    count = np.r_[0, np.cumsum(bad)]
    u = u[count[10*(u+30)+1] == count[10*(u-120)]]
    hist = tr.z[10*(u[:, None]+np.arange(-30, 1))]
    u = u[(hist.min(1) >= 10) & (hist.max(1) <= 400) & (np.ptp(hist, axis=1) <= 2)]
    marked = np.zeros(len(u), bool)
    later = marked.copy()
    for start, end in intervals:
        marked |= (start <= u) & (end >= u-30)
        later |= (start <= u+30) & (end > u)
    u, later = u[~marked], later[~marked]
    shallow = np.r_[0, np.cumsum(tr.z < 10)]
    early = shallow[10*u+1] > shallow[10*(u-120)]
    z = tr.z[10*u]
    trend = z-tr.z[10*(u-30)]
    for pair in pairs:
        for line, t, depth, prior, _, _ in pair:
            if not tr.covered(t-120, t):
                yield line, {mode: (0, None) for mode in MODES}
                continue
            end = int(t*10)+1
            phase = shallow[end] > shallow[int((t-120)*10)]
            base = (u < t-60) & (abs(z-depth) <= 20) & (abs(trend-prior) <= 1)
            ok = base & (early == phase)
            contiguous = (shallow[end] == shallow[10*u]) & (count[end] == count[10*u])
            costs = abs(z-depth)/20 + abs(trend-prior)
            result = {}
            for mode, mask in zip(MODES, (ok, base, ok & contiguous, ok & ~later, ok)):
                choices = np.flatnonzero(mask)
                k = None
                if len(choices):
                    j = choices[-1] if mode == "latest" else min(choices, key=lambda q: (costs[q], -u[q]))
                    k = int(u[j])
                result[mode] = len(choices), k
            yield line, result


def split(r):
    return np.array([max(-r, 0), max(r, 0)])


def summarize(rows):
    tags = defaultdict(list)
    for tag, v in rows:
        tags[tag].append(v)
    days = defaultdict(list)
    for tag, values in tags.items():
        days[tag[:-1]].append(np.mean(values, axis=0))
    return {d: np.mean(v, axis=0) for d, v in sorted(days.items())}


def fmt(v):
    return " ".join(f"{x:.6f}" for x in v)


def main(root):
    blocks = defaultdict(list)
    for tag, tr, intervals, pairs in records(root):
        selected = dict(match(tr, intervals, pairs))
        for pair in pairs:
            for mode in (*MODES, "clean"):
                if mode == "clean" and not all(v[-1] for v in pair):
                    continue
                both = []
                for role, (line, t, depth, prior, r, _) in enumerate(pair):
                    n, u = selected[line]["primary" if mode == "clean" else mode]
                    if u is None:
                        print("miss", mode, tag, line, role)
                        continue
                    rr = (tr.at(u+30)-tr.at(u))-(tr.at(u)-tr.at(u-30))
                    both.append((u, r, rr))
                    if mode == "primary":
                        print("single", tag, line, role, n, u, fmt([r, rr, *split(r)-split(rr)]))
                if len(both) == 2:
                    (a, x, p), (b, y, q) = both
                    diff = [*(split(x)-split(p)), *(split(y)-split(q)), x-y, (x-p)-(y-q)]
                    blocks[mode].append((tag, a, b, diff))
                    print("pair", mode, pair[0][0], pair[1][0], a, b, fmt(diff))
    for mode, block in blocks.items():
        days = summarize([(tag, v) for tag, _, _, v in block])
        refs = {(tag, t) for tag, a, b, _ in block for t in (a, b)}
        print("summary", mode, len(block), len(days), len(refs), fmt(np.mean(list(days.values()), axis=0)))
        if mode == "primary":
            for day, value in days.items():
                rest = [v for k, v in days.items() if k != day]
                print(day, fmt(value), "omit", fmt(np.mean(rest, axis=0)) if rest else "none")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
