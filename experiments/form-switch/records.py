"""Read the pinned S19A and May annotations in place. Never export events."""

import csv
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path
from types import SimpleNamespace as Record

import xlrd

HERE = Path(__file__).resolve().parent
CUT = {"sw091a": D(6432), "sw078c": D(16346), "sw106a": D(30625)}


def group(rows, key):
    out = defaultdict(list)
    for item in rows:
        out[key(item)].append(item)
    return out


def parse(row, i):
    tag = row["Tag"]
    role = int(row["Whale"])
    s = D(row["TsTo"])
    dur = D(row["Duration"])
    n = int(row["nClicks"])
    assert role > 0 and s.is_finite() and dur.is_finite()
    delays = [D(row[f"ICI{k}"] or "0") for k in range(1, 41)]
    m = ()
    if (
        dur >= 0
        and 2 <= n <= 41
        and not any(delays[n - 1 :])
        and all(x.is_finite() and x >= 0 for x in delays)
        and abs(sum(delays) - dur) <= D(".001")
    ):
        times = list(accumulate(delays[: n - 1], initial=s))
        marks = [s] + [t for t, g in zip(times[1:], delays) if g > D(".000010")]
        if len(marks) >= 2 and all(b - a >= D(".010") for a, b in pairwise(marks)):
            m = tuple(marks)
    date = (
        datetime.strptime(
            row["Date"].replace("מרץ", "03").replace("מאי", "05"), "%d-%m-%Y"
        )
        .date()
        .isoformat()
    )
    f = int(D(row["Focal"])) if row["Focal"] else None
    lim = CUT.get(tag, D("Infinity"))
    use = (
        f == int(role == 1)
        and tag != "sw133b"
        and (s + dur <= lim if tag == "sw106a" else s >= lim or s + dur < lim)
    )
    return Record(
        i=i,
        tag=tag,
        role=role,
        s=s,
        m=m,
        e=m[-1] if m else None,
        n=len(m),
        gaps=tuple(b - a for a, b in pairwise(m)),
        date=date,
        f=f,
        wearer=row["IDN"],
        scope=(tag, row["REC"], int(row["Bout"]), s >= lim),
        use=use,
        multiple=False,
        disputed=False,
        shared=False,
        panel="S19A",
    )


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as h:
        return list(csv.DictReader(h))


def read(table, folder):
    files = {}
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        file = Path(folder) / name
        if name == "s19a.csv":
            file = Path(table)
        if name == "coda-pairs.csv":
            file = HERE.parents[1] / "tools" / name
        if sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Digest mismatch: {name}")
        files[name] = file
    assert len(files) == 15
    primary = [
        parse(row, i) for i, row in enumerate(read_csv(files.pop("s19a.csv")), 2)
    ]
    for link in read_csv(files.pop("coda-pairs.csv")):
        if link["table"] != "S19A":
            continue
        a, b = [primary[int(link[k]) - 2] for k in ("line", "other_line")]
        assert a.date == b.date and (a.tag, b.tag) == (link["tag"], link["other_tag"])
        a.multiple = b.multiple = True
        if a.f == b.f == 1:
            a.disputed = b.disputed = True
    for records in group(primary, lambda r: r.tag).values():
        times = sorted((t, r.i, r) for r in records for t in r.m)
        for (x, _, a), (y, _, b) in pairwise(times):
            if y - x <= D(".0001") and a.i != b.i:
                a.shared = b.shared = True
    links = {r.date: r.date for r in primary}
    focal = [r for r in primary if r.use and r.f == 1 and r.wearer not in ("", "0")]
    for seq in group(focal, lambda r: r.wearer).values():
        merged = {links[r.date] for r in seq}
        links = {k: min(merged) if v in merged else v for k, v in links.items()}
    for r in primary:
        r.cluster = links[r.date]
    extra = []
    for path in files.values():
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for j in range(1, sh.nrows):
            v = sh.row_values(j)
            if v[0] == "":
                continue
            marks = [D(str(t)) for t in v[4:] if t != ""]
            gaps = [b - a for a, b in pairwise(marks)]
            assert len(marks) == v[0] and v[1] in (0, 1) and min(gaps) > 0
            date = "2018-05-20" if path.stem.startswith("sw140") else "2018-05-23"
            extra.append(
                Record(
                    panel="S04",
                    date=date,
                    cluster=date,
                    tag=path.stem,
                    scope=path.stem,
                    i=j + 1,
                    role=2 - int(v[1]),
                    f=int(v[1]),
                    n=len(marks),
                    gaps=gaps,
                    s=marks[0],
                    e=marks[-1],
                    m=marks if min(gaps) >= D(".01") else (),
                    use=True,
                    disputed=False,
                )
            )
    return primary + extra


def select(rows, liberal=False):
    triples = []
    flow = defaultdict(Counter)
    for seq in group(rows, lambda r: r.tag).values():
        seq.sort(key=lambda r: (r.s, r.i))
        starts = Counter(r.s for r in seq)
        last = None
        used = set()
        for i, z in enumerate(seq):
            day = flow[z.date]
            day["rows"] += 1
            if z.f != 1:
                continue
            day["focal"] += 1
            y, last = last, z
            if not z.use or z.disputed:
                day["credit"] += 1
                continue
            x = seq[i - 1] if i else None
            if y is None or x.f != 0:
                day["prior"] += 1
                continue
            trip = y, x, z
            if not y.scope == x.scope == z.scope or any(starts[r.s] != 1 for r in trip):
                day["scope"] += 1
                continue
            if (
                any(not r.use or r.disputed or not r.m or r.n < 3 for r in trip)
                or x.n > 7
            ):
                day["form"] += 1
                continue
            before = (
                0 < x.s - y.s <= 30 and y.e < z.s if liberal else 0 < x.s - y.e <= 30
            )
            if not before or z.s - x.e < D(".35") or z.s - x.s > 8:
                day["time"] += 1
                continue
            day["kept"] += 1
            case = Record(y=y, x=x, z=z, date=z.date, cluster=z.cluster, panel=z.panel)
            triples.append(case)
            case.score = False
            if not all(4 <= r.n <= 7 for r in trip):
                continue
            day["size"] += 1
            if any(r.base is None for r in trip):
                continue
            day["scored"] += 1
            case.score = True
            ids = {r.i for r in trip}
            case.disjoint = used.isdisjoint(ids)
            if case.disjoint:
                used.update(ids)
    return triples, flow
