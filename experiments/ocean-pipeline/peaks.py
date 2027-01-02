"""One possible delayed partner per sensor-1 sample. MIT."""
import numpy as np


def directional(x, start, stop):
    """Return candidate strengths at integer positions before a noise cutoff.

    Zero marks failure of local or directional conditions. A positive entry
    is the smaller peak, so both must exceed the later threshold.
    """
    if x.ndim != 3 or x.shape[1] != 2 or not (4 <= start < stop <= x.shape[-1]-5):
        raise ValueError("Invalid stereo interval")

    def peak(channel, offset):
        a, b = start+offset, stop+offset
        y = x[:, channel]
        value = y[:, a:b]
        local = (value > y[:, a-1:b-1]) & (value >= y[:, a+1:b+1])
        return np.where(local & (value > 0), value, 0)

    early = peak(1, 0)
    delayed = peak(0, 4)
    other = x[:, 0, start-4:stop-4]
    return np.where(delayed > other, np.minimum(early, delayed), 0)


def first(mask, start):
    """One position per trial. Never let argmax turn an empty row into a hit."""
    return np.where(mask.any(axis=-1), start + mask.argmax(axis=-1), -1)


if __name__ == "__main__":
    # Plateau start, earlier rival tie, one sample beyond right endpoint.
    x = np.zeros((3, 2, 40), dtype=int)
    x[:, 1, 10:12] = 10
    x[:, 0, 14] = 11
    x[1, 0, 6] = 11
    x[2, 0, 14] = 0
    x[2, 1, 24] = x[2, 0, 28] = 20
    mask = directional(x, 8, 24)
    assert mask.sum() == 10
    assert first(mask > 0, 8).tolist() == [10, -1, -1]
