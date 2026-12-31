"""Checks the SHA-256 of an input before a program reads it. Opens no outcome."""

import csv
import hashlib
import sys
from pathlib import Path

LISTED = {name: (digest, url) for digest, name, url in map(str.split, Path(__file__).with_name("inputs.sha256").read_text().splitlines())}


def check(path):
    digest, url = LISTED[path.name]
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        sys.exit(f"Wrong version: {path.name}, expected {url}")
    return path


def path(name):
    return check(Path(sys.argv[1]) / name)


def dates(source):
    """The recording date of each tag of one source, from tools/encounters.csv."""
    with path("encounters.csv").open(newline="") as f:
        return {v.split(":")[1]: r["date"] for r in csv.DictReader(f) for v in r["views"].split() if v.startswith(source + ":")}
