"""Run from the rhythm-repair replay root. Compare the original stdout before substitution."""

import hashlib
import io
import os
import sys
from contextlib import redirect_stdout
from pathlib import Path

pins = {
    "clicks": "4bbfe9dc129fc45df1eb49cfd19adf13a090f887280508b8ce31d3ddb166f1b5",
    "original": "4e1c6bb1e0c3a11f563000f299071c5feed9b37fa354c0784748cd644109fa3b",
    "s01": "76c4d833678c62adbcdea9afeab53b16049a7b4c1aec84ebab9f9482668ce140",
    "sum": "3dff5622ad8e6fcc92330026675915cce287ef87ad647280988a939bd7312aa3",
}
base = Path.cwd()
versions = sys.argv[1:] or list(pins)
for version in versions:
    os.chdir(base / version)
    p = Path("run.py")
    if hashlib.sha256(p.read_bytes()).hexdigest() != pins[version]:
        raise ValueError(version)
    code = p.read_text()
    prefix = code[
        : code.index(
            "for i, v in enumerate(r):", code.index('a, b, c, h, d = show("main"')
        )
    ]
    tail = code[
        code.index("for name, opt in (") : code.index(
            'x = np.array([e["x"] for e in s])'
        )
    ]
    code = (
        prefix
        + tail.replace(
            '    if name == "complete":\n        save("complete.csv", rr)', ""
        )
    ).replace("out.mkdir(exist_ok=True)", "")
    for mode in ["motion", "output", "retrospective", "strict"]:
        sys.argv = ["run.py", "data", mode]
        buf = io.StringIO()
        with redirect_stdout(buf):
            exec(compile(code, str(p), "exec"), {"__file__": str(p.resolve())})  # noqa: S102 - pinned source above
        actual = buf.getvalue().splitlines()
        saved = Path(mode + ".log").read_text().splitlines()
        if actual != saved[:-1] or not saved[-1].startswith("control "):
            raise ValueError(
                (version, mode, [(a, b) for a, b in zip(actual, saved) if a != b][:1])
            )
        print(version, mode, len(actual), flush=True)
