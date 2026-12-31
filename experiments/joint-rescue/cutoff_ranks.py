"""Recount the synthetic tails in cutoff-ranks.txt with the Python standard library."""
import argparse
from hashlib import sha256
from itertools import product
import json
from math import isfinite
from pathlib import Path

CELLS = "NF VF NL VL ND VD NS VS".split()
RUNS = [group+"-"+''.join(abc) for group, letters in (("cross", "WL"), ("Variable", "LD"), ("Mix82", "LD"))
        for abc in product(letters, repeat=3)] + ["Variable-FFF"]
HEADER = "run " + " ".join(CELLS)


def read_table(text):
    lines = iter(text.splitlines())
    assert next(lines) == HEADER
    keys = {}
    for expected in RUNS:
        run, *cells = next(lines).split()
        assert run == expected and len(cells) == 8
        keys[run] = cells
    assert next(lines) == "tail index score"
    tails = {}
    for line in lines:
        tail, index, value = line.split()
        i, s = int(index), float(value)
        assert 80000 <= i < 84000 and isfinite(s) and 0 <= s <= 1
        tails.setdefault(tail, []).append((i, s))
    assert set(tails) == set().union(*keys.values())
    for rows in tails.values():
        assert len(rows) >= 22 and len(set(i for i, _ in rows)) == len(rows)
        assert rows == sorted(rows, key=lambda x: (-x[1], x[0]))
        assert rows[-1][1] == rows[21][1]
    return {name: [tails[key] for key in cells] for name, cells in keys.items()}


def decisions(blocks):
    cut = max(rows[20][1] for rows in blocks)
    all_rows = [(c, i, s) for c, rows in zip(CELLS, blocks, strict=True) for i, s in rows]
    equal = [(c, i) for c, i, s in all_rows if s == cut]
    alarms = {(c, i) for c, i, s in all_rows if s > cut}
    return cut, equal, alarms


def recount(table):
    print("run cutoff ties counts total shared lost gained vs")
    for run, blocks in table.items():
        group = run.split("-")[0]
        base = "cross-WWW" if group == "cross" else group+"-LLL"
        cut, equal, hits = decisions(blocks)
        ref = decisions(table[base])[2]
        counts = [sum(c == cell for c, i in hits) for cell in CELLS]
        assert max(counts) <= 20
        print(run, repr(cut), equal, counts, len(hits), len(hits & ref), len(ref-hits), len(hits-ref), base)
        if run in ("cross-LLL", "Variable-DDD", "Mix82-DDD"):
            print("lost", sorted(ref-hits))
            print("gained", sorted(hits-ref))
    assert table["Variable-FFF"] == table["Variable-DDD"]


def rebuild(root):
    """Optional exact replay after the original array builders in cutoff.md."""
    import numpy as np

    def load(stem):
        return np.load(root / (stem + ".npy"), allow_pickle=False)

    def meta(stem):
        return json.loads((root / (stem + ".json")).read_text(encoding="utf-8"))

    def digest(a):
        return sha256(a.tobytes(order="C")).hexdigest()

    lines = [HEADER]
    tails = {}
    for run in RUNS:
        group, tag = run.split("-")
        if group == "cross":
            stem = "scores"+tag
            expected = meta("model"+tag[:2])["scores"][tag[2]]
        elif tag == "FFF":
            stem = "fma-fit-scores"
            expected = meta("fma-fit")["hashes"]["scores"]
        else:
            stem = "dispatch-"+group+"-"+tag
            expected = meta("dispatch-fit-"+tag[0])["hashes"][stem]
        scores = load(stem)
        assert scores.shape == (32000,) and scores.dtype == np.float64 and np.isfinite(scores).all()
        assert digest(scores) == expected
        keys, blocks = [], []
        for block in scores.reshape(8, 4000):
            boundary = np.partition(block, -22)[-22]
            rows = [(80000+int(j), float(block[j])) for j in np.flatnonzero(block >= boundary)]
            rows.sort(key=lambda x: (-x[1], x[0]))
            assert sum(s > boundary for _, s in rows) < 22 <= len(rows)
            key = tails.setdefault(tuple(rows), f"t{len(tails)+1:02}")
            keys.append(key)
            blocks.append(rows)
        cut, ties, hits = decisions(blocks)
        full = scores.reshape(8, 4000)
        assert cut == np.sort(full, axis=1)[:, -21].max()
        assert hits == {(CELLS[c], 80000+j) for c, j in zip(*np.where(full > cut))}
        assert ties == [(CELLS[c], 80000+j) for c, j in zip(*np.where(full == cut))]
        lines.append(" ".join([run]+keys))
    lines.append("tail index score")
    for rows, key in tails.items():
        lines.extend(f"{key} {i} {s!r}" for i, s in rows)
    d = ["trainD", "calD", "dispatch-Variable-DD-bins", "dispatch-Variable-DDD"]
    f = ["trainF", "calF", "fma-fit-bins", "fma-fit-scores"]
    hashes = meta("fma-fit")["hashes"]
    for field, a, b in zip(("train", "cal", "bins", "scores", "decisions"), d+[d[-1]], f+[f[-1]], strict=True):
        x, y = load(a), load(b)
        if field == "decisions":
            x, y = [s > np.sort(s.reshape(8, 4000), axis=1)[:, -21].max() for s in (x, y)]
        assert x.dtype == y.dtype and x.shape == y.shape and x.tobytes() == y.tobytes()
        assert digest(x) == digest(y) == hashes[field]
        print(field, digest(x), digest(y))
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-arrays", type=Path)
    args = parser.parse_args()
    published = Path(__file__).with_name("cutoff-ranks.txt").read_text(encoding="utf-8")
    if args.from_arrays:
        assert rebuild(args.from_arrays) == published
    recount(read_table(published))
