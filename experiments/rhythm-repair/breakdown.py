import csv, statistics

for m in ("output", "motion"):
    a, b = [
        {int(r["B"]): r for r in csv.DictReader(open(v + "/" + m + "/cases.csv"))}
        for v in ["original", "s01"]
    ]
    for group in (a.keys(), b.keys() - a.keys()):
        g = [float(b[i]["g21"]) for i in group]
        print(m, len(group), statistics.mean(g), sum(g))
        if len(g) < 20:
            for i in sorted(group, key=lambda i: float(b[i]["g21"]))[:3]:
                print(i, b[i]["tag"], b[i]["t"], b[i]["y"], b[i]["g21"])
