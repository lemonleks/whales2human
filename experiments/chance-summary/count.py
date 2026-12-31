"""Counts of the chance guide from its table of pages.

python3 -I experiments/chance-summary/count.py        (from the root, no packages, a second)

Readers 1 to 5 are the first reading of 25 December 2026, readers 6 to 9 the update of
27 December 2026 and readers from 10 on the update of 30 December 2026. `listed_by` is what the rule said when the page was first listed.
"""
import csv
import importlib.util
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "theories/current/chance-summary.md"
FIRST_READERS = {"1", "2", "3", "4", "5"}
SECOND_READERS = {"6", "7", "8", "9"}
rows = list(csv.DictReader((Path(__file__).parent / "pages.csv").open()))


def marks(part):
    scope = Counter(r["scope"] for r in part)
    return f"{scope['yes']} yes, {scope['partly']} partly, {scope['no']} no"


def listed(part):
    return ", ".join(f"{n} by {why}" for why, n in Counter(r["listed_by"] for r in part).items())


first = [r for r in rows if r["reader"] in FIRST_READERS]
later = [r for r in rows if r["reader"] in SECOND_READERS]
third = [r for r in rows if r["reader"] not in FIRST_READERS | SECOND_READERS]
read = [r for r in rows if r["scope"] != "no"]
print(f"{len(first)} pages listed: {listed(first)}")
print(f"marked: {marks(first)}; marked yes or partly, to be read in full: {len([r for r in first if r['scope'] != 'no'])}")
print(f"update: {len(later)} more pages listed: {listed(later)}; readers: {', '.join(sorted({r['reader'] for r in later}, key=int)) or 'none'}")
print(f"update marked: {marks(later)}; marked yes or partly: {len([r for r in later if r['scope'] != 'no'])}")
print(f"second update: {len(third)} more pages listed: {listed(third)}; readers: {', '.join(sorted({r['reader'] for r in third}, key=int)) or 'none'}")
print(f"second update marked: {marks(third)}; marked yes or partly: {len([r for r in third if r['scope'] != 'no'])}")
print(f"together {len(rows)} pages in the table, marked: {marks(rows)}; marked yes or partly: {len(read)}")
print("kinds among those marked yes or partly:", dict(Counter(k for r in read for k in r["kinds"].split()).most_common()))
print("folders among those marked yes or partly:", dict(Counter(r["page"].rsplit("/", 2)[-2] for r in read).most_common()))

spec = importlib.util.spec_from_file_location("select_pages", Path(__file__).parent / "select.py")
rule = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rule)
now = rule.candidates()
in_table = {r["page"] for r in rows}
print(f"the rule lists {len(now)} pages now: " + ", ".join(f"{n} by {why}" for why, n in Counter(now.values()).items()))
print("listed now but not in the table:", sorted(set(now) - in_table) or "none")
print("in the table but not listed now:", sorted(in_table - set(now)) or "none")

linked = {(PAGE.parent / x).resolve().relative_to(ROOT).as_posix() for x in re.findall(r"\]\(([^)#:]+\.md)", PAGE.read_text())}
on_guide = linked & in_table
print(f"pages of the table linked on the guide: {len(on_guide)}, marked yes or partly but not on it: {len(read) - len(on_guide & {r['page'] for r in read})}")
study = {x for x in linked if x.split("/")[0] in ("theories", "discoveries", "tools") and not x.endswith("README.md")}
print("study pages linked on the guide but not in the table:", sorted(study - in_table) or "none")
print("linked on the guide but marked no:", sorted(on_guide & {r["page"] for r in rows if r["scope"] == "no"}) or "none")
print("marked on_the_guide in the table but not linked:", sorted({r["page"] for r in rows if r["on_the_guide"]} - linked) or "none")
print("linked on the guide but not marked on_the_guide in the table:", sorted(on_guide - {r["page"] for r in rows if r["on_the_guide"]}) or "none")
