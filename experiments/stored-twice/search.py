"""Is a stretch of recordings stored again under another date? Asked of file lists alone: name, size, MD5 of the file. No sound is read.

    python3 -I search.py score LISTS OUT       the archives of plan.md, one table line each; OUT.csv = every alarm
    python3 -I search.py test CLEARED PIPAN REPEATED      tests on lists of archives that T-2700 has cleared, on twins and on made-up lists

LISTS is a folder with *.csv.gz, one line a file: bucket/name,size,md5 (base64),last change. Needs numpy. Method and constants: plan.md."""
import collections, csv, glob, gzip, itertools, os, re, sys, time
from datetime import datetime, timedelta
from statistics import NormalDist
import numpy as np

DAY, TOL, K, LIMIT, CAP = 86400, 4096, 192, 0.68, 200_000
B = "noaa-passive-bioacoustic/"
ARCHIVES = [("PASCAL", B + "swfsc/audio/pascal/"), ("CCES", B + "swfsc/audio/cces/"), ("PIPAN, 10 kHz", B + "pifsc/audio/pipan_10/"), ("PIPAN, 200 kHz", B + "pifsc/audio/pipan_200/"),
            ("ESRF, 8 kHz", B + "jasco/", ".8000."), ("ESRF, 250 kHz", B + "jasco/", ".250000."), ("DCLDE 2015", B + "dclde/2015/"), ("DCLDE 2018", B + "dclde/2018/"),
            ("DCLDE 2022", B + "dclde/2022/"), ("DCLDE 2027", B + "dclde/2027/"), ("FLIP", B + "mbarc_flip/"), ("SHRU", B + "boem/audio/boem_ngomexpam/shru_")]
PAT = [(r"(20\d\d)(\d\d)(\d\d)[T_](\d\d)(\d\d)(\d\d)", 0), (r"(20\d\d)_(\d\d)(\d\d)_(\d\d)(\d\d)(\d\d)", 0), (r"(20\d\d)_(\d\d)_(\d\d)_(\d\d)_(\d\d)_(\d\d)", 0),
       (r"(?<!\d)(\d\d)(\d\d)(\d\d)_(\d\d)(\d\d)(\d\d)(?!\d)", 2000), (r"\.(\d\d)(\d\d)(\d\d)(\d\d)(\d\d)(\d\d)(?!\d)", 2000)]


def clock(name):
    """Seconds since 1970 from a file name, nan if there is none."""
    for p, c in PAT:
        for m in re.finditer(p, name):
            y, mo, d, h, mi, s = map(int, m.groups())
            try:
                return (datetime(y + c, mo, d) + timedelta(hours=h, minutes=mi, seconds=s) - datetime(1970, 1, 1)).total_seconds()
            except ValueError:
                pass
    return float("nan")


def load(lists, start, has=""):
    """{folder: [(clock, size, name, md5)] by clock}. FLAC only: the size of a WAV file says nothing about its sound."""
    d = collections.defaultdict(list)
    for p in sorted(glob.glob(os.path.join(lists, "*.csv.gz"))):
        for r in csv.reader(gzip.open(p, "rt")):
            if r[0].startswith(start) and has in r[0] and r[0].lower().endswith(".flac"):
                f, n = r[0].rsplit("/", 1)
                d[f].append((clock(n), int(r[1]), n, r[2]))
    return {k: sorted(v, key=lambda x: (x[0] != x[0], x[0], x[2])) for k, v in d.items()}


apart = lambda s, t: not abs(s - t) < DAY          # also when a clock is missing


def same_bytes(d):
    """Groups of files with one MD5: (same clock within a day, further apart, files left out). Files under a tenth of the middle size of their folder are left out: hardly any sound."""
    g = collections.defaultdict(list)
    tiny = 0
    for k, v in d.items():
        mid = np.median([x[1] for x in v])
        for x in v:
            if x[1] >= mid / 10:
                g[x[3], x[1]].append((x[0], k, x[2]))
            else:
                tiny += 1
    twins = [v for v in g.values() if len(v) > 1]
    far = [v for v in twins if any(apart(a[0], b[0]) for a, b in itertools.combinations(v[:50], 2))]
    return len(twins) - len(far), far, tiny


def chains(d, off=0, first=4, telling=None, part=20_000):
    """Longest runs of files that follow each other in both places, forward or backward, with sizes equal to within TOL bytes (after a shift off).
    Runs shorter than first are not seen. Returns [(length, folder a, place a, folder b, place b, direction, clock a, clock b, spread of the sizes)] or None if there are too many."""
    names = sorted(d)
    base = np.cumsum([0] + [len(d[k]) + first for k in names])
    s, t, f = np.full(base[-1], -10 ** 12, np.int64), np.full(base[-1], np.nan), np.full(base[-1], -1)
    for i, k in enumerate(names):
        a = slice(base[i], base[i] + len(d[k]))
        s[a], t[a], f[a] = [x[1] for x in d[k]], [x[0] for x in d[k]], i
    idx = np.arange(len(s) - first)
    good = idx[(f[idx] >= 0) & (f[idx + first - 1] == f[idx])]
    if telling:                                              # after the score, see after.py: only rows whose sizes say something
        good = good[np.concatenate([np.append(telling[k], np.zeros(first)) for k in names])[good + np.arange(first)[:, None]].sum(0) >= first]
    if not len(good):
        return []
    win, cell = np.stack([s[good + m] for m in range(first)], 1), 4 * TOL
    mult = np.array([pow(1_000_003, m + 1, 2 ** 61) for m in range(first)], np.uint64)
    key = lambda c: (c.astype(np.uint64) * mult).sum(1)
    kb = key(win // cell)
    o = np.argsort(kb)
    kb, out, hits = kb[o], set(), 0
    for sg in (1, -1):
        q = win[:, ::sg] + off
        for z in range(0, len(q), part):                                            # one part after the other keeps the memory small
            rows = np.arange(z, min(z + part, len(q)))
            low, side = (q[rows] - TOL) // cell, (q[rows] + TOL) // cell              # every cell that a size within TOL can lie in
            todo = [(np.arange(len(rows)), low)]
            for m in range(first):
                more = [(i[w], c[w] + (np.arange(first) == m)) for i, c in todo for w in [side[i, m] != c[:, m]] if w.any()]
                todo += more
                if len(todo) > 64:
                    todo = [(np.concatenate([i for i, _ in todo]), np.concatenate([c for _, c in todo]))]
            i, c = np.concatenate([i for i, _ in todo]), np.concatenate([c for _, c in todo])
            kq = key(c)
            lo, hi = np.searchsorted(kb, kq, "left"), np.searchsorted(kb, kq, "right")
            n = hi - lo
            hits += int(n.sum())
            if hits > 100 * CAP or len(out) > 5 * CAP:
                return None
            r = np.repeat(np.arange(len(kq)), n)
            if not len(r):
                continue
            j = o[np.repeat(lo - np.cumsum(n) + n, n) + np.arange(len(r))]
            i = rows[i[r]]
            ok = np.abs(q[i] - win[j]).max(1) <= TOL
            a, b = good[i[ok]], good[j[ok]] + (first - 1 if sg < 0 else 0)
            out.update((int(x), int(y), sg) for x, y in zip(a, b) if x != y)
    res = []
    for a, b, sg in out:
        if (a - 1, b - sg, sg) in out:
            continue
        m = 1
        while (a + m, b + sg * m, sg) in out:
            m += 1
        length = m + first - 1
        lo_b = b if sg > 0 else b - length + 1
        if f[a] == f[b] and abs(a - lo_b) < length or lo_b < a:       # a run beside itself, or the same pair seen from the other side
            continue
        res.append((length, names[f[a]], int(a - base[f[a]]), names[f[b]], int(b - base[f[b]]), sg, float(t[a]), float(t[b]), int(np.ptp(s[a:a + length]))))
    return res


def rare(v, n, near=50):
    """For the file at place n of a list: -log10 of the share of the 100 files around it whose size lies within TOL of its own."""
    w = v[max(0, n - near):n + near + 1]
    return -np.log10(np.mean([abs(x[1] - v[n][1]) <= TOL for x in w]) if len(w) > 1 else 1)


def look_chains(d):
    """(needed evidence, files in a row needed on average, share of files whose size says something (evidence 1 or more), chains apart, chains within a day). Small files of like size give very many short chance chains.
    Then only chains of 8, or of 12, are looked for. Evidence = sum of rare() over the chain, the poorer of its two places. Needed = log10(files squared) + 3, and 1 a file."""
    n = sum(map(len, d.values()))
    if n < 2:
        return 0, 0, 0, [], 0
    need = 2 * np.log10(n) + 3
    some = [rare(v, i) for v in d.values() for i in range(0, len(v), max(1, n // 2000))]
    for first in (4, 8, 12):
        r = chains(d, 0, first)
        if r is not None:
            break
    else:
        return need, -1, 0, [], 0
    good = []
    for x in r:
        e = min(sum(rare(d[x[1]], x[2] + j) for j in range(x[0])), sum(rare(d[x[3]], x[4] + x[5] * j) for j in range(x[0])))
        if e >= need and e >= x[0]:                             # files that hardly differ in size (evidence below 1 each) say nothing
            good.append(x + (round(float(e), 1),))
    far = [x for x in good if apart(x[6], x[7])]
    telling = [x for x in some if x >= 1]
    return need, max(first, int(np.ceil(need / np.mean(telling)))) if telling else -1, len(telling) / len(some), sorted(far, reverse=True), len(good) - len(far)


def would_be_found(d, need, rng):
    """Share of 300 stretches of 10, 20 and 50 files, drawn at random, whose own sizes would give enough evidence if the stretch lay somewhere a second time."""
    out = []
    for m in (10, 20, 50):
        v = [k for k in sorted(d) if len(d[k]) >= m]
        w = np.array([len(d[k]) - m + 1 for k in v], float)
        e = []
        for k in rng.choice(len(v), 300, p=w / w.sum()) if v else []:
            a = int(rng.integers(w[k]))
            e.append(sum(rare(d[v[k]], a + j) for j in range(m)))
        out.append(float(np.mean(np.array(e) >= max(need, m))) if e else 0.0)
    return out


def scores(w):
    """Normal scores of the ranks along each row, scaled so that the product of two rows is their correlation."""
    q = np.array([NormalDist().inv_cdf((i + .5) / w.shape[1]) for i in range(w.shape[1])])
    out = np.empty(w.shape, np.float32)
    np.put_along_axis(out, np.argsort(w, 1, kind="stable"), np.broadcast_to((q / np.sqrt((q ** 2).sum())).astype(np.float32), w.shape), 1)
    return out


steps = lambda s: np.diff(np.log(np.maximum(np.asarray(s, float), 1)))


def streams(d):
    """A recorder that changes between long and short files repeats a pattern of sizes. Then every p-th file makes a list of its own."""
    out = {}
    for k, v in d.items():
        x, p = steps([y[1] for y in v]), 1
        if len(x) > K and x.std() > 0:
            good = [m for m in range(2, 49) if np.corrcoef(x[:-m], x[m:])[0, 1] > .6]
            p = good[0] if good else 1
        for i in range(p):
            if v[i::p]:
                out[k + (f" every {p}th from {i + 1}" if p > 1 else "")] = v[i::p]
    return out


def traces(d, limit=LIMIT, against=None):
    """Alarms [(r, list a, place a, list b, place b, direction)] further than a day apart, comparisons made, alarms within a day, more than CAP?"""
    e = against or d
    names, out, tested, near = sorted(e), [], 0, 0
    for nb in names:                                        # one list at a time keeps the memory small
        x = steps([y[1] for y in e[nb]])
        if len(x) < K:
            continue
        w = np.lib.stride_tricks.sliding_window_view(x, K)
        tb = np.array([y[0] for y in e[nb]])
        for c0 in range(0, len(w), 20000):
            W = scores(w[c0:c0 + 20000]).T
            for na in sorted(d):
                xa = steps([y[1] for y in d[na]])
                at = np.arange(0, len(xa) - K + 1, K)
                if not len(at):
                    continue
                wa = np.stack([xa[a:a + K] for a in at])
                at, wa = at[np.ptp(wa, 1) > 1e-7], wa[np.ptp(wa, 1) > 1e-7]
                for sg in (1, -1):
                    if not len(at):
                        continue
                    r = scores(wa if sg > 0 else -wa[:, ::-1]) @ W
                    tested += r.size
                    for i, j in zip(*np.nonzero(r >= limit)):
                        a, b = int(at[i]), int(j) + c0
                        if na == nb and abs(a - b) < K:
                            continue
                        if not apart(d[na][a][0], tb[b]):
                            near += 1
                        elif len(out) < CAP:
                            out.append((float(r[i, j]), na, a, nb, b, sg))
                        else:
                            return out, tested, near, True
    return out, tested, near, False


def row(d):
    """All three looks at one archive."""
    n = sum(map(len, d.values()))
    lost = sum(x[0] != x[0] for v in d.values() for x in v)
    near, far, tiny = same_bytes(d)
    e = streams(d)
    need, row_needed, telling, ch, chnear = look_chains(e)
    tr, tested, trnear, many = traces(e)
    f10, f20, f50 = would_be_found(e, need, np.random.default_rng(5))
    long = sum(len(v) for v in e.values() if len(v) > 2 * K) / max(1, n)
    return dict(files=n, folders=len(d), no_clock=lost, tiny=tiny, same_bytes_one_day=near, same_bytes=len(far), telling_sizes=float(telling), found_10=f10, found_20=f20, found_50=f50, chains=len(ch), files_in_chains=sum(x[0] for x in ch), chains_one_day=chnear,
                in_long_lists=long, comparisons=tested, traces=len(tr), traces_one_day=trnear, too_many=many), far, ch, tr


def score(lists, out):
    alarms = []
    for i, (name, *where) in enumerate(ARCHIVES):
        t = time.time()
        d = load(lists, *where)
        r, far, ch, tr = row(d)
        if i == 0:
            print("\t".join(["archive"] + list(r) + ["seconds"]))
        print("\t".join([name] + [f"{v:.2g}" if isinstance(v, float) else str(v) for v in r.values()] + [str(round(time.time() - t))]), flush=True)
        alarms += [(name, "same bytes", len(v), "", v[0][1], v[0][2], v[1][1], v[1][2], "") for v in far]
        s = streams(d)
        alarms += [(name, "sizes", x[0], x[-1], x[1], s[x[1]][x[2]][2], x[3], s[x[3]][x[4]][2], "forward" if x[5] > 0 else "backward") for x in ch]
        alarms += [(name, "trace", K, f"{x[0]:.3f}", x[1], s[x[1]][x[2]][2], x[3], s[x[3]][x[4]][2], "forward" if x[5] > 0 else "backward") for x in sorted(tr, reverse=True)]
    with open(out, "w") as f:
        csv.writer(f, lineterminator="\n").writerows([("archive", "look", "files", "r_or_evidence", "folder_a", "first_a", "folder_b", "first_b", "direction")] + alarms)


def made_up(rng, n=4000, folders=3, copy=None):
    """Lists without a link between folders: slow loudness, a tide, ships, a share of short files. copy = 'same', 'other' (another packing) puts one stretch in again."""
    d = {}
    for i in range(folders):
        z = np.convolve(rng.normal(size=n + 50), np.exp(-np.arange(50) / rng.uniform(2, 20)), "valid")[:n]
        x = z / z.std() * rng.uniform(.02, .08) + rng.uniform(0, .03) * np.sin(np.arange(n) * 2 * np.pi / rng.uniform(30, 90) + rng.uniform(0, 6)) + (rng.random(n) < .02) * rng.exponential(.1, n)
        d[f"f{i}"] = [(1e9 + i * 4e7 + 900 * j, int(9e6 * np.exp(v)), str(j), f"{i}-{j}") for j, v in enumerate(x)]
    if copy:
        kind, m, sg = copy
        a, b = rng.integers(0, n - m, 2)
        src = [d["f0"][a + j][1] for j in range(m)][::sg]
        for j in range(m):
            o = d["f1"][b + j]
            size = src[j] + int(rng.integers(1, 4095)) if kind == "same" else int(3e6 * (src[j] / 9e6) ** .5 * np.exp(rng.normal(0, .22 * np.std(steps(src)))))
            d["f1"][b + j] = (o[0], size, o[2], o[3])
    return d


def test(cleared, pipan, repeated):
    known = {(r["file"], r["same_sound_as"]) for r in csv.DictReader(open(repeated))}
    d = load(cleared, B + "boem/")
    need, row_needed, _, ch, near = look_chains(d)
    got, wrong = set(), 0
    for m, fa, a, fb, b, sg, *_ in ch:
        for j in range(m):
            p = d[fa][a + j][2], d[fb][b + sg * j][2]
            if p in known or p[::-1] in known:
                got.add(p if p in known else p[::-1])
            else:
                wrong += 1
    print(f"T-2700's own case, {sum(map(len, d.values()))} files: evidence needed {need:.1f}, about {row_needed} files in a row. Of {len(known)} known pairs {len(got)} found, {wrong} pairs found that are not on the list")
    rest = {k: v for k, v in d.items() if "dep04_s9" not in k}
    sav = load(cleared, B + "adeon/")
    for name, e in (("Gulf without S9 of 2020", rest), ("ADEON SAV", sav)):
        r = row(e)[0]
        print(f"cleared, {name}:", {k: v for k, v in r.items()}, flush=True)
    ten, two = load(pipan, B + "pifsc/audio/pipan_10/"), load(pipan, B + "pifsc/audio/pipan_200/")
    place = lambda k: k.split("/")[-2].replace("_200", "")
    big, rs = {place(k): v for k, v in two.items()}, collections.defaultdict(list)
    for k, v in ten.items():
        o = {x[0]: i for i, x in enumerate(big.get(place(k), []))}
        for a in range(0, len(v) - K, K):
            i = [o.get(x[0]) for x in v[a:a + K + 1]]
            if None not in i and i[-1] - i[0] == K:
                w = [big[place(k)][j][1] for j in i]
                rs[place(k)].append(float((scores(steps([x[1] for x in v[a:a + K + 1]])[None]) * scores(steps(w)[None])).sum()))
    q = np.array([r for v in rs.values() for r in v])
    print(f"same recording at 10 and 200 kHz: {len(q)} pieces at {len(rs)} deployments, r median {np.median(q):.2f}, at or over {LIMIT}: {np.mean(q >= LIMIT):.0%} of pieces, at least one piece at {sum(max(v) >= LIMIT for v in rs.values())} deployments")
    r = []
    for k, v in rest.items():
        s = np.array([x[1] for x in v], float)
        n = len(s) // 2 - 1
        a, b = s[:2 * n].reshape(n, 2).sum(1), s[1:2 * n + 1].reshape(n, 2).sum(1)
        r += [float((scores(steps(a[i:i + K + 1])[None]) * scores(steps(b[i:i + K + 1])[None])).sum()) for i in range(0, n - K - 1, K)]
    print(f"cut half a file later: {len(r)} pieces, r median {np.median(r):.2f}, at or over {LIMIT}: {np.mean(np.array(r) >= LIMIT):.0%}")
    rng = np.random.default_rng(9)
    for name, copy, m in (("no copy", None, 300), ("same sound, 6 files", ("same", 6, 1), 100), ("same sound, 10 files backward", ("same", 10, -1), 100), ("same sound, 20 files", ("same", 20, 1), 100),
                          ("packed otherwise, 200 files", ("other", 200, 1), 100), ("packed otherwise, 400 files", ("other", 400, 1), 100), ("packed otherwise, 400 files backward", ("other", 400, -1), 100), ("packed otherwise, 1,000 files", ("other", 1000, 1), 100)):
        c = collections.Counter()
        for _ in range(m):
            x = row(made_up(rng, copy=copy))[0]
            c["sizes"] += x["chains"] > 0
            c["trace"] += x["traces"] > 0
            c["either"] += x["chains"] + x["traces"] + x["same_bytes"] > 0
        print(f"made-up lists, {name}: alarm by sizes {c['sizes']}, by trace {c['trace']}, by any look {c['either']} of {m}", flush=True)


if __name__ == "__main__":
    {"score": score, "test": test}[sys.argv[1]](*sys.argv[2:])
