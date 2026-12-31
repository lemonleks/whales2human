"""Synthetic test that fails if the comparison uses the same direction twice."""
from pathlib import Path
from tempfile import TemporaryDirectory
import runpy
import sys
import wave

import numpy as np


def check(program, referee):
    a = runpy.run_path(str(program))
    b = runpy.run_path(str(referee))
    center = 4800
    t = np.arange(9600)
    # Every 4 ms window holds an integer number of cycles at 8 kHz.
    # The two channel envelopes have strictly opposite slopes.
    slopes = np.stack((500+t, 10100-t), axis=-1)
    tones = np.rint(slopes*np.sin(np.pi*t[:, None]/3)).astype("<i2")
    zero = np.zeros_like(tones)
    impulses = zero.copy()
    impulses[center, :] = 10000
    with TemporaryDirectory(dir=Path.cwd()) as folder:
        path = Path(folder)/"artificial.wav"
        for label, samples, expected in (("slopes", tones, .5),
                                         ("silence", zero, .5),
                                         ("impulses", impulses, 1.0)):
            with wave.open(str(path), "wb") as fp:
                fp.setparams((2, 2, 48000, len(samples), "NONE", "not compressed"))
                fp.writeframes(samples.tobytes())
            first = a["rank_trace"](path)[center]
            other = b["ranks"](path, np.array([center]))[:, 0]/80
            print(label, "expected", expected, "first", *first, "second", *other)
            if not ((first == expected).all() and (other == expected).all()):
                raise AssertionError(label)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("test_directions.py check.py independent.py")
    check(*map(Path, sys.argv[1:]))
