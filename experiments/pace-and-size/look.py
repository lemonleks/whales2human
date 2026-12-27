"""Two trains of clicks in the same seconds, told apart by the direction they come from. Then the pulses inside: 7.49 ms apart in one, 7.10 ms in the other, click after click

    uv run --with numpy==2.5.5 --with scipy==1.18.0 --with matplotlib==3.11.2 python look.py [two-males.png]

Fetches 24 seconds (5 MB) of an open recording from the entrance of the Gulf of Maine, 22 May 2022. Hydrophone by hydrophone the spacing is the same"""

import datetime
import sys
import urllib.request

import numpy as np
from scipy.signal import butter, hilbert, sosfiltfilt

URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/aeon1/aeon_aeon1_amar511.1-2-3-4.16000/audio/AMAR511.20220522T042110Z.wav"
START, SECONDS = 300, 24
TRAINS = {"one": ("#1f5f99", -20, 20), "the other": ("#c8641e", 45, 80)}  # colour, and by how many microseconds hydrophone 4 hears a click later than hydrophone 1


def fetch():
    """The part from START on, samples by hydrophones"""

    def part(a, b):
        return urllib.request.urlopen(urllib.request.Request(URL, headers={"Range": f"bytes={a}-{b}"}), timeout=60).read()

    head = part(0, 4095)
    f, d = head.index(b"fmt ") + 8, head.index(b"data") + 8
    channels, rate = int.from_bytes(head[f + 2 : f + 4], "little"), int.from_bytes(head[f + 4 : f + 8], "little")
    frame = int.from_bytes(head[f + 12 : f + 14], "little")
    raw = np.frombuffer(part(d + START * rate * frame, d + (START + SECONDS) * rate * frame - 1), np.uint8).reshape(-1, channels, frame // channels)
    x = sum(raw[:, :, k].astype(np.int64) << 8 * k for k in range(raw.shape[2]))
    return (x - ((x >> 8 * raw.shape[2] - 1) << 8 * raw.shape[2])).astype(float), rate


def spacing(click, rate, zoom=8):
    """Time between the pulses of one click, ms: where the click is most like itself, 4 to 10 ms later"""
    n = 2048
    r = np.fft.irfft((abs(np.fft.rfft(click, n, axis=0)) ** 2).sum(1), n * zoom)
    r = np.convolve(abs(r[: rate * zoom // 80]), np.ones(24) / 24, "same")
    ms = np.arange(len(r)) / rate / zoom * 1e3
    r[(ms < 4) | (ms > 10)] = 0
    return ms[r.argmax()], r.max() / np.median(r[r > 0])


def later(x, k, rate, zoom=32):
    """By how many microseconds hydrophone 4 hears the click at k later than hydrophone 1. Two directions that differ by some 10 degrees"""
    z = np.fft.rfft(x[k - 30 : k + 50], 512, axis=0)
    r = np.fft.fftshift(np.fft.irfft(z[:, 3] * z[:, 0].conj(), 512 * zoom))
    middle = len(r) // 2
    return (r[middle - 9 * zoom : middle + 9 * zoom].argmax() - 9 * zoom) / zoom / rate * 1e6


if __name__ == "__main__":
    x, rate = fetch()
    x = sosfiltfilt(butter(4, [2000, 7500], "band", fs=rate, output="sos"), x, axis=0)
    level = np.sqrt(np.convolve((x**2).sum(1), np.ones(16) / 16, "same"))
    level /= np.median(level)
    clicks = []
    for k in np.flatnonzero(level > 12):  # 22 dB over the noise
        if not clicks or k - clicks[-1] > 0.02 * rate:
            clicks.append(k)
        elif level[k] > level[clicks[-1]]:
            clicks[-1] = k
    trains = {name: [] for name in TRAINS}
    for k in clicks:
        if 60 < k < len(x) - 400:
            us = later(x, k, rate)
            for name, (_, low, high) in TRAINS.items():
                if low < us < high:
                    ms = spacing(x[k - 40 : k + 260], rate)[0]
                    alone = [spacing(x[k - 40 : k + 260, [c]], rate)[0] for c in range(x.shape[1])]
                    trains[name].append((k, ms))
                    print(f"{START + k / rate:7.2f} s  {20 * np.log10(level[k]):2.0f} dB  {us:+3.0f} microseconds, {name:9s}  pulses {ms:.2f} ms apart, by each hydrophone alone {' '.join(f'{a:.2f}' for a in alone)}")
    for name, v in trains.items():
        v = np.array([(k / rate, ms) for k, ms in v])
        ms, gap = np.median(v[:, 1]), np.diff(v[:, 0])
        print(f"{name}: {len(v)} clicks, pulses {ms:.2f} ms apart in the middle, within 0.1 of it in {np.sum(abs(v[:, 1] - ms) <= 0.1)}. That is {1.257 * ms + 5.736:.1f} m. One click every {np.median(gap[gap < 1]):.2f} s")
    if sys.argv[1:]:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        f, (a, b) = plt.subplots(2, 1, figsize=(11, 6), height_ratios=(1, 1.5))
        t0 = datetime.datetime(2022, 5, 22, 4, 21, 10)
        first, last = (int((s - START) * rate) for s in (317.2, 322.2))
        a.plot(START + np.arange(first, last) / rate, x[first:last, 0] / abs(x[first:last, 0]).max(), lw=0.5, color="0.35")
        for up, (name, v) in zip((1, 0), trains.items()):
            colour = TRAINS[name][0]
            for k, _ in v:
                if first < k < last:
                    a.plot(START + k / rate, 1.12, "v", color=colour, ms=8)
            for k, _ in sorted(v, key=lambda c: -level[c[0]])[:7]:
                p = np.convolve(abs(hilbert(x[k - 60 : k + 260, 0])), np.ones(5) / 5, "same")
                peak = p[30:100].argmax() + 30
                b.plot((np.arange(len(p)) - peak) / rate * 1e3, 46 * up + 20 * np.log10(p / p[peak] + 1e-3), lw=1, alpha=0.6, color=colour)
            ms = np.median([m for _, m in v])
            b.annotate(f"second pulse after {ms:.2f} ms: {1.257 * ms + 5.736:.1f} m", (ms, 46 * up - 8), (ms + 0.7, 46 * up - 3), color=colour, fontsize=10, arrowprops=dict(arrowstyle="-", color=colour))
        a.set_xlim(317.2, 322.2)
        a.set_ylim(-1.1, 1.35)
        a.set_yticks([])
        a.set_xlabel(f"seconds of the recording that begins at {t0:%H:%M:%S} UTC on {t0.day} {t0:%B %Y}. The colour is the direction from which the click comes", fontsize=9)
        b.set_xlim(-1.5, 11.5)
        b.set_ylim(-31, 50)
        b.set_yticks([])
        b.set_xlabel("ms after the first pulse. The seven loudest clicks from each direction laid on each other, loudness in dB", fontsize=9)
        plt.tight_layout()
        plt.savefig(sys.argv[1], dpi=110)
