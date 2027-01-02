"""Recreate ID 841 private window marks in memory or a fresh local file."""

import csv
import hashlib
import io
import runpy
import sys
from pathlib import Path
from unittest.mock import patch

src, retag, *out = sys.argv[1:]
for name, expected in [
    (
        "quietjoin_donor.py",
        "29dbbad3b5a6fdd2afe1dcfd6195c266817e0d761315582ae2390fd3c0ac981c",
    ),
    (
        "quietjoin_transfer.py",
        "04376c59bcf4422521a37cc5819acb7557e9b125e398d1e88fc682881c0ffee8",
    ),
]:
    if hashlib.sha256((Path(src) / name).read_bytes()).hexdigest() != expected:
        raise ValueError(name)
module = runpy.run_path(str(Path(src) / "quietjoin_donor.py"))
sys.path.insert(0, src)
import quietjoin_transfer  # noqa: F401 - load the verified module before intercepting output


class Buffer(io.StringIO):
    def __exit__(self, *args):
        return False


buf = Buffer(newline="")
with patch.dict(module["export"].__globals__, {"open": lambda *args, **kwargs: buf}):
    module["export"](retag, "windows.tsv")
payload = buf.getvalue().encode()
print(
    len(list(csv.DictReader(buf.getvalue().splitlines(), delimiter="\t"))),
    hashlib.sha256(payload).hexdigest(),
)
if out:
    with Path(out[0]).open("xb") as f:
        f.write(payload)
