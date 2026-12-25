"""Exercise peak displacement on synthetic data only."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure import START, measure, template

donor = np.zeros(24_000_000)
donor[6_000_050] = 1
probe = template(donor)
noise = np.random.default_rng(23).normal(0, .0001, 6_000_000)
for offset, counts in [(None, [200, 200, 200]), (2000, [200, 0, 200]),
                       (0, [0, 0, 0]), (8000, [200, 200, 200])]:
    audio = noise.copy()
    if offset is not None:
        audio[100 * START + 1050 + offset] = .3
    result = measure(audio, probe)
    assert result[4:7] == counts, result
    print(offset, 'samples, kept and hit counts', counts)
