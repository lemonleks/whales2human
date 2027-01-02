"""Second, exact-fraction construction of the primary panel and observed gains.
Run after run.py verifies both file digests.
"""

from csv import DictReader
from collections import Counter, defaultdict
from fractions import Fraction as F
import math
import sys


def read(path):
    with open(path) as f:
        return list(DictReader(f))


def construct(source, links):
    data = {i: r for i, r in enumerate(read(source), 2)}
    ab = [
        (int(r["line"]), int(r["other_line"]), r)
        for r in read(links)
        if r["table"] == "S19A" and r["tag"][-1] + r["other_tag"][-1] == "ab"
    ]
    used = Counter(k for i, j, r in ab for k in (i, j))


    def proposal(i):
        row = data[i]
        stream = [
            (line, r)
            for line, r in data.items()
            if (r["Tag"], r["REC"]) == (row["Tag"], row["REC"])
        ]
        t = F(row["TsTo"])
        if sum(F(r["TsTo"]) == t for line, r in stream) != 1:
            return
        ready = []
        for line, r in stream:
            s = F(r["TsTo"])
            n = int(r["nClicks"])
            if not (s < t and 2 <= n <= 41):
                continue
            if row["Tag"] == "sw091a" and s < 6432 <= t:
                continue
            gaps = [F(r["ICI" + str(j)]) for j in range(1, n)]
            e = s + sum(gaps)
            if min(gaps) >= F(15, 1000) and t - e > F(205, 1000):
                ready.append((e, s, line, r["Whale"], min(8, max(n, 4))))
        ready.sort(reverse=True)
        b = row["Whale"]
        h = [q for q in ready if q[3] == b][:10]
        g = ready[:10]
        other = [q for q in g if q[3] != b]
        if h and len(g) == 10 and other:
            return h, g, other[0][3], t - h[0][0] <= 5, min(max(int(row["nClicks"]), 4), 8)


    panel, lines = [], []
    for i, j, r in ab:
        if used[i] == used[j] == 1 and int(r["part"]) == int(r["click_twice"] or 0) == 0:
            a, b = proposal(i), proposal(j)
            if a and b:
                panel.append((r["tag"][2:5], a, b))
                lines.append((i, j))
    assert Counter(row[0] for row in panel) == {"090": 87, "091": 15, "119": 21}
    return panel, lines


if __name__ == "__main__":
    panel, _ = construct(*sys.argv[1:])
    for k in (1, 2):
        vals = defaultdict(list)
        for row in panel:
            day = row[0]
            h, g, a, recent, y = row[k]
            other = [u[k][-1] for u in panel if (day == "119") != (u[0] == "119")]
            p = F(other.count(y) + 1, len(other) + 5)
            bonus = F(2) if recent else F(1, 2)
            own = (4 * p + sum(u[-1] == y for u in h) + bonus * (h[0][-1] == y)) / (
                4 + len(h) + bonus
            )
            base = 9 * own + F(sum(u[-1] == y for u in g), 10)
            expanded = g + [u for u in g if u[3] == a]
            role = 9 * own + F(sum(u[-1] == y for u in expanded), len(expanded))
            vals[day].append(math.log2(role / base))
        gain = sum(sum(v) / len(v) for v in vals.values()) / len(vals)
        assert round(gain, 8) == (0.00000548 if k == 1 else -0.00018984)
        print("verified", k, len(panel), f"{gain:+.8f}")
