"""Replay changed stdout from the execution screen in disposable copies."""

import ast, csv, hashlib, os, subprocess, sys, tempfile, difflib
from pathlib import Path

here = Path(__file__).resolve().parent
core, dia, tags, target = [Path(s).resolve() for s in sys.argv[1:]]
target.mkdir(exist_ok=False)
rows = list(csv.DictReader((here / "outputs.csv").open()))
pin = "74327d6bd3a6cc567da8ae18781c51bf2224d4eb"
paths = {
    str(Path(r["path"]).parent) if r["path"].count("/") > 1 else r["path"] for r in rows
}
paths.update(
    [
        "experiments/behaviour-labels/bouts.csv",
        "experiments/behaviour-labels/deployments.csv",
        "experiments/unanswered_turn.py",
        "experiments/compass-repair/repair.py",
        "tools",
        "experiments/inputs.sha256",
        "experiments/same-call",
        "experiments/return-tag-off",
    ]
)
env = dict(
    os.environ, OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1"
)


def digest(b):
    return hashlib.sha256(b).hexdigest()


old = b"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
versions = {
    "original": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "clicks": "58f7b080d641f9a0a306d9b752661a390af46ddd032c0a27537c158d257a0071",
    "both": "8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4",
    "exact": "d8b266bf68c2402c3f0bccd5a715a1cd89b988d7908c16ae4b46cd75ab903c5f",
}
dev = {
    "original": "99ef9abcd976b17f9acea18008d38968d3ab0dd3267b0baf74e0158f474aeb4c",
    "both": "f5a514c520e87ae04942c195cef325b3baa7491128610f984b3db4355862fc9d",
    "exact": "f5a514c520e87ae04942c195cef325b3baa7491128610f984b3db4355862fc9d",
}
if (
    digest(dia.read_bytes())
    != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
):
    raise ValueError("S01 mismatch")
screen = {r["id"]: r for r in csv.DictReader((here / "screen.csv").open())}
if len(rows) != 44 or len({r["id"] for r in rows}) != 16:
    raise ValueError("Incomplete manifest")
for r in rows:
    study = screen[r["id"]]
    assert study["f"] == r["path"]
    if r["version"] != "original":
        assert study[r["version"]] == "different"
failed = []
for v in ["original", "clicks", "both", "exact"]:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        archive = subprocess.check_output(
            ["git", "-C", here.parents[1], "archive", pin, *sorted(paths)]
        )
        subprocess.run(["tar", "xf", "-"], cwd=root, input=archive, check=True)
        raw = core / "inputs" / v / "S19A.csv"
        new = digest(raw.read_bytes()).encode()
        if new.decode() != versions[v]:
            raise ValueError("Receipt mismatch for " + v)
        # Only adjust input pins in the extracted study tree.
        for p in [*root.rglob("*.py"), *root.rglob("*.sha256")]:
            data = p.read_bytes()
            if old[:16] in data:
                p.write_bytes(data.replace(old, new).replace(old[:16], new[:16]))
        for r in rows:
            if r["version"] != v:
                continue
            i = r["id"]
            out = target / (i + "-" + v + ".txt")
            names = {
                "DATA/retag.csv": raw,
                "DATA/S01/retag.csv": raw,
                "DATA/S19A.csv": raw,
                "DATA/S01.csv": dia,
                "DATA/S06": tags,
                "OUT/dev.txt": target / (v + "-dev.txt"),
                "tools/coda-pairs.csv": root / "tools/coda-pairs.csv",
            }
            args = [names.get(a, a) for a in ast.literal_eval(r["args"])]
            proc = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    "-c",
                    "import sys,runpy,pathlib;sys.argv.pop(0);sys.path[:0]=[str(pathlib.Path(sys.argv[0]).parent),str(pathlib.Path.cwd()),str(pathlib.Path.cwd()/'experiments')];runpy.run_path(sys.argv[0],run_name='__main__')",
                    root / r["path"],
                    *args,
                ],
                cwd=root,
                env=env,
                stdout=subprocess.PIPE,
            )
            out.write_bytes(proc.stdout)
            if i == "11" and digest((target / (v + "-dev.txt")).read_bytes()) != dev[v]:
                failed.append(v + "-dev.txt")
            if proc.returncode or digest(proc.stdout) != r["sha256"]:
                failed.append(out.name)
                print("Mismatch", out.name, flush=True)
            if v != "original":
                base = target / (i + "-original.txt")
                delta = difflib.unified_diff(
                    base.read_text().splitlines(True),
                    out.read_text().splitlines(True),
                    base.name,
                    out.name,
                    n=0,
                )
                out.with_suffix(".diff").write_text("".join(delta))
if failed:
    raise SystemExit(str(failed))
print(
    "Matched",
    len(rows),
    "outputs and generated",
    len(list(target.glob("*.diff"))),
    "comparisons",
)
