"""The minutes of both sets with the loudness of the whale, for after.py and loud.py"""

import numpy as np

import again


def recut(d):
    """The thirds of loudness and noise cut anew, for each recorder, over all minutes of both sets. again.join leaves each set its own thirds, and an upper third begins at 25 dB in one and at 19 in the other"""
    for name, value in (("loud", d["db"]), ("quiet", d["noise"])):
        third = np.zeros(len(value), int)
        for rec in set(d["recorder"]):
            k = d["recorder"] == rec
            third[k] = np.searchsorted(np.quantile(value[k], (1 / 3, 2 / 3)), value[k])
        d[name] = np.array([f"{m} {x}" for m, x in zip(d["month"], third)])
    d["place"] = np.array([f"{x} {' '.join(p.split()[3:])}" for x, p in zip(d["loud"], d["place"])])
    return d


def sets():
    """The first recordings, the unread ones, and both"""
    old, new = again.load(again.FIRST), again.unread()
    return ("first", old), ("NEW", new), ("both", recut(again.join(old, new)))


def both():
    return sets()[2][1]
