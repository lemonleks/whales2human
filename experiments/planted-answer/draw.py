"""The draw: all pages with a published command on S01 or S19A, in the order in which they were gone through.

  python3 /path/to/draw.py > order.txt        in the root of a checkout of f5762c9fa (it uses tools/rerun.py of that commit)

Prints place and page, 492 lines. drawn.csv holds the first 250 with the reason for each page left out.
"""
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, "tools")
import rerun as R  # noqa: E402

programs, found, _ = R.chosen(r"sperm-whale-dialogues|\bS01\b|S19A|s19a|[Rr]etag|RETAG|dswp-2014|DIALOG", "")
command = defaultdict(list)                                                # program: (page, words of the command)
for page, _, steps in R.blocks(found, programs)[0]:
    for s in steps:
        if s["id"] is not None:
            command[s["program"]].append((page, s["given"]))
names = Counter(Path(p).name for p in programs)
IN_WORDS = re.compile(r"sperm-whale-dialogues|\bS01\b|S19A|\$RETAG|retag\.csv|retagged|dswp-2014|DIALOGUES|dialogues\.csv")
IN_TEXT = re.compile(r"""sperm-whale-dialogues|dswp-2014|retagged|["'/]S01["'/]|["'/]S19A["'/]""")
reads = {f for f in command if any(IN_WORDS.search(" ".join(g)) for _, g in command[f]) or IN_TEXT.search(Path(f).read_text(errors="replace"))}
pages = []
for p in R.tracked("*.md"):
    if re.match(r"(theories/(current|failed)|discoveries)/", p) and not p.endswith("README.md"):
        text = Path(p).read_text(errors="replace")
        if any(f in text or Path(f).name in text and names[Path(f).name] == 1 or any(q == p for q, _ in command[f]) for f in reads):
            pages.append(p)
pages.sort()
random.Random(20261225).shuffle(pages)
for i, p in enumerate(pages, 1):
    print(i, p.replace("theories/", "")[:-3])
