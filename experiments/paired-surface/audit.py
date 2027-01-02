"""Look for a second tag credited with a T-4413 call. No response score."""
import csv
import hashlib
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "experiments/who-turns"
PRESSURE = {
    "sw090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw091a": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw091b": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
}


def pinned(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")
    return path


def rows(path, digest):
    with pinned(path, digest).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def depth(folder, tag):
    path = pinned(folder / f"sw15_{tag[2:]}prh10.mat", PRESSURE[tag])
    mat = loadmat(path, variable_names=["p", "fs"])
    if mat["fs"].item() != 10:
        raise ValueError("Check the native rate")
    p = mat["p"].ravel().copy()
    # Only the initial faults apply to these four files. See tools/s06.py.
    first = {"sw090b": 21, "sw091b": 22}.get(tag, 0)
    p[:first] = p[first]
    return p


def main(table, folder):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    score = pinned(PARENT / "score.txt",
                   "a6172b96fd4a81746800aa9e84c1dd83dc0764684c3c158f5bd7d64c58aefae4")
    q = {d: int(n) for d, n in re.findall(r"^    sw\d\d_(\d{3}) +(\d+) ",
                                          score.read_text().split("day by day")[-1], re.M)}
    assert len(q) == 7 and sum(q.values()) == 21
    when = pinned(PARENT / "when.txt",
                  "1b25eb25bbb998083bd17260315cea8a593c5e9cecb404391211edcf22bef783")
    assert "whose tag recorded the call: 9 calls while the whale is at the surface" in when.read_text()
    plan = pinned(PARENT / "plan.md",
                  "e9a50e01a6cedf51d659683391ea2b16a48652aa5387eb5e9d0b11ade3ed903e")
    assert "line 2150, a call of another whale on 090a, is line 2438" in plan.read_text()
    assert "Two of the 21 calls of question 2 are from there (lines 3753 and 3827" in plan.read_text()
    wear = rows(ROOT / "experiments/behaviour-labels/deployments.csv",
                "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    span = {"sw"+r["tag"][5:]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in wear}
    assert len(span) == len(wear) == 27  # suffixes uniquely identify these deployments
    marks = rows(table, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    pairs = rows(ROOT / "tools/coda-pairs.csv",
                 "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    tag, role, start, end = {}, {}, {}, {}
    order = defaultdict(list)
    for i, r in enumerate(marks, 2):
        tag[i], role[i] = r["Tag"].strip(), r["Focal"].strip()
        assert role[i] in ("0.0", "1.0", "")
        start[i] = float(r["TsTo"])
        end[i] = start[i] + float(r["Duration"])
        order[tag[i]].append(i)

    counts, partners = Counter(), defaultdict(set)
    for edge in pairs:
        if edge["table"] != "S19A":
            continue
        i, j = int(edge["line"]), int(edge["other_line"])
        assert (tag[i], tag[j]) == (edge["tag"], edge["other_tag"])
        assert tag[i] != tag[j] and tag[i][:-1] == tag[j][:-1]
        roles = [role[i], role[j]]
        if "" in roles:
            counts["blank"] += 1
        elif role[i] == role[j]:
            counts["both" if role[i] == "1.0" else "neither"] += 1
        else:
            counts["directed"] += 1
            b, a = (i, j) if role[i] == "0.0" else (j, i)
            partners[b].add(a)
    print("All links, directed / both credited / neither / blank:",
          *(counts[k] for k in ("directed", "both", "neither", "blank")))
    print("Directed dates before screening:", len({tag[b][2:5] for b in partners}))
    blank = {3753, 3827}
    assert all(role[i] == "" and tag[i] == "sw133b" for i in blank)
    assert not any(blank.intersection((int(e["line"]), int(e["other_line"])))
                   for e in pairs if e["table"] == "S19A")
    print("Second views of the two included blank labels: 0")

    candidates = defaultdict(list)
    for catalog in order.values():
        catalog.sort(key=lambda i: (start[i], end[i], role[i] == "1.0", i))
        for pos, b in enumerate(catalog):
            d = tag[b][2:5]
            if d not in q or b not in partners:
                continue
            # A prior row ending after this one could fall outside a tag cut.
            last = max((end[j] for j in catalog[:pos] if end[j] <= end[b]), default=0.)
            if start[b] - last >= 1800:
                candidates[d].append(b)
    print("day, published entries, candidate ceiling")
    for d, n in sorted(q.items()):
        print(d, n, min(n, len(candidates[d])))
    print("day, both worn, full wear, skip in window, B reached 200, B shallow, A shallow")
    possible, at_surface = [], 0
    for day, entries in sorted(candidates.items()):
        for b in entries:
            a, = partners[b]
            worn = full = True
            skip = False
            shallow = []
            for i in (b, a):
                x, stop = tag[i], math.ceil(end[i])
                on, off = span[x]
                worn &= on <= start[i] and stop < off
                full &= on <= start[i]-1800 and stop+1080 < off
                skip |= x == "sw091a" and start[i]-1800 <= 6432 <= stop+1080
                assert not (x == "sw091a" and start[i] <= 6432 <= stop)
                p = depth(folder, x)
                samples = p[math.ceil(10*start[i]):10*stop+1]
                assert len(p) > 10*stop and all(map(math.isfinite, samples))
                shallow.append(bool(p[10*stop] <= 22.5))
                assert min(samples) > 22.5  # also throughout each marked call
                if i == b:
                    prior = bool((p[:10*stop+1:10] >= 200).any())
            print(day, worn, full, skip, prior, *shallow)
            if prior:
                possible.append((b, a))
                at_surface += int(shallow[0])
    # The single survivor was explicitly included by the parent, not inferred.
    assert possible == [(2150, 2438)]
    print(f"Credited links in receiver sample: {len(possible)}/{sum(q.values())}. "
          f"In surface subset: {at_surface}/9.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
