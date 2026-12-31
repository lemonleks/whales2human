import csv, math, json, statistics as st, collections as co, itertools as it
from pathlib import Path

cut = {int(x["line"]) for x in csv.DictReader(open("rows.csv")) if " " in x["clicks"]}


def day(r):
    d, m, y = r["Date"].replace("/", "-").split("-")
    return d.zfill(2) + "-" + {"מרץ": "03", "מאי": "05"}.get(m, m).zfill(2) + "-" + y


uncertain = {
    v: {
        int(r["line"])
        for r in csv.DictReader(open("timing.csv"))
        if r["version"] == v
        and not r["other_lines"]
        and r["category"] in ("overlap_pair", "reverse_overlap_pair")
    }
    for v in ["both", "exact"]
}
for v in [
    "original",
    "clicks",
    "both",
    "exact",
    "omit",
    "first_only",
    "no_cut",
    "minus3228",
    "only3228",
    "filter_both",
    "filter_exact",
    "minus3960",
    "minus3961",
]:
    raw = list(
        csv.DictReader(
            open(
                "inputs/"
                + (
                    "both"
                    if v
                    in [
                        "first_only",
                        "no_cut",
                        "minus3228",
                        "only3228",
                        "minus3960",
                        "minus3961",
                    ]
                    else v.removeprefix("filter_")
                )
                + "/S19A.csv",
                encoding="utf-8-sig",
            )
        )
    )
    cnt = co.Counter((day(r), r["Tag"]) for r in raw)
    tags = {
        d: min((t for dt, t in cnt if dt == d), key=lambda t: (-cnt[d, t], t))
        for d, t in cnt
    }
    data = co.defaultdict(lambda: [[], []])
    for i, r in enumerate(raw, 2):
        if v.startswith("filter_") and i in uncertain[v[7:]] and i > 3934:
            continue
        if v == "minus3960" and i == 3960 or v == "minus3961" and i == 3961:
            continue
        if (
            v == "minus3228"
            and i in (3960, 3961)
            or v == "only3228"
            and 3934 < i < 3960
        ):
            continue
        if v in ["first_only", "no_cut"] and (i > 3934 or (v == "no_cut" and i in cut)):
            continue
        d = day(r)
        kind = r["pair_category"].removeprefix("reverse_")
        if r["Tag"] != tags[d] or kind not in ["overlap_pair", "non_overlap_pair"]:
            continue
        values = [float(r["IPI" + str(k)] or 0) for k in range(1, 41)]
        vals = [x for x in values if 2 <= x <= 9]
        if vals:
            data[d][int(kind == "non_overlap_pair")].append(st.median(vals))
    a = {
        d: math.log(st.median(x) / st.median(y))
        for d, (x, y) in data.items()
        if min(len(x), len(y)) >= 3
    }
    if v not in [
        "first_only",
        "no_cut",
        "minus3228",
        "only3228",
        "filter_both",
        "filter_exact",
        "minus3960",
        "minus3961",
    ]:
        b = json.loads(Path("runs/4200/" + v + ".dates").read_text().splitlines()[0])
        assert set(a) == set(b) and all(abs(a[d] - b[d]) < 1e-12 for d in a)
    p = sum(
        abs(math.fsum(x)) >= abs(math.fsum(a.values())) - 1e-14
        for x in it.product(*[(x, -x) for x in a.values()])
    ) / 2 ** len(a)
    print(
        v,
        len(a),
        sum(len(x) + len(y) for d, (x, y) in data.items() if d in a),
        st.mean(a.values()),
        p,
    )
