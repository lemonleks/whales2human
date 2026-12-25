"""Counts of the chance guide from its table of pages.

python3 -I experiments/chance-summary/count.py        (from the root, no packages, a second)
"""
import csv
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "theories/current/chance-summary.md"
rows = list(csv.DictReader((Path(__file__).parent / "pages.csv").open()))
scope = Counter(r["scope"] for r in rows)
read = [r for r in rows if r["scope"] != "no"]
print(f"{len(rows)} pages listed: " + ", ".join(f"{n} by {why}" for why, n in Counter(r["listed_by"] for r in rows).items()))
print(f"marked: {scope['yes']} yes, {scope['partly']} partly, {scope['no']} no; marked yes or partly, to be read in full: {len(read)}")
print("kinds among those read:", dict(Counter(k for r in read for k in r["kinds"].split()).most_common()))
print("folders among those read:", dict(Counter(r["page"].rsplit("/", 2)[-2] for r in read).most_common()))

linked = {(PAGE.parent / x).resolve().relative_to(ROOT).as_posix() for x in re.findall(r"\]\(([^)#:]+\.md)", PAGE.read_text())}
listed = {r["page"] for r in rows}
on_guide = linked & listed
print(f"pages of the table linked on the guide: {len(on_guide)}, marked yes or partly but not on it: {len(read) - len(on_guide & {r['page'] for r in read})}")
study = {x for x in linked if x.split("/")[0] in ("theories", "discoveries", "tools") and not x.endswith("README.md")}
print("study pages linked on the guide but not in the table:", sorted(study - listed) or "none")
print("linked on the guide but marked no:", sorted(on_guide & {r["page"] for r in rows if r["scope"] == "no"}) or "none")
print("marked on_the_guide in the table but not linked:", sorted({r["page"] for r in rows if r["on_the_guide"]} - linked) or "none")
