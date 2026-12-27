"""What the witnesses say of each row, in one table: the columns more_even_than to gemini_hears of buzzes.csv, and controls.csv with the moments that they were held against

    python3 witnesses.py    reads what ear-of-a-model/even.py, ear-of-a-model/ear.py, own-echo/echo.py and two-recorders/both.py have written"""

import csv
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "ear-of-a-model"))
import ear  # noqa: E402

NEW = "counts set_up more_even_than click_every_ms delay_match other_recorder astra_hears gemini_hears".split()


def hears(r):
    """What a model with ears says of this place"""
    r = r | dict(buzzes=[tuple(map(float, q.split("-"))) for q in r["buzzes_s"].split()])
    return r["answer"] if r["answer"] != "buzz" else "buzz" if ear.hit(r) else "buzz elsewhere"


rows, moments, heard = ear.table(HERE / "buzzes.csv"), ear.table(HERE / "ear-of-a-model" / "moments.csv"), ear.table(HERE / "ear-of-a-model" / "heard.csv")
even = {r["buzz"]: r for r in ear.table(HERE / "ear-of-a-model" / "even.csv")}
both = ear.table(HERE / "two-recorders" / "both.csv")
echoes = ear.table(HERE / "own-echo" / "echoes.csv") + ear.table(HERE / "own-echo" / "try.csv")
said = {(r["who"], r["moment"]): r for r in heard if r["which"] in ("all", "pilot")}
of = {(r["kind"], r["buzz"]): r for r in moments}
echo = {(r["kind"], r["buzz"]): r for r in echoes}
other = {r["buzz"]: r for r in both if r["kind"] == "row"}
ears = lambda m: {f"{name}_hears": hears(m | said[who, m["moment"]]) if (who, m["moment"]) in said else "" for name, who in (("astra", "astra"), ("gemini", "neon"))}
for r in rows:
    m, e, o = of["row", r["buzz"]], even[r["buzz"]], other.get(r["buzz"])
    # one row stands for each sound in the counts of evenness and of the ears. What a row had served to set up it does not count for
    r |= dict(counts=m["stands"], set_up=" ".join(name for name, yes in (("ears", m["pilot"]), ("recorder", o and o["set_up"]), ("echo", echo["row", r["buzz"]]["set_up"])) if yes))
    r |= dict(more_even_than=e["more_even_than"], click_every_ms=e["every_ms"] if float(e["more_even_than"]) >= .95 else "", delay_match=echo["row", r["buzz"]]["own"], other_recorder="" if not o else o["both"] or "no") | ears(m)
old = [k for k in rows[0] if k not in NEW]
order = old[:old.index("lot")] + NEW + old[old.index("lot"):]
with open(HERE / "buzzes.csv", "w", newline="") as f:
    o = csv.DictWriter(f, order, lineterminator="\n")
    o.writeheader()
    o.writerows(rows)
at = lambda m: f"{float(m['starts_s']) + float(m['mark_s']):.2f}"
controls = [dict(witness="ears", buzz=m["buzz"], second_in_recording=at(m), set_up=m["pilot"]) | ears(m) for m in moments if m["kind"] == "empty" and m["stands"]]  # no row near
controls += [dict(witness="echo", buzz=r["buzz"], second_in_recording=r["second"], set_up=r["set_up"], delay_match=r["own"]) for r in echoes if r["kind"] != "row" and r["own"]]  # usual clicks
controls += [dict(witness="recorder", buzz=r["buzz"], second_in_recording=r["second"], set_up=r["set_up"], other_recorder=r["both"] or "no") for r in both if r["kind"] != "row"]  # usual clicks
with open(HERE / "controls.csv", "w", newline="") as f:
    o = csv.DictWriter(f, ["witness", "buzz", "second_in_recording", "set_up", "delay_match", "other_recorder", "astra_hears", "gemini_hears"], lineterminator="\n")
    o.writeheader()
    o.writerows(sorted(controls, key=lambda r: (r["witness"], r["buzz"], float(r["second_in_recording"]))))
