"""Post-score diagnostics for the linked rows. Never used to select a forecast."""

from collections import Counter, defaultdict

import duckdb
from minute import R38, R70, FIRST, LAST
from score import score, groups


def clicks_per_minute(folder):
    table = {}
    with duckdb.connect(
        ":memory:",
        config={
            "threads": 1,
            "autoinstall_known_extensions": False,
            "autoload_known_extensions": False,
        },
    ) as db:
        for site in (R38, R70):
            found = db.execute(
                """SELECT recording,whale,cast(floor(second/60.0) as int), count(*)
                FROM read_parquet(?) WHERE recording>=? and recording<? and whale>=0
                GROUP BY 1,2,3""",
                [str(folder / (site + ".parquet")), FIRST, LAST],
            ).fetchall()
            for rec, track, m, n in found:
                table[(site, rec), track, m] = n
    return table


def stress(folder, files, links, rows):
    by = defaultdict(list)
    observed = clicks_per_minute(folder)

    def equal(f, i, m):
        x = files[f].data.get(m, {}).get(i)
        return x is not None and observed.get((f, i, m), 0) == int(x["clicks"])

    count = Counter()
    kept = []
    for link, r in zip(links, rows, strict=True):
        k = r["file"]
        by[k].append(link["shift2"])
        own = all(equal(k, r["track"], m) for m in (5, 6))
        other = all(equal(k, w, 6) for w in r["ids"])
        first = equal(link["second"], link["local"], 0)
        second = equal(link["second"], link["local"], 2)
        count["own"] += own
        count["other"] += other
        count["first"] += first
        count["outcome_equal"] += second and r["post"] is not None
        if own and other and first and second and r["post"] is not None:
            kept.append(r)
    spread = {k: (max(v) - min(v)) / 2000 for k, v in by.items() if len(v) >= 2}
    bad = {k for k, d in spread.items() if d > 432}
    subgroup = [r for r in rows if r["y"] is None and r["post"] is not None]
    keys = ["H", "P", "E", "Q"]
    losses = [
        score([v for v in subgroup if v["file"] != file], "post", keys)["HP"]
        for file in groups(subgroup, "file")
    ]
    unweighted = score([dict(v, file=i) for i, v in enumerate(subgroup)], "post", keys)
    return dict(
        checking=count,
        files=len(by),
        more_than_one=len(spread),
        failed_clock=len(bad),
        max_spread_ms=max(spread.values()),
        counts_match=score(kept, "post", keys),
        clock=score([r for r in rows if r["file"] not in bad], "post", keys),
        depth_screen=score(
            [r for r in rows if r["post"] is not None and 0 <= r["post"] <= 900], "post", keys
        ),
        recovered=score(subgroup, "post", keys, True),
        recovered_equal_row=unweighted["HP"],
        recovered_omit_file=[min(losses), max(losses)],
    )
