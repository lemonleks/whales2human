"""Recount the pinned public use log and Table 6, without following any links."""
import argparse
from fractions import Fraction
from hashlib import sha1
from pathlib import Path
import re

SNAPSHOT = "f7f8be5f6cc9a1edc5a2a65b158a0cf1ef59a5df"
BLOB = "5dd74b46746371ce960fbc054bf5ceceea6c71dc"


def ledger(path):
    data = path.read_bytes()
    # Git blob identity. Refuse a different revision or line-ending conversion.
    if sha1(b"blob %d\0" % len(data) + data).hexdigest() != BLOB:
        raise SystemExit("Use the pinned SOURCES.md with original LF line endings.")
    lines = data.decode("utf-8").split("\n")
    headings = [s.split()[1] for s in lines if s.startswith("## S")]
    rows = [s for s in lines[12:4321] if s.startswith("|")]
    prs, depth, clicks = set(), set(), set()
    parsed = 0
    for row in rows:
        cells = row.split("|", 4)
        match = re.search(r"/pull/(\d+)", cells[2])
        if not match:
            continue
        parsed += 1
        pr = int(match.group(1))
        prs.add(pr)
        if "(#s06-depth-and-posture)" in cells[4]:
            depth.add(pr)
        if "(#s19a-retagged-deployment)" in cells[4]:
            clicks.add(pr)
    assert len(headings) == len(set(headings)) == 618
    assert (len(rows), parsed, len(prs)) == (4305, 4296, 4167)
    assert (len(depth), len(clicks), len(depth & clicks)) == (888, 1448, 698)
    print("Source headings, use rows, rows with PR, unique PRs:",
          len(headings), len(rows), parsed, len(prs))
    print("Direct links by PR, S06, S19A, both:",len(depth),len(clicks),len(depth & clicks))


def hawaii():
    # Lammers et al. (2015), HRC EAR, Table 6, sperm whale row, report p. 22.
    tp, fp, fn, tn = 67, 62, 191, 1038
    npos, nneg, flagged = tp+fn, tn+fp, tp+fp
    assert (npos+nneg, npos, nneg, flagged) == (1358, 258, 1100, 129)
    assert [round(Fraction(a,b), 2) for a,b in ((tp,flagged),(tp,npos),(tn,nneg))] == [
        Fraction(52,100), Fraction(26,100), Fraction(94,100)]
    for name, a, b in (("Recall",tp,npos), ("Miss rate",fn,npos),
                       ("False positives among reference negatives",fp,nneg),
                       ("False positives among flagged files",fp,flagged)):
        print(f"{name}: {a}/{b} = {100*a/b:.2f}%")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help=f"SOURCES.md from {SNAPSHOT}")
    ledger(parser.parse_args().snapshot)
    hawaii()
