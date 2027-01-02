"""One offline check of reconstruction, diagnostic captures and numeric replay."""

import argparse
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--archive", type=Path, help="optionally also check the original inputs"
)
args = parser.parse_args()


def run(script, *argv):
    return subprocess.check_output([sys.executable, "-I", "-S", here / script, *argv])


def match(a, b):
    if a.read_bytes() != b.read_bytes():
        raise ValueError(f"{a.name} differs from {b}")


with tempfile.TemporaryDirectory() as work:
    tmp = Path(work)
    run("build.py", tmp / "portable")
    match(tmp / "portable/evidence.jsonl", here / "evidence.jsonl")
    if args.archive:
        run("build.py", tmp / "archive", "--archive", args.archive)
        for name in ("inputs.jsonl", "evidence.jsonl"):
            match(tmp / "archive" / name, here / name)
        print("68 source hashes and both reconstructed files agree")
    print(run("contrasts.py", tmp / "diffs").decode().strip())
    result = run("replay.py")
    if [int(row.split()[0]) for row in result.splitlines()] != list(range(1, 29)):
        raise ValueError("incomplete replay")
    print(
        "28 checks passed. Rebuilt evidence SHA-256",
        hashlib.sha256((tmp / "portable/evidence.jsonl").read_bytes()).hexdigest(),
    )

    for line in (here / "breakdowns.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((here / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name} checksum mismatch")
    print(run("breakdowns.py", tmp / "tables").decode().strip())
    for name in ("models", "groups", "decomposition", "superseded"):
        match(tmp / "tables" / (name + ".tsv"), here / (name + ".tsv"))
    print(run("review.py").decode().strip())
