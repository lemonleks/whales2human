"""Reproduce the two partial-S06 development runs on unmodified S19A."""

import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REV = "74327d6bd3a6cc567da8ae18781c51bf2224d4eb"
FIRST = "15_061b 15_078a 15_085a 15_090b 14_106a 14_114b 14_119a".split()
ADDED = "15_078b 15_078c 15_090a 14_106b 14_114a 14_119b".split()
STUDIES = {6: "caller-ascent-stay", 11: "caller-own-reorient"}


def check(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Hash mismatch: {path.name}")


def main(raw, tags, out):
    check(raw, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    out.mkdir(exist_ok=False)
    env = dict(
        os.environ, OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1"
    )
    env.pop("S06_REPAIR", None)
    env.pop("S06_COMPASS", None)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        paths = [
            "tools/s06.py",
            "experiments/nose-axis/stays.csv",
            "experiments/inputs.sha256",
        ]
        paths.extend(f"experiments/{study}/score.py" for study in STUDIES.values())
        archive = subprocess.check_output(
            ["git", "-C", HERE.parents[1], "archive", REV, *paths]
        )
        subprocess.run(["tar", "xf", "-"], cwd=root, input=archive, check=True)
        pins = {}
        for line in (root / "experiments/inputs.sha256").read_text().splitlines():
            if " S06/" in line:
                digest, key = line.split()
                pins[key] = digest
        for label, subset in [("early", FIRST), ("expanded", FIRST + ADDED)]:
            data = root / label
            (data / "S01").mkdir(parents=True)
            (data / "S01/retag.csv").symlink_to(raw)
            folder = data / "S06"
            folder.mkdir()
            for tag in subset:
                name = f"sw{tag}prh10.mat"
                check(tags / name, pins["S06/" + name])
                (folder / name).symlink_to(tags / name)
            for i, study in STUDIES.items():
                args = (
                    [data, "--dev"]
                    if i == 6
                    else [
                        "--retag",
                        raw,
                        "--tags",
                        folder,
                        "--dev",
                        "--out",
                        out / f"{label}-dev.txt",
                    ]
                )
                result = subprocess.check_output(
                    [
                        sys.executable,
                        "-I",
                        root / "experiments" / study / "score.py",
                        *args,
                    ],
                    cwd=root,
                    env=env,
                )
                (out / f"{label}-{i}.txt").write_bytes(result)
                for line in result.decode().splitlines():
                    if "leave-one-date-out" in line or "dev units" in line:
                        print(label, i, line.strip(), flush=True)
    for line in (HERE / "availability.sha256").read_text().splitlines():
        digest, name = line.split()
        check(out / name, digest)
    print("Both development comparisons match the historical captures.")


if __name__ == "__main__":
    main(*(Path(p).resolve() for p in sys.argv[1:]))
