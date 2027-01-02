"""Independent time-domain projections, full complex phase control and recount."""

import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.fft import fft, ifft

HERE = Path(__file__).resolve().parent
n = np.arange(24)
angles = np.outer(n, np.arange(2, 9)) * math.tau / 24
basis = np.column_stack([np.cos(angles), np.sin(angles)])
pulse = (1 - np.cos(math.tau * n / 23)) / 2 * np.cos(math.tau * 5 * n / 24)


def energy(frames):
    return np.square(frames @ basis).sum(axis=-1)


def recount(x, signal, level):
    frames = x.reshape(-1, 24)
    powers = energy(frames)
    added = signal * math.sqrt(10 ** (level / 10) / energy(pulse)) * pulse
    masks = []
    reasons = Counter()
    existing = 0
    for start in range(0, len(frames), 2000):
        mask = 0
        for slot in range(5):
            i = start + 200 + 400 * slot
            before = sorted(powers[i - 160 : i - 40])
            threshold = (before[59] + before[60]) / 2 * 10**0.8
            rival = max(max(powers[i - 40 : i]), max(powers[i + 1 : i + 41]))
            target = energy(frames[i] + added)
            if powers[i] > rival and powers[i] >= threshold:
                existing += 1
                reasons["existing"] += 1
            elif target < threshold:
                reasons["below"] += 1
            elif target <= rival:
                reasons["outscored"] += 1
            else:
                continue
            mask |= 1 << slot
        masks.append(mask)
    return bytes(masks), existing, reasons


def check(folder):
    with (folder / "misses.csv").open() as f:
        pending = {(r["date"], r["arm"], int(r["db"])): r for r in csv.DictReader(f)}
    with (HERE / "daily.csv").open() as f:
        daily = {(r["date"], r["arm"], int(r["db"])): r for r in csv.DictReader(f)}
    breakdown = defaultdict(Counter)
    totals = Counter()
    with (HERE / "inputs.csv").open() as f:
        for row in csv.DictReader(f):
            day = row["date"]
            pcm, rate = sf.read(folder / row["file"], frames=2304000, dtype="int32")
            assert rate == 48000 and len(pcm) == 2304000
            x = pcm / 2**31
            assert max(abs(x.min()), abs(x.max())) < 0.999
            assert np.diff(np.r_[-1, np.flatnonzero(x), len(x)]).max() <= 48
            spectrum = fft(x)
            half = len(x) // 2
            rng = np.random.Generator(np.random.PCG64(int(day.replace("-", ""))))
            phase = math.tau * rng.random(half - 1)
            spectrum[1:half] = abs(spectrum[1:half]) * (np.cos(phase) + 1j * np.sin(phase))
            spectrum[half + 1 :] = spectrum[1:half][::-1].conj()
            control = ifft(spectrum).real
            signal = math.sqrt(np.median(energy(x.reshape(-1, 24))))
            assert signal > 0 and np.median(energy(control.reshape(-1, 24))) > 0
            for arm, audio in [("real", x), ("phase", control)]:
                for level in (8, 14):
                    masks, count, reasons = recount(audio, signal, level)
                    ref = pending.pop((day, arm, level))
                    if masks.hex() != ref["masks"] or count != int(ref["existing"]):
                        raise ValueError((day, arm, level))
                    summary = daily.pop((day, arm, level))

                    def columns(group):
                        return [sum((m >> bit) & 1 for m in group) for bit in range(5)]

                    local = sum(math.prod(columns(masks[j : j + 8])) for j in range(0, 48, 8))
                    assert summary["site"] == ref["site"] == row["file"].split("_")[1]
                    assert [int(v) for v in list(summary.values())[4:]] == [
                        count,
                        masks.count(31),
                        *columns(masks),
                        local,
                    ]
                    key = ref["site"], arm, level
                    breakdown[key].update(reasons)
                    totals[key] += masks.count(31)
    assert not pending and not daily
    for key in sorted(totals):
        print(*key, "blank", totals[key], dict(breakdown[key]))


if __name__ == "__main__":
    check(Path(sys.argv[1]))
