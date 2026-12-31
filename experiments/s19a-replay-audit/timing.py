import csv

with open("timing.csv", "w") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "version",
            "line",
            "tag",
            "rec",
            "bout",
            "whale",
            "start",
            "end",
            "category",
            "other_lines",
        ]
    )
    for v in ["both", "exact"]:
        rows = dict(enumerate(csv.DictReader(open("inputs/" + v + "/S19A.csv")), 2))

        def bounds(r):
            t = float(r["TsTo"])
            return t, t + float(r["Duration"])

        for i, r in rows.items():
            if i not in (3228, 3229) and i <= 3934:
                continue
            a, b = bounds(r)
            links = [
                j
                for j, s in rows.items()
                if s["Tag"] == r["Tag"]
                and s["Whale"] != r["Whale"]
                and max(a, bounds(s)[0]) < min(b, bounds(s)[1])
            ]
            w.writerow(
                [
                    v,
                    i,
                    r["Tag"],
                    r["REC"],
                    r["Bout"],
                    r["Whale"],
                    a,
                    b,
                    r["pair_category"],
                    " ".join(map(str, links)),
                ]
            )
