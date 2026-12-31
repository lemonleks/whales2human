"""Compare actual row identities of the two completed reconstructions, in memory only."""

from pathlib import Path
import argparse
from math import isclose
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rebuild import source, independent_pairs
from recheck import rebuild_values, independently_link
from minute import read, sample, fit, check_files
from linkage import clocks, link
from challenge import pairs
from score import blocks


def compare(repo, folder):
    check_files(repo, folder)
    alt, depths, lengths, _ = source(repo)
    estimates, _ = rebuild_values(alt)
    alternate, counts = independently_link(folder, estimates, lengths)
    files = read(repo)
    rows = sample(files)
    fit(rows)

    def label(r):
        return r["file"], r["m"], r["track"]

    assert len(alt) == len(rows) == len(set(map(label, rows)))
    for r in rows:
        idx = label(r)
        z = alt[idx]
        assert sorted(z["peers"]) == r["ids"]
        assert [z["prior"], z["now"], z["y"]] == [r["prev"], r["now"], r["y"]]
        if r["day"] >= "2019":
            for model, expect in estimates[idx].items():
                assert isclose(r[model], expect, abs_tol=1e-8, rel_tol=0)
    primary, links = link(files, rows, clocks(folder))
    key_map = {label(r["row"]): (r["second"], r["local"]) for r in links}
    assert key_map == alternate and len(key_map) == len(links)
    for file, track in key_map.values():
        for m in [0, 2]:
            assert files[file].depth(track, m) == depths.get((file, m, track))
    assert primary["candidate_issues"] == counts["candidate_issues"]
    lookup = blocks(r["day"] for r in rows if r["day"] >= "2019")
    x = pairs(
        [dict(r, block=lookup[r["day"]]) for r in rows if r["day"] >= "2019"], files, "y", True
    )
    index = {
        (r["file"], r["slot"], *r["ids"]): r
        for r in independent_pairs(alt)
        if r["file"][1] >= "2019"
    }
    assert len(x) == len(index) == 3166
    for p in x:
        ref = index.pop((p["file"], p["m"], p["src"], p["dst"]))
        assert ref["y"] == (p["left"], p["right"])
        assert abs(p["external"] - float(ref["outside"])) < 1e-8
        assert abs(p["A"] - float(ref["cross"])) < 1e-8
    assert not index
    print(
        len(rows),
        "issue keys and peer sets,",
        len(estimates) * 4,
        "estimates,",
        len(links),
        "paired recorder IDs and",
        len(x),
        "external-source pairs agree",
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("parquet", type=Path)
    args = parser.parse_args()
    compare(args.repo, args.parquet)
