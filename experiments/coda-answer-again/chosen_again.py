"""Does the choice of rows, or the detector, make the listeners do anything? As chosen.py of T-3099, for the longer list and its third rule.

  python3 chosen_again.py CHOSEN_FOLDER CALLS_FOLDER ANSWER.py CLICKS CODAS.py LISTS CALLS.csv[,CALLS2.csv] OUT.csv JOBS PASSES
  python3 CHOSEN_FOLDER/chosen.py read ANSWER.py OUT.csv

CHOSEN_FOLDER: experiments/coda-listeners of #3099. CALLS_FOLDER: experiments/blake-calls of #3213. ANSWER.py: that of #3198 with the longer rows.csv beside it. CALLS.csv: the rows of #3213, for the
times of the new callers. An added coda counts as found if one of the three rules finds a row over it. No true moment is looked at."""

import collections
import csv
import importlib
import json
import multiprocessing
import os
import pathlib
import sys

sys.path[:0] = os.environ.setdefault("FOLDERS", os.pathsep.join(sys.argv[1:3])).split(os.pathsep)  # the workers have no arguments
import calls
import chosen
import numpy as np
import tables
from chosen import lander

adeon_codas = importlib.import_module("adeon_codas")  # calls has found its folder
plain, detect, last = chosen.search, lander.detect, {}


def remember(y, thr):
    last["d"], noise = detect(y, thr=thr)
    return last["d"], noise


def search(heard, recorder, recording, hunters):
    """The rows of both rules of T-3198, and those of T-3213, which asks for no rhythm"""
    out, cal, end = plain(heard, recorder, recording, hunters), heard[2], heard[3]
    d = lander.usable(last["d"]).astype("f4")
    if calls.CLICKS[0] <= len(d) <= chosen.listen.MOST and tables.fit(d, cal) >= 70:
        c, u = lander.directions(d, cal, 0)
        k = calls.merged(c[:, 0].astype(float), u)
        t, level, u = c[k, 0].astype(float), c[k, 1].astype(float), u[k]
        table = np.column_stack([t, level, np.zeros((len(t), 2)), u])
        for r in calls.rows_of(t, level, u, end, True):
            if 0.06 <= np.diff(t[r]).mean() <= 0.35 and adeon_codas.copy_of(table, r) is None:
                m = np.median(u[r], 0)
                (az,), (el,) = lander.azel((m / np.linalg.norm(m))[None], cal["up"])
                out.append((float(tables.compass(az)), float(el), t[r]))
    return out


chosen.search, lander.detect = search, remember


def main(answer, clicks, rule, lists, new, out, jobs, passes):
    A, parts = chosen.load("answer", answer), {}
    for name in lists.split(","):
        some = json.loads(pathlib.Path(name).read_text())
        parts |= {(r, n.split(".")[1]): p for r, n, p in (some["take"] if isinstance(some, dict) else some)}
    times = {}  # both lists may have a call with the same first click: the number of clicks tells them apart
    for name in (str(chosen.longer.HERE / "blake-codas.csv"), *new.split(",")):
        with open(name) as f:
            for r in csv.DictReader(f):
                if r.get("clear", "1") == "1":
                    t = r["times"].split()
                    times[r["recorder"], r["recording"], f"{float(t[0]):.3f}", len(t)] = r
    rows = {k: v for k, v in A.read_list().items() if k[0] not in A.CLOSED}
    key = lambda k, r: (*k, f"{float(r['first']):.3f}", int(r["clicks"]))
    asked = {k: [times[key(k, r)] for r in v if not r["out"] and key(k, r) in times] for k, v in rows.items()}
    print("asked", sum(not r["out"] for v in rows.values() for r in v), "with times", sum(map(len, asked.values())), flush=True)
    with multiprocessing.Pool(int(jobs)) as pool:
        codas = collections.defaultdict(list)
        for some in pool.imap(chosen.cut, [(parts[k], v) for k, v in sorted(asked.items()) if v]):
            for c in some:
                codas[c[0]].append(c)
        print({k: len(v) for k, v in codas.items()}, "codas cut out", flush=True)
        work = [(answer, clicks, rule, *k, parts[k], v, codas[k[0]], int(passes)) for k, v in sorted(rows.items())]
        got = [r for some in pool.imap(chosen.one, work, chunksize=1) for r in some]
    chosen.longer.write(out, "recorder recording pass coda first found shown what silent loud pace silent_with loud_with pace_with course", got)
    print(len(work), "recordings,", len({r[:4] for r in got}), "codas added")


if __name__ == "__main__":
    main(*sys.argv[3:]) if len(sys.argv) == 11 else sys.exit(__doc__)
