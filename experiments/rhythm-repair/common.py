from pathlib import Path
import csv, subprocess, sys


def load(v, m):
    r = {int(a["B"]): a for a in csv.DictReader(open(f"{v}/{m}/cases.csv"))}
    return r


for m in ["output", "motion"]:
    a, b = map(lambda v: load(v, m), ["original", "s01"])
    both = a.keys() & b.keys()
    assert all((a[i]["tag"], a[i]["t"]) == (b[i]["tag"], b[i]["t"]) for i in both)
    print(
        m,
        len(both),
        len(a.keys() - both),
        len(b.keys() - both),
        "new appended",
        sum(i > 3934 for i in b.keys() - both),
        "changed A",
        sum(a[i]["A"] != b[i]["A"] for i in both),
        "changed Y",
        sum(a[i]["y"] != b[i]["y"] for i in both),
    )
    for v, r in [("original", a), ("s01", b)]:
        print(
            v,
            "without 3230",
            sum(float(x["g21"]) for i, x in r.items() if i != 3230) / (len(r) - 1),
        )
        p = Path(v)
        src = (
            (p / "run.py")
            .read_text()
            .split("for i, v in enumerate(r):\n    for key, p in zip")[0]
        )
        assert src.endswith('show("main", r)\n')
        src = src.replace("out = Path(mode)", 'out = Path("common")').replace(
            'show("main", r)',
            f"""show("common", [item for item in r if item["B"] in {sorted(both)}])""",
        )
        (p / f"common_{m}.py").write_text(src)
        print(
            subprocess.check_output(
                [sys.executable, "-I", f"common_{m}.py", "data", m], cwd=v, text=True
            ).splitlines()[-1]
        )
