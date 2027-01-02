"""Direct reference for held-plan.md. Input positions are relative to 32."""
# SPDX-License-Identifier: MIT
import numpy as np


def _reference(window):
    winner = -np.inf
    for b, channel in enumerate(window):
        # Python max returns the first tie, including within a bin.
        x = channel.tolist()
        pos = [max(range(i, i + 4), key=x.__getitem__) for i in range(0, 912, 4)]
        peaks = [x[i] for i in pos]
        prev = [peaks, [-np.inf] * 228]
        back = []
        for step in range(3):
            values = [[-np.inf] * 228 for _ in range(2)]
            parent = [[None] * 228 for _ in range(2)]
            for used in (0, 1):
                # If already using a skip, prefer a short last gap.
                choices = [(used, 23, 51)]
                if used:
                    choices.append((0, 46, 102))
                for end in range(23, 228):
                    best = -np.inf
                    for state, lo, hi in choices:
                        for k in range(max(0, end - hi), end - lo + 1):
                            v = prev[state][k]
                            if v > best:
                                best = v
                                parent[used][end] = state, k
                    values[used][end] = best + peaks[end]
            back.append(parent)
            prev = values
        # Loop order encodes band, earliest endpoint, then unused skip.
        for end in range(228):
            for used in (0, 1):
                if prev[used][end] > winner:
                    winner = prev[used][end]
                    selected = b, used, end, back, pos

    b, used, end, back, pos = selected
    path = [pos[end]]
    for parent in reversed(back):
        used, end = parent[used][end]
        path.append(pos[end])
    return b, path[::-1], winner


def verify(pair_scores, band, positions, total):
    """Raise on a score error over 1e-9, or any mismatch in the locked path."""
    n = len(pair_scores)
    if (pair_scores.shape != (n, 4, 912) or band.shape != (n,)
            or positions.shape != (n, 4) or total.shape != (n,)
            or not np.isfinite(pair_scores).all()):
        raise ValueError("Invalid selector inputs")
    for i, window in enumerate(pair_scores):
        b, path, value = _reference(window)
        np.testing.assert_equal(band[i], b, err_msg=f"band, row {i}")
        np.testing.assert_array_equal(positions[i], path, err_msg=f"path, row {i}")
        np.testing.assert_allclose(total[i], value, atol=1e-9, rtol=0, err_msg=f"sum, row {i}")
