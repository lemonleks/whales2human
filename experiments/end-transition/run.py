"""T-3652. Reclassify endings without changing admissible matches."""
from collections import defaultdict
from hashlib import file_digest
from pathlib import Path
import csv
import io
import sys
import zipfile

import numpy as np

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E / "slow-depth-controls"))
import audit
import score as transit

ZIP = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
PANELS = [("union", 1000), ("archive", 1000), ("union", 3000)]


def inputs(archive, supplement, clicks):
    audio, depths = audit.read(archive)
    names, t, _, _, labels, _ = audit.audit_columns(archive)
    starts = defaultdict(list)
    for name, time, label in zip(names, t, labels):
        if label in (b"BUZZ", b"RC") and np.isfinite(time):
            starts[name.decode()[5:], label.decode()].append(round(1000*time))
    with open(supplement, "rb") as f:
        assert file_digest(f, "sha256").hexdigest() == ZIP
    with zipfile.ZipFile(supplement) as z:
        text = z.read("IsojunnoMiller_2018_btab.csv").decode()
    for row in csv.DictReader(io.StringIO(text)):
        name = row["ind"]
        if name.startswith(("sw05_199", "sw17_182")):
            starts[name[5:], "btab"].append(round(float(row["sfromtot"])*1000))
    _, raw = next(transit.clicks(clicks, ["sw05_199c"]))
    marks = sorted({round(x*1e6) for x in raw[:, 0]})
    return audio, depths, starts, marks


def gap(audio, depths, starts, marks):
    end = 1000*(audio["199c"][3][152][1]-depths["199c"][2])
    i = min(range(len(marks)), key=lambda j: abs(marks[j]-end))
    left, right = marks[i:i+2]
    assert abs(left-end) <= 500000
    for kind in ("RC", "BUZZ", "btab"):
        times = [1000*x for x in starts["199c", kind]]
        counts = [sum(left+d < t < right-d for t in times) for d in (0, 1000000)]
        closest = min(times, key=lambda t: abs(t-left))
        print("gap", kind, *counts, "nearest from left (s)", round((closest-left)/1e6, 3))


def recode(graph, audio, depths, starts, source, window, verbose=False):
    out = [defaultdict(list) for _ in range(3)]
    for (a, b, rank, j, y), controls in graph.items():
        if not controls:
            continue
        runs = audio[b][3]
        age = audio[a][2][rank-1] - runs[j-1][0]

        def classify(m, ended):
            start, end = runs[m-1]
            issue = start+age
            assert ended == (0 < end-issue <= 15000)
            if not ended:
                return (0, 0, 0)
            zero = depths[b][2]
            sources = ("BUZZ", "btab") if source == "union" else ("BUZZ",)
            hits = [(kind, t) for kind in sources for t in starts[b, kind]
                    if abs(t+zero-end) <= window]
            if verbose:
                print("end", a, rank, b, j, m, end-issue,
                      sorted({kind for kind, _ in hits}),
                      "by-issue", any(t+zero <= issue for _, t in hits))
            return (1, int(bool(hits)), int(not hits))

        case = classify(j, y)
        for (tag, k), z, *_ in controls:
            assert tag == b
            control = classify(k, z)
            for graph_out, u, v in zip(out, case, control):
                graph_out[a, b, rank, j, u].append(((b, k), v))
    return out


def bounds(edges):
    n, low, _ = audit.solve(edges, -1)
    m, high, _ = audit.solve(edges, 1)
    assert m == n
    return n, low, high


def main(*args):
    audio, depths, starts, marks = inputs(*args)
    gap(audio, depths, starts, marks)
    graphs = {}
    for group in audit.GROUPS:
        g = audit.graph(audio, depths, group)
        sub = dict(audit.panels(group, g))["both"]
        print("flow", group, len(g), sum(map(bool, sub.values())), sum(map(len, sub.values())))
        if any(sub.values()):
            graphs[group] = sub
    for source, window in PANELS:
        print("panel", source, window, "all adjacent remaining")
        total = [dict() for _ in range(3)]
        for group, graph in graphs.items():
            coded = recode(graph, audio, depths, starts, source, window, True)
            print("group", group, *map(bounds, coded))
            for pool, edges in zip(total, coded):
                pool.update(edges)
            if group.startswith("199"):
                print("drop pivot", *(bounds({k: v for k, v in edges.items()
                      if k[1:4] != ("199c", 7, 153)}) for edges in coded))
        print("pooled", *map(bounds, total))
        for group in graphs:
            print("omit", group, *(bounds({k: v for k, v in edges.items()
                  if k[1] not in group.split()}) for edges in total))


if __name__ == "__main__":
    main(*sys.argv[1:])
