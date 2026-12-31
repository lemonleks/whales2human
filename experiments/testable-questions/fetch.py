"""Gets each input that is not in the folder IN yet and checks its SHA-256. Counts nothing and opens no outcome.

Usage: python3 -B fetch.py IN
IN must lie outside the repository. Standard library only.
"""

import shutil
import sys
import urllib.request
from pathlib import Path

from inputs import LISTED, check

folder = Path(sys.argv[1]).resolve()
if folder.is_relative_to(Path(__file__).resolve().parents[2]):
    sys.exit("Choose a folder outside the repository.")
folder.mkdir(parents=True, exist_ok=True)
for name, (_, url) in LISTED.items():
    path = folder / name
    if not path.exists():
        # The bytes get their name only when they are right, so a broken download is never taken for an input.
        part = folder / "part" / name
        part.parent.mkdir(exist_ok=True)
        request = urllib.request.Request(url, headers={"User-Agent": "whales2human"})
        with urllib.request.urlopen(request, timeout=120) as answer, part.open("wb") as f:
            shutil.copyfileobj(answer, f)
        check(part).rename(path)
        part.parent.rmdir()
    check(path)
    print("right", name, path.stat().st_size)
