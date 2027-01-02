"""Compare the order of band peaks on locked histories and other events."""

import argparse
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np
from scipy import signal
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import links

F = 48000
BANDS = ((3000, 20000), (6000, 12000))
CHANNELS = "BCDA"


def tick(t):
    return (12 * t + 12) // 25  # denominator is odd, so no half-tick ties


def local_peak(x, t):
    # 193 candidate centers and 24 samples of context on each side.
    cut = x[t - 120:t + 121]
    if len(cut) != 241 or t < 120:
        raise ValueError("missing filter context")
    power = np.convolve(cut ** 2, np.ones(49) / 49, mode="valid")
    best = power.max()
    if not np.isfinite(best) or best <= 0:
        raise ValueError("missing peak")
    options = np.flatnonzero(power >= best * (1 - 128 * np.finfo(float).eps))
    if len(options) == 1:
        return t - 96 + int(options[0])

    def exact(j):
        return sum(Fraction(float(v)) ** 2 for v in cut[j:j + 49])

    return t - 96 + int(max(options, key=exact))


def centers(root, events):
    filters = [signal.butter(4, band, btype="bandpass", fs=F, output="sos") for band in BANDS]
    result = {e: [] for e in events}
    with sf.SoundFile(root / links.lead.WAV) as source:
        for k, channel in enumerate(CHANNELS):
            source.seek(0)
            y = signal.resample_poly(source.read()[:, "ABCD".index(channel)], 12, 25)
            for j in sorted(set(map(links.block, events))):
                start = (5 + 29 * j - 3) * F
                x = y[start:start + 35 * F]
                if len(x) != 35 * F:
                    raise ValueError("short block")
                x = x - x.mean()
                waves = [signal.sosfiltfilt(sos, x, padtype="odd", padlen=27) for sos in filters]
                for e in events:
                    if links.block(e) == j:
                        t = tick(e[k][-1]) - start
                        result[e].append(tuple(start + local_peak(w, t) for w in waves))
    return result


def disjoint(events):
    used, keep = set(), []
    for e in sorted(events, key=lambda event: event[0][-1]):
        keys = {(k, t) for k, ts in enumerate(e) for t in ts}
        if keys.isdisjoint(used):
            keep.append(e)
            used.update(keys)
    return links.supported(keep)


def signs(row, tie=0):
    return tuple(int(n - w > tie) - int(w - n > tie) for w, n in row)


def scores(picks, partners=(1, 2, 3), tie=0):
    if not picks:
        return None
    directions = {e: signs(row, tie) for e, row in picks.items()}
    linked = other = 0
    for e, own in directions.items():
        controls = [s for f, s in directions.items() if f != e and links.block(f) == links.block(e)]
        if not controls:
            raise ValueError("singleton block")
        if own[0]:
            linked += sum(own[k] == own[0] for k in partners)
            other += Fraction(sum(s[k] == own[0] for s in controls for k in partners), len(controls))
    total = len(picks) * len(partners)
    return Fraction(linked, total), Fraction(other, total)


def show(name, picks, **kwargs):
    pair = scores(picks, **kwargs)
    if pair is None:
        print(name, 0, "NA NA NA")
        return None
    a, b = pair
    print(name, len(picks), *(f"{float(x * 100):.4f}" for x in (a, b, a - b)))
    return a - b


def verdict(delta, checks):
    if delta <= 0:
        return "failed"
    if delta < Fraction(1, 10) or any(x is None or x <= 0 for x in checks):
        return "unresolved"
    return "supported here"


def report(picks):
    print("channel earlier tied later wide_edge narrow_edge")
    for k, c in enumerate(CHANNELS):
        xs = [signs(row)[k] for row in picks.values()]
        edges = [sum(abs(row[k][i] - tick(e[k][-1])) == 96 for e, row in picks.items())
                 for i in (0, 1)]
        print(c, *(xs.count(s) for s in (-1, 0, 1)), *edges)
    print("set events linked_pct other_pct delta_pp")
    delta = show("main", picks)
    for k, c in enumerate(CHANNELS[1:], 1):
        show("B" + c, picks, partners=(k,))
    omissions = []
    for j in sorted(set(map(links.block, picks))):
        label = str(5 + 29 * j)
        show(label, {e: v for e, v in picks.items() if links.block(e) == j})
        rest = {e: v for e, v in picks.items() if links.block(e) != j}
        omissions.append(show("omit_" + label, rest))
    one = show("one_tick_tie", picks, tie=1)
    subset = {e: picks[e] for e in disjoint(picks)}
    print("excluded_disjoint", len(picks) - len(subset))
    fresh = show("disjoint", subset)
    print("Linked order advantage", verdict(delta, [*omissions, one, fresh]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="WAV and two CSVs from S87M")
    root = parser.parse_args().directory
    events = links.lock(root)
    if events:
        report(centers(root, events))
