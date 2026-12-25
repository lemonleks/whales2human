"""T-2265 again with other names for the kinds of coda. Written after the score, so exploratory.

python3 -I kinds.py S19A.csv S06_DIR > results/kinds.txt     # uses score.py of this folder unchanged
rhythm: the kind of T-2265. split: quick codas of five clicks (under 0.55 s) apart, the rule of @makifag in #2742.
phase helps last, phase helps full: what the phase saves with the last coda only and with all older codas.
listed: the type names in the table (guy_coda_type). tree: its second list (decision_tree_coda_type).
"""
import csv
import importlib.util
import pathlib
import sys
from collections import Counter

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

rows = S.calls(sys.argv[1])
names = {}
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    if r["Focal"] == "1.0":
        names.setdefault((r["Tag"][2:].lstrip("0"), float(r["TsTo"])), []).append((r["guy_coda_type"], r["decision_tree_coda_type"]))
d = S.dives(sys.argv[2], {r["tag"] for r in rows})
for r in rows:
    (r["listed"], r["tree"]), = names[r["tag"], r["t"]]
    r["state"] = S.phase(d[r["tag"]], r["t"])
    r["rhythm"] = r["kind"]
    r["split"] = r["kind"] + ("q" if len(r["g"]) == 4 and sum(r["g"]) < .55 else "")
assert all(r["state"] for r in rows)
lay, states = S.Layout(rows), sorted({r["state"] for r in rows})
state = np.array([states.index(r["state"]) for r in rows])
print(len(lay.tgt), "codas on", len(lay.days), "days. Bits saved by the codas before the last one, by day, 95% interval over days")
mix = Counter((r["rhythm"], r["listed"]) for r in rows)
for a in ("5LLss", "5R"):
    print(f"kind {a} of the plan holds, by the listed types:", ", ".join(f"{t} {n}" for (b, t), n in mix.most_common() if b == a))
for name in ("rhythm", "split", "listed", "tree"):
    for r in rows:
        r["kind"] = r[name]
    code, kinds = S.encode(rows)
    (g0, b0, _), (g1, b1, _) = (S.gain(S.losses(lay, code, state, k)) for k in (False, True))
    print(f"\n{name}: {len(kinds)} kinds: {' '.join(kinds)}")
    print(f"  bits per coda: last coda only {b0[:, 0].mean():.3f}, with older codas {b0[:, 1].mean():.3f}; with the phase {b1[:, 0].mean():.3f} and {b1[:, 1].mean():.3f}")
    for lab, g in (("phase unknown", g0), ("phase known", g1), ("taken by the phase", g0 - g1), ("phase helps last", b0[:, 0] - b1[:, 0]), ("phase helps full", b0[:, 1] - b1[:, 1])):
        m, lo, hi = S.interval(g)
        print(f"  {lab:19s} {m:+.4f} [{lo:+.4f}, {hi:+.4f}], {(g > 0).sum()}/{len(g)} days: " + " ".join(f"{e} {x:+.3f}" for e, x in zip(lay.days, g)))
    for out in ("sw106", "sw103"):
        i = [e != out for e in lay.days]
        print(f"  without {out}: phase known {'%+.4f [%+.4f, %+.4f]' % S.interval(g1[i])}, {(g1[i] > 0).sum()}/{sum(i)} days; taken by the phase {'%+.4f [%+.4f, %+.4f]' % S.interval((g0 - g1)[i])}")
    left = [np.delete(g1, i).mean() for i in range(len(g1))]
    rng = np.random.default_rng(1)      # as in score.py: the phase read elsewhere on the same tag
    drop = np.array([g0.mean() - S.gain(S.losses(lay, code, S.elsewhere(rows, d, states, rng), True))[0].mean() for _ in range(200)])
    print(f"  taken by a phase read elsewhere on the tag: {drop.mean():+.4f}, p {(1 + (drop >= (g0 - g1).mean()).sum()) / 201:.3f} of 200")
    print(f"  phase known, one day left out: {min(left):+.4f} to {max(left):+.4f}; the rule of the plan: {S.verdict(g0, g1)}")
