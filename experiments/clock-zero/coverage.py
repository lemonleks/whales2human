"""Follow-up using only the published crosswalk's line membership."""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from pathlib import Path
from runpy import run_path
import sys


def main(source):
    here = Path(__file__).parent
    a = run_path(str(here / "audit.py"))
    b = run_path(str(here / "check.py"))
    rows = a["read"](source, a["A"])
    dates = {r["tag"]:r["date"] for r in a["read"](a["KEY"],a["K"])}
    with redirect_stdout(StringIO()):
        slots = a["inventory"](rows, dates)
    independent = b["triples"](rows, dates)
    # The run scan visits recordings in source order. The edge scan
    # visits them lexically. Compare multisets without reordering B1..B3.
    assert slots.keys() == independent.keys()
    for tag in slots:
        assert Counter(slots[tag]) == Counter(map(tuple, independent[tag])), tag
    assert len(rows[0:218]) == 218 and all(r["Tag"] == "sw061b" for r in rows[:218])
    data = []
    for tag, triples in slots.items():
        for triple in triples:
            t, u, v = [Fraction(rows[i]["TsTo"]) for i in triple]
            dev = abs((v-u)-(u-t))*1000
            linked = sum(2 <= i+2 <= 219 for i in triple)
            data.append((dates[tag], dev, linked))
    best = min(d for _,d,_ in data)
    assert len(data) == 17 and best == Fraction("21.9")
    print("sample triples zero one two three")
    for group, subset in (("all",data), ("March_2",[x for x in data if x[0]=="2015-03-02"]),
                          ("minimum",[x for x in data if x[1]==best])):
        c = Counter(x[2] for x in subset)
        print(group, len(subset), *(c[i] for i in range(4)))
    candidates = [d for _,d,n in data if n == 3]
    print("closest fully linked ms",float(min(candidates)) if candidates else "none")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Pass S19A.csv with assertions enabled")
    main(Path(sys.argv[1]))
