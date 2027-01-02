"""Pinned inputs to the T-5048 synthetic grid. No field files are read."""

from hashlib import sha256
from pathlib import Path
from runpy import run_path

if not __debug__:
    raise RuntimeError("Run without -O")

PARENT = Path(__file__).resolve().parents[1] / "two-inner-arrivals"
PINS = {
    "check.py": "a1d55036673aaff90652a460977a784058bc19030a305052bd962bf848a3281c",
    "exact.py": "7250da6695f41f578903221f9b492ee2ad495fcb68ae1c869ca543445c92a772",
}

for name, expected in PINS.items():
    data = (PARENT / name).read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"T-5048 source changed: {name}")

PRIOR = run_path(str(PARENT / "exact.py"))
OLD = PRIOR["old"]
L = 4 * 9766  # units of 1/60 sample
X = (0, L // 4, 3 * L // 4, L)
FLOOR = 10 * L
assert (X, FLOOR) == (PRIOR["X"], PRIOR["R"])


def grid(w):
    """Integer marks. Use x/L = 1/4 and 3/4 in the published marginal rule."""
    for n in range(-652, 653):
        a, b = OLD["bounds"](n, w, 1)
        p, q = OLD["bounds"](n, w, 3)
        for k in range(a, b + 1):
            for j in range(p, q + 1):
                yield (0, k, j, n)


def observations(mark):
    return tuple(60 * t for t in mark)


if __name__ == "__main__":
    for w, expected in ((30, 50515), (36, 57746)):
        rows = list(grid(w))
        assert len(set(rows)) == len(rows) == expected
        print("w", w / 60, "grid", len(rows), "end lags", len({m[-1] for m in rows}))
