"""Reviewer's own program, written from the text of plan.md. It does not import search.py.

    python3 -I check.py LISTS part ...     parts: bytes sizes trace cross planted (default: all)      Needs numpy and scipy.
    python3 -I check.py cleared CLEARED REPEATED      the size look on T-2700's own case and on the lists it has cleared
    python3 -I check.py row LISTS                     the one row that the size look raises, file by file
    python3 -I check.py decoy LISTS [collection ...]  added at the revision of 25 December 2026: how many such rows come up by chance
    python3 -I check.py more LISTS SECOND             added at the revision: side facts quoted on the page. SECOND = lists of the second bucket (list.py)

Differences from the scorer: rows of like sizes are found with a k-d tree on whole rows, with no limit on the number of chance rows, so nothing can break off.
A file can add at most log10(101) = 2.004 of evidence, so no row shorter than needed/2.004 files can count: that is the shortest row looked for.
`cross` also compares the collections with each other, by bytes, sizes and trace, which plan.md does not do."""
import collections, csv, glob, gzip, os, re, sys
from datetime import datetime, timezone
from statistics import NormalDist
import numpy as np
from scipy.spatial import cKDTree

TOL, DAY, K, R = 4096, 86400, 192, .68
CLEARED = [("Gulf", "boem/audio/boem_ngomexpam/rockhopper/", ""), ("ADEON SAV", "adeon/audio/sav/", "")]
COLL = [("PASCAL", "swfsc/audio/pascal/", ""), ("CCES", "swfsc/audio/cces/", ""), ("PIPAN, 10 kHz", "pifsc/audio/pipan_10/", ""), ("PIPAN, 200 kHz", "pifsc/audio/pipan_200/", ""),
        ("ESRF, 8 kHz", "jasco/", ".8000."), ("ESRF, 250 kHz", "jasco/", ".250000."), ("DCLDE 2015", "dclde/2015/", ""), ("DCLDE 2018", "dclde/2018/", ""),
        ("DCLDE 2022", "dclde/2022/", ""), ("DCLDE 2027", "dclde/2027/", ""), ("FLIP", "mbarc_flip/", ""), ("SHRU", "boem/audio/boem_ngomexpam/shru_", "")]
SHAPE = re.compile(r"(?<!\d)(?:(20\d\d)[_-]?|(\d\d))(\d\d)_?(\d\d)[T_]?(\d\d)_?(\d\d)_?(\d\d)(?!\d)")


def clock(name):
    """The last thing in the name that reads as a date and time."""
    best = float("nan")
    for m in SHAPE.finditer(name):
        try:
            best = datetime(int(m[1] or "20" + m[2]), *map(int, m.groups()[2:]), tzinfo=timezone.utc).timestamp()
        except ValueError:
            pass
    return best


def load(folder, COLL=COLL):
    """{collection: {folder: (clock, size, names, md5)}}, each folder by the clock"""
    d = {c[0]: collections.defaultdict(list) for c in COLL}
    for p in sorted(glob.glob(os.path.join(folder, "*.csv.gz"))):
        with gzip.open(p, "rt") as f:
            for r in csv.reader(f):
                path = r[0].split("/", 1)[1]
                if not path.lower().endswith(".flac"):
                    continue
                for c, start, has in COLL:
                    if path.startswith(start) and has in path:
                        q, n = path.rsplit("/", 1)
                        d[c][sys.intern(q)].append((clock(n), n, int(r[1]), r[2]))
                        break
    out = {}
    for c in d:
        out[c] = {}
        for q in sorted(d[c]):
            v = sorted(d[c][q])
            out[c][q] = np.array([x[0] for x in v]), np.array([x[2] for x in v], float), [x[1] for x in v], [x[3] for x in v]
    return out


def split(dd):
    """Lists of files that follow each other; every p-th file apart where the sizes repeat after p files (plan, look 3). [(folder, clock, size, names)]"""
    out = []
    for q, (t, s, n, *_) in dd.items():
        x, p = np.diff(np.log(np.maximum(s, 1))), 1
        if len(x) > K and x.std() > 0:
            p = next((m for m in range(2, 49) if np.corrcoef(x[:-m], x[m:])[0, 1] > .6), 1)
        out += [(q, t[i::p], s[i::p], n[i::p]) for i in range(p) if len(s[i::p])]
    return out


def evidence(s):
    p = np.concatenate([np.full(50, np.nan), s, np.full(50, np.nan)])
    out = np.empty(len(s))
    for a in range(0, len(s), 10000):
        w = np.lib.stride_tricks.sliding_window_view(p, 101)[a:a + 10000]
        out[a:a + 10000] = -np.log10((np.abs(w - s[a:a + 10000, None]) <= TOL).sum(1) / (~np.isnan(w)).sum(1))
    return out


def rows_alike(lists, off=0):
    """Every row of like sizes with enough evidence in both places: [(files, evidence, list a, place a, list b, place b, direction, days apart)], evidence needed, shortest row.
    With off (added at the revision, for `decoy`) the second size must be off bytes larger, to within the same 4,096: then no row can be a copy."""
    n = sum(len(x[1]) for x in lists)
    need = 2 * np.log10(n) + 3
    w = int(np.ceil(need / np.log10(101)))
    s, t, e, own, at = [], [], [], [], []
    for i, (q, tt, ss, _) in enumerate(lists):
        s += [ss, [-1e12 - i * 1e6]]                          # a stop between lists that is like nothing else
        t += [tt, [np.nan]]
        e += [evidence(ss), [0]]
        own += [np.full(len(ss) + 1, i)]
        at += [np.arange(len(ss) + 1)]
    s, t, e, own, at = map(np.concatenate, (s, t, e, own, at))
    c = np.concatenate([[0], np.cumsum(e)])
    first = np.flatnonzero((own[:len(s) - w + 1] == own[w - 1:]) & (s[w - 1:] >= 0))
    win = np.stack([s[first + j] for j in range(w)], 1)
    ask = first[c[first + w] - c[first] >= w / 2]             # a row with 1 a file must hold such a piece
    asked = np.stack([s[ask + j] for j in range(w)], 1)
    tree, good = cKDTree(win, leafsize=32, balanced_tree=False), {}
    for sg in (1, -1):
        for z in range(0, len(ask), 2000):
            hit = tree.query_ball_point(asked[z:z + 2000, ::sg] + off, TOL, p=np.inf)
            m = np.array([len(h) for h in hit])
            if m.sum() == len(m) and sg > 0 and not off:                  # each row finds only itself
                continue
            a, b = np.repeat(ask[z:z + 2000], m), first[np.concatenate([np.asarray(h, int) for h in hit])] if m.sum() else np.empty(0, int)
            a, b = a[a != b] if sg > 0 else a, b[a != b] if sg > 0 else b
            if sg < 0:
                b = b + w - 1                                 # partner of a's first file
            if not len(a):
                continue
            lo, hi, open_ = np.zeros(len(a), int), np.full(len(a), w), np.ones(len(a), bool)
            while open_.any():                                # to the left
                i = np.flatnonzero(open_)
                x, y = a[i] - lo[i] - 1, b[i] - sg * (lo[i] + 1)
                ok = (x >= 0) & (y >= 0) & (y < len(s))
                ok[ok] = np.abs(s[x[ok]] + off - s[y[ok]]) <= TOL
                ok &= (own[np.maximum(x, 0)] == own[a[i]]) & (own[np.clip(y, 0, len(s) - 1)] == own[b[i]]) & (s[np.maximum(x, 0)] >= 0)
                lo[i[ok]] += 1
                open_[i[~ok]] = False
            open_[:] = True
            while open_.any():                                # to the right
                i = np.flatnonzero(open_)
                x, y = a[i] + hi[i], b[i] + sg * hi[i]
                ok = (x < len(s)) & (y >= 0) & (y < len(s))
                ok[ok] = np.abs(s[x[ok]] + off - s[y[ok]]) <= TOL
                ok &= (own[np.minimum(x, len(s) - 1)] == own[a[i]]) & (own[np.clip(y, 0, len(s) - 1)] == own[b[i]]) & (s[np.minimum(x, len(s) - 1)] >= 0)
                hi[i[ok]] += 1
                open_[i[~ok]] = False
            x, m = a - lo, lo + hi
            y0 = b - lo if sg > 0 else b - hi + 1
            ev = np.minimum(c[x + m] - c[x], c[y0 + m] - c[y0])
            for i in np.flatnonzero((ev >= need) & (ev >= m)):
                if own[x[i]] == own[y0[i]] and abs(x[i] - y0[i]) < m[i]:
                    continue                                  # a row beside itself
                k = (x[i], y0[i], m[i], sg) if off else (min(x[i], y0[i]), max(x[i], y0[i]), m[i], sg)
                p, q = k[0], k[1] if sg > 0 else k[1] + m[i] - 1
                good[k] = int(m[i]), float(ev[i]), int(own[p]), int(at[p]), int(own[q]), int(at[q]), sg, abs(t[p] - t[q]) / DAY
    return sorted(good.values(), reverse=True), need, w


def normal(w):
    q = np.array([NormalDist().inv_cdf((i + .5) / K) for i in range(K)])
    o, out = np.argsort(w, 1, kind="stable"), np.empty(w.shape, np.float32)
    np.put_along_axis(out, o, np.broadcast_to((q / np.sqrt((q * q).sum())).astype(np.float32), w.shape), 1)
    return out


def trace(ask, all_):
    """Pieces of 192 changes of `ask` against every place of `all_`: [(r, list a, place a, list b, place b, direction, days apart)]"""
    ch = lambda s: np.diff(np.log(np.maximum(s, 1)))
    P, who = [], []
    for i, (q, t, s, _) in enumerate(ask):
        x = ch(s)
        for a in range(0, len(x) - K + 1, K):
            if np.ptp(x[a:a + K]) > 1e-7:
                P.append(x[a:a + K]); who.append((i, a))
    out, tried = [], 0
    if not P:
        return out, tried
    P, who = np.array(P), np.array(who)
    F, B = normal(P), normal(-P[:, ::-1])
    for j, (q, t, s, _) in enumerate(all_):
        x = ch(s)
        if len(x) < K:
            continue
        W = np.lib.stride_tricks.sliding_window_view(x, K)
        for z in range(0, len(W), 5000):
            N = normal(W[z:z + 5000]).T
            for sg, M in ((1, F), (-1, B)):
                for y in range(0, len(M), 1000):
                    r = M[y:y + 1000] @ N
                    tried += r.size
                    for u, v in zip(*np.nonzero(r >= R)):
                        (i, a), b = who[u + y], int(v) + z
                        same = ask[i][0] == q and ask[i][3][0] == all_[j][3][0]
                        if not (same and abs(a - b) < K):
                            out.append((float(r[u, v]), int(i), int(a), j, b, sg, abs(ask[i][1][a] - t[b]) / DAY))
    return out, tried


def main(folder, *parts):
    parts = parts or ("bytes", "sizes", "trace", "cross", "planted")
    d = load(folder)
    print("Files", {c: sum(len(v[1]) for v in d[c].values()) for c in d}, "in all", sum(len(v[1]) for c in d for v in d[c].values()))
    print("Names without a clock", sum(int(np.isnan(v[0]).sum()) for c in d for v in d[c].values()), flush=True)
    if "bytes" in parts:
        print("\nBYTES. Groups of files with one MD5 and size, all collections together, small files included")
        g, kinds = collections.defaultdict(list), collections.Counter()
        for c in d:
            for q, (t, s, n, m) in d[c].items():
                mid = np.median(s)
                for i in range(len(s)):
                    g[m[i], s[i]].append((c, q, n[i], t[i], s[i] < mid / 10))
        for k, v in g.items():
            if len(v) > 1:
                kind = ("across collections" if len({x[0] for x in v}) > 1 else "in " + v[0][0]) + (", small" if any(x[4] for x in v) else "") + (", over a day apart" if max(x[3] for x in v) - min(x[3] for x in v) >= DAY else ", within a day")
                kinds[kind] += 1
                if kinds[kind] <= 3:
                    print("  ", kind, int(k[1]), "bytes", len(v), "files:", *[x[2] for x in v[:3]])
        print("  counts:", dict(kinds), flush=True)
        g.clear()
    for c in d:                                                # the checksums are not needed any more
        for q in d[c]:
            d[c][q] = d[c][q][:3]
    lists = {c: split(d[c]) for c in d}
    if "sizes" in parts:
        print("\nSIZES, whole look of the plan without any break-off\ncollection\tneeded\tshortest row\trows over a day apart\twithin a day")
        for c in d:
            r, need, w = rows_alike(lists[c])
            print(c, f"{need:.1f}", w, sum(not x[7] < 1 for x in r), sum(x[7] < 1 for x in r), sep="\t", flush=True)
            for x in r[:5]:
                print("  ", x[0], f"{x[1]:.1f}", lists[c][x[2]][3][x[3]], lists[c][x[4]][3][x[5]], x[6], f"{x[7]:.2f} days")
    if "trace" in parts:
        print("\nTRACE\ncollection\tcompared\talarms over a day apart\tdifferent pairs of stretches\twithin a day")
        for c in d:
            r, tried = trace(lists[c], lists[c])
            far = [x for x in r if not x[6] < 1]
            uniq = {(frozenset(((x[1], round(x[2] / K)), (x[3], round(x[4] / K)))), x[5]) for x in far}
            print(c, tried, len(far), len(uniq), len(r) - len(far), sep="\t", flush=True)
            if far:
                H = lambda x, end=0: lists[c][x[3]][1][x[4] + end] / 3600 % 24
                h = [abs((lists[c][x[1]][1][x[2]] / 3600 % 24 - H(x, K if x[5] < 0 else 0) + 12) % 24 - 12) for x in far]
                print(f"   within an hour of the same time of day: {sum(q <= 1 for q in h)} of {len(h)} (chance 1 in 12); all at Palmyra: {all('palmyra' in lists[c][x[i]][0] for x in far for i in (1, 3))}")
                print("   pieces that raise most alarms:", collections.Counter(lists[c][x[1]][3][x[2]] for x in far).most_common(4))
            for x in sorted((x for x in r if x[6] < 1), reverse=True)[:4]:
                print("   within a day:", f"{x[0]:.2f}", lists[c][x[1]][3][x[2]], lists[c][x[3]][3][x[4]], x[5])
    if "cross" in parts:
        al = [(c,) + x for c in d for x in lists[c]]
        flat = [x[1:] for x in al]
        r, need, w = rows_alike(flat)
        print(f"\nCROSS. All collections in one: evidence needed {need:.1f}, shortest row {w}; rows over a day apart {sum(not x[7] < 1 for x in r)}, within a day {sum(x[7] < 1 for x in r)}", flush=True)
        for x in r[:10]:
            print("  ", x[0], f"{x[1]:.1f}", al[x[2]][0], flat[x[2]][3][x[3]], al[x[4]][0], flat[x[4]][3][x[5]], x[6], f"{x[7]:.2f} days")
        r, tried = trace(flat, flat)
        n = collections.Counter((" | ".join(sorted((al[x[1]][0], al[x[3]][0]))), "over a day apart" if not x[6] < 1 else "within a day") for x in r)
        print("   trace:", tried, "comparisons")
        for k, v in sorted(n.items()):
            print("     ", *k, v, sep="\t")
        for x in sorted((x for x in r if al[x[1]][0] != al[x[3]][0] and not x[6] < 1), reverse=True)[:12]:
            print("     ", f"{x[0]:.2f}", flat[x[1]][3][x[2]], flat[x[3]][3][x[4]], x[5], f"{x[6]:.2f} days")
    if "planted" in parts:
        print("\nPLANTED. 20 stretches written over 20 other places, sizes moved by -4,094 to 4,094 bytes, half backward. Found = at least half of the files joined\ncollection\t10 files\t20 files\twrong rows")
        rng = np.random.default_rng(77)
        for c in d:
            res, wrong = [], 0
            for m in (10, 20):
                e = {q: (v[0], v[1].copy(), v[2]) for q, v in d[c].items()}
                ks = [q for q in e if len(e[q][1]) >= m]
                p = np.array([len(e[q][1]) for q in ks], float)
                busy, true, tries = {q: np.zeros(len(e[q][1]), bool) for q in ks}, [], 0
                while len(true) < 20 and tries < 5000:
                    tries += 1
                    qa, qb = (ks[i] for i in rng.choice(len(ks), 2, p=p / p.sum()))
                    a, b = (int(rng.integers(len(e[q][1]) - m + 1)) for q in (qa, qb))
                    if busy[qa][a:a + m].any() or busy[qb][b:b + m].any() or qa == qb and abs(a - b) < m or abs(e[qa][0][a] - e[qb][0][b]) < DAY:
                        continue
                    busy[qa][a:a + m] = busy[qb][b:b + m] = True
                    o = np.arange(b, b + m)[::1 if len(true) % 2 else -1]
                    e[qb][1][o] = d[c][qa][1][a:a + m] + rng.integers(-4094, 4095, m)
                    true.append({frozenset(((qa, e[qa][2][a + j]), (qb, e[qb][2][o[j]]))) for j in range(m)})
                L, got = split(e), [0] * len(true)
                for x in rows_alike(L)[0]:
                    f = {frozenset(((L[x[2]][0], L[x[2]][3][x[3] + j]), (L[x[4]][0], L[x[4]][3][x[5] + x[6] * j]))) for j in range(x[0])}
                    hit = [len(f & q) for q in true]
                    got = [g + h for g, h in zip(got, hit)]
                    wrong += not any(hit)
                res.append(f"{sum(g >= m / 2 for g in got)} of {len(true)}")
            print(c, *res, wrong, sep="\t", flush=True)


def cleared(folder, repeated):
    d = load(folder, CLEARED)
    known = {frozenset((r["file"], r["same_sound_as"])) for r in csv.DictReader(open(repeated))}
    for name, e in (("Gulf", d["Gulf"]), ("Gulf without S9 of 2020", {q: v for q, v in d["Gulf"].items() if "dep04_s9" not in q}), ("ADEON SAV", d["ADEON SAV"])):
        L = split(e)
        r, need, w = rows_alike(L)
        far = [x for x in r if not x[7] < 1]
        p = {frozenset((L[x[2]][3][x[3] + j], L[x[4]][3][x[5] + x[6] * j])) for x in far for j in range(x[0])}
        print(name, sum(len(v[1]) for v in e.values()), "files: rows over a day apart", len(far), "within a day", len(r) - len(far), f"needed {need:.1f}; known pairs found", len(p & known), "of", len(known), "others", len(p - known), flush=True)


def row(folder):
    """The one row of like sizes, file by file, and the 8 kHz files of the same two recorders nearest to the same minutes."""
    d = load(folder)
    g = lambda c, a: next(v for q, v in d[c].items() if a in q)
    (ta, sa, na, _), (tb, sb, nb, _) = g("ESRF, 250 kHz", "stn16_amar384.9"), g("ESRF, 250 kHz", "stn17_amar383.9")
    (ua, xa, *_), (ub, xb, *_) = g("ESRF, 8 kHz", "stn16_amar384.1"), g("ESRF, 8 kHz", "stn17_amar383.1")
    i, j, ea, eb = na.index("AMAR384.9.20151005T070345Z.flac"), nb.index("AMAR383.9.20151212T220759Z.flac"), evidence(sa), evidence(sb)
    print("file a\tbytes\tfile b\tbytes\ta - b\tevidence a\tevidence b\t8 kHz bytes a - b\tof b")
    for m in range(14):
        a, b = i + m, j - m
        p, q = xa[np.abs(ua - ta[a]).argmin()], xb[np.abs(ub - tb[b]).argmin()]
        print(na[a], int(sa[a]), nb[b], int(sb[b]), int(sa[a] - sb[b]), f"{ea[a]:.2f}", f"{eb[b]:.2f}", int(p - q), f"{(p - q) / q:.1%}", sep="\t")
    print(f"evidence {ea[i:i + 14].sum():.1f} and {eb[j - 13:j + 1].sum():.1f}")
    print("evidence of its pieces of 8 files, place a:", *[f"{ea[k:k + 8].sum():.1f}" for k in range(i, i + 7)])


def decoy(folder, *which):
    """How many rows come up by chance? The look at sizes again, asking for sizes that differ by 10,000, 20,000 ... 100,000 bytes. A copy cannot answer that.
    At a shift each two places are asked twice (a larger than b, b larger than a), so half of the count is compared with the real look."""
    d = load(folder)
    print("\nDECOY. Rows over a day apart when sizes must differ by a fixed step\ncollection\tno step\t" + "\t".join(str(i * 10000) for i in range(1, 11)) + "\tmean of the ten, halved")
    for c in which or d:
        L = split({q: v[:3] for q, v in d[c].items()})
        n = [sum(not x[7] < 1 for x in rows_alike(L, i * 10000)[0]) for i in range(11)]
        print(c, *n, f"{np.mean(n[1:]) / 2:.2f}", sep="\t", flush=True)


def more(folder, second):
    """Side facts that the result page quotes: split folders, the size look without the split, times of day at Palmyra, clocks before 2004, the second bucket."""
    d = load(folder)
    print("\nMORE. Folders whose sizes repeat after p files, so that every p-th file makes a list of its own\ncollection\tfolder\tp\tfiles")
    cut = {}
    for c in d:
        n = collections.Counter(x[0] for x in split({q: v[:3] for q, v in d[c].items()}))
        for q, p in n.items():
            if p > 1:
                cut.setdefault(c, []).append(q)
                print(c, q.split("/")[-2], p, len(d[c][q][1]), sep="\t")
    for c in cut:
        r, need, w = rows_alike([(q, *v[:3]) for q, v in d[c].items()])
        print(f"the look at sizes in {c} without the split: rows over a day apart {sum(not x[7] < 1 for x in r)}, within a day {sum(x[7] < 1 for x in r)}", flush=True)
    L = [v[0] for q, v in d["PIPAN, 200 kHz"].items() if "palmyra" in q and len(v[0]) > K + 1]
    a, b = (np.concatenate([t[:len(t) - K - 1:step] for t in L]) / 3600 % 24 for step in (K, 1))
    print(f"Palmyra at 200 kHz: of all pairs of a piece and a place, {np.mean([np.mean(np.abs((b - x + 12) % 24 - 12) <= 1) for x in a]):.3f} start within an hour of the same time of day")
    for c in d:
        for q, v in d[c].items():
            i = np.flatnonzero(v[0] < 1072915200)
            if len(i):
                print("clock before 2004:", c, q.split("/")[-2], [v[2][j] for j in i], "next file", v[2][i[-1] + 1])
    a = {(n, s, m) for v in d["DCLDE 2022"].values() for n, s, m in zip(v[2], v[1], v[3])}
    b = {(r[0].rsplit("/", 1)[1], float(r[1]), r[2]) for p in glob.glob(os.path.join(second, "*.csv.gz")) for r in csv.reader(gzip.open(p, "rt")) if r[0].endswith(".flac")}
    print(f"DCLDE 2022: {len(a)} files, second bucket {len(b)}, same name, size and MD5 {len(a & b)}, only in the second", sorted(x[0] for x in b - a))
    place = lambda n: re.sub("[^a-z]", "", re.split(r"\d{6}_\d{6}|\d{8}", n.lower())[0])[:4]
    starts = collections.defaultdict(set)
    for v in d["PIPAN, 200 kHz"].values():
        for t, n in zip(v[0], v[2]):
            starts[t].add(place(n))
    print("PIPAN: files at 10 kHz with a file at 200 kHz of the same start and the same first four letters of the name:", sum(place(n) in starts.get(t, ()) for v in d["PIPAN, 10 kHz"].values() for t, n in zip(v[0], v[2])))


if sys.argv[1] == "row":
    row(sys.argv[2])
elif sys.argv[1] == "more":
    more(*sys.argv[2:])
elif sys.argv[1] == "decoy":
    decoy(*sys.argv[2:])
elif sys.argv[1] == "cleared":
    cleared(*sys.argv[2:])
else:
    main(*sys.argv[1:])
