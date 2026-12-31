from pathlib import Path
import coda_pairs as cp, csv

for v in ["original", "clicks", "s01", "sum"]:
    d = Path(v) / "data"
    a = (d / "retag.csv").read_text(encoding="utf-8-sig")
    old = {
        (int(r["line"]), int(r["other_line"]))
        for r in csv.DictReader(open(d / "pairs.csv"))
        if r["table"] == "S19A"
    }
    new = {(x["line"], y["line"]) for x, y, *_ in cp.pairs(cp.read(a))}
    b = {x["line"] for x in cp.read(a) if x["row"]["Focal"] == "1.0"}
    focal = lambda pairs: {i for x, y in pairs if x in b and y in b for i in [x, y]}
    print(v, len(old), len(new), sorted(focal(old) ^ focal(new)), flush=True)
