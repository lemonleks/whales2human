"""Recount the same adjacent starts through both partial annotation views."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
FS = 60000


def select(rows, mode):
    entries = []
    for r in rows:
        key = r["source"], r["row"]
        if r["valid" if mode == "rivals" else "confirm"] != "1":
            continue
        row = r.copy()
        if mode != "separate":
            # The later B19:12 and A16:8 are possible suffixes.
            # A16:8 fails the acoustic gate independently.
            if key == ("b19", "12"):
                continue
            if key == ("a15", "14"):
                row["b"] = "12"
            if key == ("b21", "2"):
                row["a"] = "8"
        if mode == "envelope" and r["envelope"] != "1":
            continue
        if mode == "rail-free" and r["rail"] != "0":
            continue
        entries.append(row)
    for field in ("coreA", "coreB"):
        assert all(int(x[field]) < int(y[field]) for x, y in zip(entries, entries[1:]))
    return entries


def recount(data, mode):
    n = 0
    results = []
    for a, b in [("a15", "b19"), ("a16", "b21")]:
        group = select([r for r in data if r["pair"] == a], mode)
        n += len(group)
        for k in (a, b):
            view = k[0]
            col = "core" + view.upper()

            def elapsed(i, j):
                return int(group[j][col]) - int(group[i][col])

            indices = [i for i, r in enumerate(group) if r[view] != "0"]
            links = list(zip(indices, indices[1:]))
            short = [(i, j) for i, j in links if FS // 10 <= elapsed(i, j) < 8 * FS]
            changed = [(i, j) for i, j in short if j > i + 1]
            results.append(
                (len(changed), len(short), sum(j > i + 1 for i, j in links), len(links))
            )
            if mode in ("main", "rivals"):
                for i, j in changed:
                    x, m, y = group[i], group[i + 1], group[j]
                    print(
                        k,
                        x[view],
                        y[view],
                        "via",
                        m["source"],
                        m["row"],
                        "ms",
                        round(elapsed(i, j) / 60, 3),
                        "to",
                        round(elapsed(i, i + 1) / 60, 3),
                        "levels",
                        x["side"] + y["side"],
                        "to",
                        x["side"] + m["side"],
                    )
    counts = tuple(map(sum, zip(*results)))
    print(mode, "starts", n, "changed/eligible", counts[:2], "all spacings", counts[2:])
    return (n, *counts), results


def main():
    with (HERE / "arrivals.tsv").open() as f:
        data = list(csv.DictReader(f, delimiter="\t"))
    assert len(data) == 39 and sum(int(r["confirm"]) for r in data) == 35
    for mode, expected in [
        ("main", (34, 3, 46)),
        ("rivals", (36, 5, 48)),
        ("envelope", (8, 0, 5)),
        ("rail-free", (17, 0, 14)),
        ("separate", (35,)),
    ]:
        counts, by_view = recount(data, mode)
        assert counts[: len(expected)] == expected
        if mode == "main":
            assert [v[:2] for v in by_view] == [(0, 10), (2, 8), (1, 14), (0, 14)]
            assert counts[3:] == (3, 60)
        if mode == "separate":
            assert counts[3:] == (6, 59)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
