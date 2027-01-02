"""Run inside a prepared rhythm-repair replay root with sum and s01 inputs."""

import os

for key in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"]:
    os.environ[key] = "1"
import hashlib
import sys
from pathlib import Path

import numpy as np

root = Path.cwd()
for v in ("sum", "s01"):
    os.chdir(root / v)
    path = Path("run.py").resolve()
    if not (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == {
            "sum": "3dff5622ad8e6fcc92330026675915cce287ef87ad647280988a939bd7312aa3",
            "s01": "76c4d833678c62adbcdea9afeab53b16049a7b4c1aec84ebab9f9482668ce140",
        }[v]
    ):
        raise ValueError("unexpected replay script")
    for mode in ("motion", "strict", "output"):
        sys.argv = [str(path), "data", mode]
        ctx = {"__file__": str(path)}
        code = path.read_text().split("r, why = build(")[0]
        exec(compile(code, str(path), "exec"), ctx)  # noqa: S102 - pinned research script checked above
        r = (
            ctx["build"](guard="0", full=True)[0]
            if mode == "strict"
            else ctx["build"]()[0]
        )
        for j in [-1] + ([10] if v == "sum" else list(range(14))):
            a = [e for e in r if e["day"] != j]
            x = np.array([e["x"] for e in a])
            z = np.array([e["z"] for e in a])
            d = np.array([e["day"] for e in a])
            y = np.array([e["y"] - 3 for e in a])
            gains = ctx["predict"](np.c_[x, z], y, d) - ctx["predict"](
                np.c_[x, (z > 0) / (x[:, [-3]] - 1)], y, d
            )
            print(
                v,
                mode,
                ctx["dates"][j] if j >= 0 else "all",
                len(a),
                *ctx["ci"](gains, d),
                flush=True,
            )
