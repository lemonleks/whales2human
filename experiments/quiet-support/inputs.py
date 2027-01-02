"""Only input provenance and file readers are shared with the scalar checker."""
import ast
import csv
import hashlib
from io import StringIO
from pathlib import Path
from runpy import run_path
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06

CSV_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SOURCE_PATHS = {
    "experiments/three-more-pairs/three_more_pairs.py": "45d75342aaf6a42c608f548c67df176578690048",
    "experiments/behaviour-labels/deployments.csv": "ae798904cb481f66eba65af4ebf4f6c482e9cdde",
    "experiments/inputs.sha256": "2ca525a5127ac0554baa6b31da005111811aa941",
    "tools/s06.py": "0a6fc0e2dd61b680d58764960fd4912506855804",
}
INPUTS = "8b8f1088ce7c7d3f60a476c839350a12c2680c49f4d7087fe890307aaebb742e"
as_published = run_path(str(ROOT / "tools/as_published.py"))["as_published"]


def source(path):
    if (ROOT / path).is_file():
        data = (as_published(ROOT / path, INPUTS) if path == "experiments/inputs.sha256" else ROOT / path).read_bytes()
    else:
        data = subprocess.check_output(["git", "-C", str(ROOT), "show", "HEAD:" + path])
    data = data.replace(b"\r\n", b"\n")
    header = f"blob {len(data)}\0".encode()
    if hashlib.sha1(header + data).hexdigest() != SOURCE_PATHS[path]:
        raise ValueError(f"Different version of {path}")
    return data.decode("utf-8-sig")


def inputs(retag, folder):
    if hashlib.sha256(retag.read_bytes()).hexdigest() != CSV_SHA:
        raise ValueError("Check S19A version")
    definitions, wear_file, ledger, loader = list(SOURCE_PATHS)
    source(loader)
    tree = ast.parse(source(definitions))
    times = next(ast.literal_eval(s.value) for s in tree.body if isinstance(s, ast.Assign)
                 and getattr(s.targets[0], "id", None) == "ON")
    days = sorted({t[:-1] for t in times})
    assert len(days) == 3 and len(times) == 6
    listed = {r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"]))
              for r in csv.DictReader(StringIO(source(wear_file))) if r["tag"] in times}
    hashes = {v[1]: v[0] for line in source(ledger).splitlines() if len(v := line.split()) == 2}
    for day in days:
        pair = []
        for name in sorted(t for t in times if t[:-1] == day):
            path = folder / (name + "prh10.mat")
            if hashlib.sha256(path.read_bytes()).hexdigest() != hashes["S06/" + path.name]:
                raise ValueError("Check S06 version")
            mat = s06.loadmat(str(path), variable_names=["p", "fs"], repair=s06.ALL)
            depth = np.asarray(mat["p"], float).ravel()
            assert np.ravel(mat["fs"]).item() == 10
            prefix, stem = name.split("_")
            pair.append((prefix[:-2] + stem, times[name], *listed[name], depth))
        assert len(pair) == 2
        yield pair
