"""Edge cases of second_count.py; only clicks one to nine. Usage: python -I second_edges.py DATA_DIR"""
import csv, importlib.util, os, sys
s = importlib.util.spec_from_file_location("sc", os.path.join(os.path.dirname(os.path.abspath(__file__)), "second_count.py"))
sc = importlib.util.module_from_spec(s); s.loader.exec_module(sc)
root = sys.argv[1]
role = {r["tape"]: r["role"] for r in csv.DictReader(open(root + "/tapes.csv"))}
tot = {"scoring": 0, "development": 0}; per = {}
for r in csv.DictReader(open(root + "/clicks.csv")):
    if r["counted"] != "yes": continue
    t = r["table"].split("_")[0]
    d = sc.read_table(f"{root}/clicks/{r['table']}.csv.gz")
    a = sc.openings(d, sc.BASE)
    b = {(o["source"], o["t1"]) for o in sc.openings(d, {**sc.BASE, "strict_edges": True})}
    for o in a:
        if (o["source"], o["t1"]) not in b or (t == "84017"):
            print(t, "gaps ms", [round(g * 1000, 2) for g in o["gaps"]], "pace", round(o["pace"] * 1000, 3), "clean", o["clean"], "on an edge" if (o["source"], o["t1"]) not in b else "")
        n = 0  # foreign sources with at least five clicks inside the span itself
        for src, ts in d.items():
            if src != o["source"]:
                n += sum(o["t1"] - .005 <= x <= o["t9"] + .005 for x in ts) >= 5
        if n == 0:
            tot[role[t]] += 1; per[t] = per.get(t, 0) + 1
print("clean if a foreign source needs five clicks inside the span:", tot, per)
