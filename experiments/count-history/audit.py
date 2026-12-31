"""Re-fit T-896 after screening both calls used as focal history."""
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments"))
import omnibus_form as model


def checked_fit(*args, **kwargs):
    result = minimize(*args, **kwargs)
    if not result.success:
        raise RuntimeError(result.message)
    return result


def linked(rows):
    path = ROOT / "tools/coda-pairs.csv"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b":
        raise ValueError("check coda-pairs version")
    flags = set()
    with path.open() as f:
        for pair in csv.DictReader(f):
            if pair["table"] != "S19A":
                continue
            a, b = int(pair["line"]), int(pair["other_line"])
            if a in rows and b in rows and rows[a]["focal"] and rows[b]["focal"]:
                flags.update((a, b))
    return flags


def score(label, opps, streams, evaluate):
    xs, cues = model.design(opps, streams)
    dates = np.array([o["date"] for o in opps])
    y = np.array([o["y"] for o in opps])
    scores = model.lodo(xs, y, dates, ("M1", "M2", "P"))
    gain = scores["M2"] - scores["M1"]
    future = scores["P"] - scores["M1"]
    selected = np.array([o["cur"]["row"] in evaluate for o in opps])
    print(label, "train pool", len(opps), "test", selected.sum())
    print("date n cues gain future worst(P,A,Q) loss_or_gain")
    means = []
    for day in sorted(set(model.DEV.values())):
        idx = np.flatnonzero(selected & (dates == day))
        if not len(idx):
            raise ValueError("missing date")
        i = idx[gain[idx].argmin()]
        locator = (opps[i]["prev"]["row"], cues[i]["row"] if cues[i] else "-",
                   opps[i]["cur"]["row"])
        means.append((gain[idx].mean(), future[idx].mean()))
        print(day, len(idx), sum(cues[j] is not None for j in idx),
              "%.6f %.6f" % means[-1], locator, "%.6f" % gain[i])
    g, f = np.array(means).T
    omit = (g.sum() - g) / (len(g) - 1)
    print("mean %.6f future %.6f positive %d omit %.6f to %.6f" %
          (g.mean(), f.mean(), (g > 0).sum(), omit.min(), omit.max()))


def main(path):
    model.minimize = checked_fit
    recs = model.read(path)
    model.mark_disputed(recs)
    rows = {c["row"]: c for cs in recs.values() for c in cs if c["date"] in model.DEV.values()}
    flags = {i for i, c in rows.items() if c["disputed"]}
    streams = model.plain_streams(recs)
    all_opps, excluded = model.opportunities(recs, model.DEV)
    print("rows", len(rows), "eligible", len(all_opps), excluded)

    def screen(bad, keys):
        keep = all_opps
        for key in keys:
            lost = [o for o in keep if o[key] and o[key]["row"] in bad]
            print(key, len(lost), "first Q lines", [o["cur"]["row"] for o in lost[:5]])
            keep = [o for o in keep if not o[key] or o[key]["row"] not in bad]
        return keep

    target = screen(flags, ["cur"])
    history = screen(flags, ["cur", "prev", "prev2"])
    pairs = linked(rows)
    print("focal", sum(c["focal"] for c in rows.values()), "flags", len(flags),
          "linked", len(pairs), "additional", len(pairs - flags))
    union = screen(flags | pairs, ["cur", "prev", "prev2"])
    for label, pool, test in [("target", target, target), ("selection", target, history),
                              ("history", history, history), ("union", union, union)]:
        score(label, pool, streams, {o["cur"]["row"] for o in test})


if __name__ == "__main__":
    main(sys.argv[1])
