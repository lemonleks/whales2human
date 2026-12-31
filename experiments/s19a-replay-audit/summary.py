from pathlib import Path as P
import csv, re, json, itertools, math

names = ["P1", "G1", "G2", "G3", "G4"]


def write(path, a):
    with open(path, "w") as f:
        w = csv.DictWriter(f, fieldnames=a[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(a)


rows = []
events = []
dates = []
groups = []
for file in P("studies.txt").read_text().splitlines():
    slug = file.split("/")[1]
    page = next(P("src/theories").glob("*/" + slug + ".md")).read_text()
    n = re.search(r"T-(\d+)", page)[1]
    for v in ["original", "clicks", "both", "exact", "omit"]:
        p = P("runs") / n / (v + ".json")
        j = json.loads(p.read_text())
        rs = j["results"]
        assert "CHECK_PASS" in p.with_suffix(".log").read_text()
        if v == "original":
            base = rs
        obs = []
        for k, key in enumerate(names):
            a = rs[key]
            b = base[key]
            u, i, m, pv, pos, ci = [
                a[t]
                for t in ["units", "items", "mean_stat", "p_val", "pos_units", "ci95"]
            ]
            if v == "original":
                line = next(
                    l for l in page.splitlines() if l.startswith("| **`" + key + "`")
                )
                vals = [x.strip(" `") for x in line.split("|")[-7:-1]]
                want = [
                    str(u),
                    str(i),
                    f"{m:.4f}",
                    f"{pv:.4f}",
                    f"{pos}/{u}",
                    f"[{ci[0]:.4f}, {ci[1]:.4f}]",
                ]
                if vals != want:
                    print("DIFF", n, key, vals, want)
            row = dict(
                pr=n,
                study=slug,
                version=v,
                spec=key,
                units=u,
                items=i,
                mean=m,
                p=pv,
                positive=pos,
                low=ci[0],
                high=ci[1],
                verdict=j["verdict"],
                sign_change=m * b["mean_stat"] < 0,
                cross_01=(pv < 0.01) != (b["p_val"] < 0.01),
            )
            if p.with_suffix(".dates").exists():
                dv = json.loads(p.with_suffix(".dates").read_text().splitlines()[k])
                assert len(dv) == u and abs(math.fsum(dv.values()) / u - m) < 1e-12
                for date, val in dv.items():
                    dates.append(dict(pr=n, version=v, spec=key, date=date, value=val))
                sums = [0.0]
                for val in dv.values():
                    sums = [s + val for s in sums] + [s - val for s in sums]
                pe = sum(abs(s) / u >= abs(m) - 1e-15 for s in sums) / len(sums)
                row.update(exact_p=pe)
            rows.append(row)
            obs.append(row)
            if row["sign_change"] or row["cross_01"]:
                events.append(row)
        gate = lambda col: all(
            t["units"] >= 6 and t[col] < 0.01 and t["mean"] * obs[0]["mean"] > 0
            for t in obs
        )
        assert gate("p") == (j["verdict"] == "EXPLORATORY_SIGNAL")
        groups.append(
            dict(
                pr=n,
                study=slug,
                version=v,
                verdict=j["verdict"],
                passed=sum(
                    t["units"] >= 6 and t["p"] < 0.01 and t["mean"] * obs[0]["mean"] > 0
                    for t in obs
                ),
                exact_gate=gate("exact_p") if "exact_p" in obs[0] else None,
            )
        )
write("scores.csv", rows)
write("events.csv", events)
write("verdicts.csv", groups)
if dates:
    write("daily.csv", dates)
