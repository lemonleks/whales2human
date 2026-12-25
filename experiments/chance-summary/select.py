"""List the pages that may bear on the chance guide: candidates by words, before anybody reads them.

python3 -I experiments/chance-summary/select.py        (from the root, no packages, a second)

A page is a candidate if the first 700 characters of its file, in lower case, match WORDS,
or if it links one of the ANCHORS anywhere. Guides and maps are left out. The list says
nothing about what a page found. Readers decide that, see pages.csv.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FOLDERS = ("theories/failed", "theories/current", "discoveries", "tools")
LEFT_OUT = {"README.md", "pause-summary.md", "joining-summary.md", "coda-choice-summary.md", "listener-summary.md",
            "chance-summary.md", "failure-map.md", "dialect-map.md", "dive-map.md", "guide-numbers.md"}
WORDS = (r"chance comparison|false alarm|null model|\bnull\b|shuffl|rotat|permut|placebo|decoy|sham\b|surrogate"
         r"|dealt at random|moved in time|could (have )?(found|seen|detect)|planted|\bpower\b|detectable"
         r"|95% (range|interval|band)|too narrow|calibrat|jackknife|bootstrap")
ANCHORS = (r"null-bench\.md|fair-chance\.md|wearer-join-interval\.md|one-whale-ranges\.md|listener-power\.md"
           r"|date-weights\.md|dive-memory\.md")


def candidates():
    found = {}
    for folder in FOLDERS:
        for page in sorted((ROOT / folder).glob("*.md")):
            if page.name in LEFT_OUT:
                continue
            text = page.read_text(encoding="utf-8", errors="ignore")
            if re.search(WORDS, text[:700].lower()):
                found[page.relative_to(ROOT).as_posix()] = "opening"
            elif re.search(ANCHORS, text):
                found[page.relative_to(ROOT).as_posix()] = "links an anchor page"
    return found


if __name__ == "__main__":
    found = candidates()
    for page, why in found.items():
        print(f"{page},{why}")
    by = {}
    for why in found.values():
        by[why] = by.get(why, 0) + 1
    print(f"# {len(found)} candidates: " + ", ".join(f"{n} by {why}" for why, n in by.items()))
