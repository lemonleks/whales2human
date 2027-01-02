"""Check coverage via gaps, separate forecast windows from preceding history."""
from collections import defaultdict
from functools import cache
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import screen as s


def main(path):
    data, depths = s.audit.read(path)
    rows = s.minutes(path, depths)
    with s.gzip.open(path) as f:
        m = s.table.frame(f.read(235000000), s.table.AT,
                          ("Deploy", "datetime", "Session", "UPAS", "SON"))
    flags = defaultdict(list)
    for tag, t, session, u, z in zip(*(m[k] for k in ("Deploy", "datetime", "Session", "UPAS", "SON"))):
        reasons = []
        if u and u != "None":
            reasons.append("UPAS")
        if z > 0:
            reasons.append("SON")
        if session not in s.table.SILENT and not session.startswith("Post"):
            reasons.append("session")
        if reasons and tag[5:] in depths:
            flags[tag[5:]].append((round(float(t)*1000), "+".join(reasons)))
    for tag in rows:
        assert [x for x, _ in flags[tag]] == [t for t, mark, _ in rows[tag] if mark]

    # Descriptive follow-up. A shared minute flag may span many cases.
    blocks = []
    for t, _ in flags["199c"]:
        if blocks and t <= blocks[-1][1]:
            blocks[-1][1] = t+60000
        else:
            blocks.append([t, t+60000])

    def missing_ms(tag, t):
        a, b = t-360000, t+15000
        lost = 0
        for x, _, _ in rows[tag]:
            if a <= b and x <= b and x+60000 > a:
                lost += max(0, x-a)
                a = x+60000
        return lost+max(0, b-a+1)

    @cache
    def coverage(tag, t):
        lo, hi = t-360000, t+15000
        starts = np.array([a for a, _, _ in rows[tag]], dtype=np.int64)
        v = starts[(starts > lo-60000) & (starts <= hi)]
        return (len(v) > 0 and v[0] <= lo and v[-1]+60000 > hi
                and all(np.diff(v) <= 60000))

    @cache
    def hits(tags, t, back=0, pad=0):
        return tuple(sorted({tag+"-"+reason for tag in tags for start, reason in flags[tag]
                             if t-back-pad-60000 < start <= t+15000+pad}))

    def classify(records, tags, pair, issue):
        if not all(coverage(tag, issue) for tag in pair):
            return None
        baseline = all(ok for tag in pair for a, _, ok in records[tag]
                       if issue-420000 < a <= issue+15000)
        return baseline, bool(hits(tuple(tags), issue, 360000))

    for g in s.audit.GROUPS:
        tags = tuple(g.split())
        age = s.audit.graph(data, depths, g)
        graph = {k: v for k, v in dict(s.audit.panels(g, age))["both"].items() if v}
        if not graph:
            continue
        first = min((start, tag, r) for tag in tags for start, r in flags[tag])
        print("group", g, "first tag and fields", *first[1:])
        before = defaultdict(list)
        for key, links in age.items():
            a, b, rank, j, y = key
            t = data[a][2][rank-1]
            if t+15000 >= first[0] or not all(coverage(h, t) for h in (a, b)):
                continue
            for row in links:
                k = row[0][1]
                runs = data[b][3]
                c = t+runs[k-1][0]-runs[j-1][0]
                if all(coverage(h, c) for h in (a, b)):
                    before[key].append(row)
        print("age before cases and matches", len(before), s.audit.solve(before, 1)[0])
        pools = s.screens(data, rows, g, graph, verbose=False)
        assert pools == s.screens(data, rows, g, graph, classify, False)
        extra = {name: defaultdict(list) for name in
                 ("zero", "sixty", "pair-local", "both-local-flags", "both-short-flags", "pad13")}
        for key, links in graph.items():
            a, b, rank, j, y = key
            t = data[a][2][rank-1]
            print("issue", a, rank, b, j, y, "short", hits(tags, t), "full", hits(tags, t, 360000))
            if "199c" in tags:
                print("199c blocks", j, [(i+1, (r-l)//60000) for i, (l, r) in enumerate(blocks)
                                         if t < r and t+15000 >= l])
            if b == "182a" and j == 163:
                print("163 possible controls", [r[0][1] for r in links])
            for row in links:
                k = row[0][1]
                runs = data[b][3]
                c = t+runs[k-1][0]-runs[j-1][0]
                if b == "199c" and j == 153:
                    print("199c control blocks", [(i+1, (r-l)//60000) for i, (l, r) in enumerate(blocks)
                                                   if c < r and c+15000 >= l])
                    print("control", k, "short", hits(tags, c), "full", hits(tags, c, 360000))
                missing = [(label, tag, missing_ms(tag, at)) for label, at in (("case", t), ("control", c))
                           for tag in (a, b) if not coverage(tag, at)]
                if missing:
                    print("missing", a, rank, b, j, k, missing)
                    continue
                for name, scope, back, pad in (("zero", tags, 0, 0), ("sixty", tags, 60000, 0),
                                               ("pair-local", (a, b), 360000, 0),
                                               ("pad13", tags, 0, 13000)):
                    if not any(hits(scope, at, back, pad) for at in (t, c)):
                        extra[name][key].append(row)
                for name, back in (("both-local-flags", 360000), ("both-short-flags", 0)):
                    if all(hits(tags, at, back) for at in (t, c)):
                        extra[name][key].append(row)
        for name in ("before", "local", "same", *extra):
            edges = pools[name] if name in pools else extra[name]
            n, low, high = s.check.verify(edges)
            for sign, expected in ((-1, low), (1, high)):
                _, diff, chosen = s.audit.solve(edges, sign)
                y = sum(key[-1] for key in chosen)
                z = sum(v[1] for v in chosen.values())
                assert y-z == expected == diff
                print(name, n, sign, "ends", y, z)


if __name__ == "__main__":
    main(sys.argv[1])
