"""Read the same clocks without using the W02 scorer or any published flag."""
from dataclasses import dataclass
import math
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel

STOP = {'sw061b': 26800, 'sw078a': 35570, 'sw085a': 34230, 'sw090b': 32455,
        'sw106a': 30625, 'sw106b': 32145, 'sw114b': 23360,
        'sw119a': 33440, 'sw119b': 31590}


@dataclass(frozen=True)
class Opening:
    anchor: panel.Anchor
    fast: bool
    end: int
    fifth: int


def decode(anchor, line):
    if (line['Whale'] != '1' or line['REC'][:6] != anchor.tag
            or int(line['nClicks']) < 5):
        raise ValueError(f'caller or length at row {anchor.row}')
    start = float(line['TsTo'])
    gaps = [float(line[f'ICI{k}']) for k in range(1, 5)]
    if not (math.isfinite(start) and start >= 0
            and all(math.isfinite(g) and g > 0 for g in gaps)):
        raise ValueError(f'invalid timing at row {anchor.row}')
    span = sum(gaps)
    return Opening(anchor, span < 0.5, round(10 * (start - 1)), math.floor(10 * (start + span)))


def tracks(folder, anchors):
    lines = panel.read(folder / panel.DIALOGUE)
    for path in sorted({a.path for a in anchors}):
        calls = [decode(a, lines[a.row - 2]) for a in anchors if a.path == path]
        stream = loadmat(folder / path, variable_names=['p', 'fs'], squeeze_me=True)
        p = np.asarray(stream['p'], dtype=np.float64)
        if p.ndim != 1 or stream['fs'] != 10:
            raise ValueError(f'bad sample geometry {path}')
        last = STOP.get(calls[0].anchor.tag)
        clipped = p if last is None else p[:10 * last]
        clipped[0] = clipped[1]
        yield calls, clipped


def depths(p, indices):
    """Median of exactly five samples ending at each requested index."""
    index = np.asarray(indices)
    if np.min(index) < 4 or np.max(index) >= len(p):
        raise IndexError('pressure outside recording')
    values = p[index[..., None] - np.arange(5)]
    if not np.isfinite(values).all():
        raise ValueError('missing pressure')
    return np.median(values, axis=-1)


def changes(p, end, lag):
    right = end - 10 * np.asarray(lag)
    return depths(p, right) - depths(p, right - 50)
