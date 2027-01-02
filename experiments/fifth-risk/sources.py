"""Only admit the three pinned releases. Return every sheet in source order."""
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRAIN = "S01/sperm-whale-dialogues.csv"
OLDER = "S82R/Results.xlsx"


def check(root):
    pins = {
        TRAIN: "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
        OLDER: "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29",
    }
    manifest = HERE.parent / "paired-opening.sha256"
    for line in manifest.read_text().splitlines():
        if line.endswith(".xls"):
            digest, label = line.split()
            pins[label] = digest
    sheets = sorted(k for k in pins if k.endswith(".xls"))
    if len(sheets) != 33 or not all(k.startswith("Remote/CETI") for k in sheets):
        raise ValueError("Check the remote workbook inventory")
    for label, digest in pins.items():
        if sha256((root / label).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{label} differs from the specified release")
    return [root / label for label in sheets]
