"""Two males in one recording, each of them now with a click every 1.5 to 2 s, now every half a second. The time between the pulses inside their clicks stays the same

    uv run --with numpy==2.5.5 --with scipy==1.18.0 --with soundfile==0.14.0 --with matplotlib==3.11.2 python both-paces.py [both-paces.png]

Fetches one open recording (55 MB) from the recorder 85 km inside the Gulf of Maine, 21 July 2022. The clicks are sorted by the side they come from and by nothing else"""

import io
import sys
import urllib.request

import numpy as np
import soundfile
from look import spacing
from scipy.signal import butter, hilbert, sosfiltfilt

URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/aeon2/aeon_aeon2_amar507.1-2-3-4.16000/audio/AMAR507.20220721T050110Z.flac"
MALES = {"from the northeast": (200, 340), "from the south": (-260, -190)}  # by how many microseconds hydrophone 2 hears a click later than hydrophone 1
FAST, SLOW = 0.6, 0.8  # s between clicks: the rule calls these a social group and an adult male


def later(click, rate, zoom=32):
    """By how many microseconds hydrophone 2 hears the click later than hydrophone 1"""
    z = np.fft.rfft(click[:, :2], 512, axis=0)
    r = np.fft.fftshift(np.fft.irfft(z[:, 1] * z[:, 0].conj(), 512 * zoom))
    middle = len(r) // 2
    return (r[middle - 9 * zoom : middle + 9 * zoom].argmax() - 9 * zoom) / zoom / rate * 1e6


def together(x, clicks, rate):
    """The pulses of many clicks laid on each other: their spacing in ms, and the mean loudness after the first pulse in dB"""
    ms = spacing(np.hstack([x[k - 40 : k + 260] / np.linalg.norm(x[k - 40 : k + 260]) for k in clicks]), rate)[0]
    p = []
    for k in clicks:
        e = (abs(hilbert(x[k - 60 : k + 300], axis=0)) ** 2).sum(1)
        top = e[30:100].argmax() + 30
        p.append(e[top - 25 : top + 195] / e[top])
    return ms, 10 * np.log10(np.convolve(np.mean(p, axis=0), np.ones(5) / 5, "same"))


if __name__ == "__main__":
    x, rate = soundfile.read(io.BytesIO(urllib.request.urlopen(URL, timeout=300).read()))
    x = sosfiltfilt(butter(4, [2000, 7500], "band", fs=rate, output="sos"), x, axis=0)
    level = np.sqrt(np.convolve((x**2).sum(1), np.ones(16) / 16, "same"))
    level /= np.median(level)
    clicks = []
    for k in np.flatnonzero(level > 5):  # 14 dB over the noise
        if not clicks or k - clicks[-1] > 0.02 * rate:
            clicks.append(k)
        elif level[k] > level[clicks[-1]]:
            clicks[-1] = k
    clicks = [k for k in clicks if 60 < k < len(x) - 400]
    side = np.array([later(x[k - 30 : k + 50], rate) for k in clicks])
    found = {}
    for name, (low, high) in MALES.items():
        own = []
        for k in np.array(clicks)[(side > low) & (side < high)]:
            if not own or k - own[-1] > 0.15 * rate:  # what comes sooner is an echo or a creak
                own.append(k)
        own = np.array(own)
        gap = np.diff(own) / rate
        steady = np.r_[False, abs(np.diff(np.log(gap))) < 0.2]  # as long as the one before, within a fifth
        parts = {word: own[1:][steady & k] for word, k in (("0.6 s or less", gap <= FAST), ("0.8 s or more", (gap >= SLOW) & (gap < 2.5)))}
        found[name] = own / rate, gap, {word: (len(k), *together(x, k, rate)) for word, k in parts.items()}
        print(f"{name}: {len(own)} clicks. " + ". ".join(f"{word} after the last: {n} clicks, pulses {ms:.2f} ms apart, {1.257 * ms + 5.736:.1f} m" for word, (n, ms, _) in found[name][2].items()))
        for a in range(0, int(len(x) / rate), 60):
            g = gap[steady & (own[1:] >= a * rate) & (own[1:] < (a + 60) * rate) & (gap < 2.5)]
            print(f"   minute {a // 60 + 1}: {len(g):3d} steady gaps" + (f", {np.percentile(g, 10):.2f} to {np.percentile(g, 90):.2f} s, middle {np.median(g):.2f}" if len(g) > 4 else ""))
    if sys.argv[1:]:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        f, axes = plt.subplots(2, 2, figsize=(13, 7), width_ratios=(2.2, 1), sharex="col")
        for (name, (t, gap, parts)), (a, b) in zip(found.items(), axes):
            a.axhspan(0, FAST, color="#c8641e", alpha=0.10, lw=0)
            a.axhspan(SLOW, 2.4, color="#1f5f99", alpha=0.10, lw=0)
            a.scatter(t[1:], gap, s=7, color=np.where(gap <= FAST, "#c8641e", np.where(gap >= SLOW, "#1f5f99", "0.5")), lw=0)
            a.set_ylim(0, 2.4)
            a.set_xlim(0, len(x) / rate)
            a.set_ylabel("time between clicks, s")
            a.set_title(f"The male {name}", loc="left", fontsize=11)
            a.text(len(x) / rate - 6, 2.27, "by the rule an adult male", color="#1f5f99", ha="right", va="top", fontsize=9)
            a.text(len(x) / rate - 6, 0.06, "by the rule a social group", color="#c8641e", ha="right", va="bottom", fontsize=9)
            for (word, (n, ms, p)), colour in zip(parts.items(), ("#c8641e", "#1f5f99")):
                b.plot((np.arange(len(p)) - 25) / rate * 1e3, p, color=colour, lw=1.4, label=f"{n} clicks, {word}: second pulse after {ms:.2f} ms")
                b.axvline(ms, color=colour, lw=0.8, ls=":")
            b.set_xlim(-1.5, 11.5)
            b.legend(fontsize=8, frameon=False, loc="upper right")
            b.set_yticks([])
        axes[1, 0].set_xlabel("seconds of the recording that begins at 05:01:10 UTC on 21 July 2022")
        axes[1, 1].set_xlabel("ms after the first pulse. Mean loudness in dB")
        plt.tight_layout()
        plt.savefig(sys.argv[1], dpi=100)
