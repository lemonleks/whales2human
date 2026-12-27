"""One male at both paces within one recording: a click every 1.5 to 2 s, and then every half a second. The time between the pulses inside his clicks stays the same

    uv run --with numpy==2.5.5 --with scipy==1.18.0 --with soundfile==0.14.0 --with matplotlib==3.11.2 python both-paces.py one|two [PICTURE.png]

one: a whale on 6 September 2023. Another one, from another side, gives nine faint clicks in the seconds 141 to 144, and is left out. two: two males at once, 21 July 2022.
The clicks are sorted by the side they come from and by nothing else. Fetches an open recording (55 MB) from 85 km inside the Gulf of Maine"""

import datetime
import io
import sys
import urllib.request

import numpy as np
import soundfile
from look import spacing
from scipy.signal import butter, hilbert, sosfiltfilt

ARCHIVE = "https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/"
RECORDINGS = {  # and by how many microseconds hydrophones 2, 3 and 4 hear the clicks of a whale later than hydrophone 1, give or take
    "one": ("aeon2-ecs/aeon_aeon2-ecs_amar705.1-2-3-4.16000/audio/AMAR705.20230906T032128Z.flac", {"One whale": ((265, 5, -185), (50, 50, 55))}),
    "two": (
        "aeon2/aeon_aeon2_amar507.1-2-3-4.16000/audio/AMAR507.20220721T050110Z.flac",
        {"The male from the northeast": ((270, 5, -180), (55, 50, 60)), "The male from the south": ((-230, 97, 55), (35, 25, 80))},
    ),
}
FAST, SLOW = 0.6, 0.8  # s between clicks: the rule calls these a social group and an adult male


def later(click, rate, zoom=32):
    """By how many microseconds hydrophones 2, 3 and 4 hear the click later than hydrophone 1"""
    z = np.fft.rfft(click, 512, axis=0)
    r = np.fft.fftshift(np.fft.irfft(z[:, 1:] * z[:, :1].conj(), 512 * zoom, axis=0), axes=0)
    middle = len(r) // 2
    return (r[middle - 9 * zoom : middle + 9 * zoom].argmax(0) - 9 * zoom) / zoom / rate * 1e6


def loudest(x, clicks, rate, many=30):
    """The loudest clicks: the time between their pulses in ms taken together, the same one by one, and their mean loudness after the first pulse in dB"""
    clicks = sorted(clicks, key=lambda k: -abs(x[k - 5 : k + 30]).max())[:many]
    cut = [x[k - 40 : k + 260] for k in clicks]
    mean = 0
    for k in clicks:
        e = (abs(hilbert(x[k - 60 : k + 300], axis=0)) ** 2).sum(1)
        top = e[30:100].argmax() + 30
        mean = mean + e[top - 25 : top + 195] / e[top] / len(clicks)
    return spacing(np.hstack([c / np.linalg.norm(c) for c in cut]), rate)[0], np.array([spacing(c, rate)[0] for c in cut]), 10 * np.log10(np.convolve(mean, np.ones(5) / 5, "same"))


if __name__ == "__main__":
    path, males = RECORDINGS[sys.argv[1]]
    begins = datetime.datetime.strptime(path.split(".")[-2], "%Y%m%dT%H%M%SZ")
    x, rate = soundfile.read(io.BytesIO(urllib.request.urlopen(ARCHIVE + path, timeout=300).read()))
    x = sosfiltfilt(butter(4, [2000, 7500], "band", fs=rate, output="sos"), x, axis=0)
    level = np.sqrt(np.convolve((x**2).sum(1), np.ones(16) / 16, "same"))
    level /= np.median(level)
    clicks = []
    for k in np.flatnonzero(level > 4):  # 12 dB over the noise
        if not clicks or k - clicks[-1] > 0.02 * rate:
            clicks.append(k)
        elif level[k] > level[clicks[-1]]:
            clicks[-1] = k
    clicks = [k for k in clicks if 60 < k < len(x) - 400]
    side = np.array([later(x[k - 30 : k + 50], rate) for k in clicks])
    found = {}
    for name, (delay, give) in males.items():
        own = []
        for k in np.array(clicks)[(abs(side - delay) < give).all(1)]:
            if not own or k - own[-1] > 0.15 * rate:  # what comes sooner is an echo or a creak
                own.append(k)
        own = np.array(own)
        gap = np.diff(own) / rate
        steady = np.r_[False, abs(np.diff(np.log(gap))) < 0.2]  # as long as the one before, within a fifth
        parts = {word: own[1:][steady & k] for word, k in (("0.6 s or less", gap <= FAST), ("0.8 s or more", (gap >= SLOW) & (gap < 2.5)))}
        found[name] = own / rate, gap, {word: loudest(x, k, rate) for word, k in parts.items()}
        print(f"{name}: {len(own)} clicks")
        run = np.flatnonzero((own[1:] > 110 * rate) & (own[1:] < 141.5 * rate)) if sys.argv[1] == "one" else []
        if len(run):
            print(f"   from {own[1:][run[0]] / rate:.0f} to {own[1:][run[-1]] / rate:.0f} s the gaps fall from {gap[run[0]]:.2f} to {gap[run[-1]]:.2f} s, none is longer than the one before by more than {max(np.exp(np.diff(np.log(gap[run]))).max() - 1, 0):.0%}")
        for word, k in parts.items():
            ms, single, _ = found[name][2][word]
            print(f"   {word} after the last: {len(k)} clicks. In the {len(single)} loudest together the pulses are {ms:.2f} ms apart, {1.257 * ms + 5.736:.1f} m. One by one within 0.15 ms of it in {np.sum(abs(single - ms) <= 0.15)}")
        if sys.argv[1] == "one":  # its clicks come again off the surface and the floor, after 32 to 36 ms and after 87 to 92
            slow = own[(own > 56 * rate) & (own < 130 * rate)]
            echoes = [spacing(np.hstack([x[k + int(a * rate) : k + int(b * rate)] / np.linalg.norm(x[k + int(a * rate) : k + int(b * rate)]) for k in slow]), rate)[0] for a, b in ((-0.002, 0.025), (0.031, 0.058), (0.085, 0.112))]
            print(f"   {len(slow)} clicks from 56 to 130 s: pulses {echoes[0]:.2f} ms apart in the first sound, {echoes[1]:.2f} in the first echo, {echoes[2]:.2f} in the second")
        for a, b in ((0, 300), (300, 600)):  # as the rule looks: which step of 0.1 s is the fullest in five minutes
            h = np.histogram(gap[(own[1:] >= a * rate) & (own[1:] < b * rate)], np.arange(3, 21) / 10)[0]
            print(f"   {a} to {b} s: of {h.sum()} gaps from 0.3 to 2 s most, {h.max()}, between {0.3 + 0.1 * h.argmax():.1f} and {0.4 + 0.1 * h.argmax():.1f} s")
        for a in range(0, int(len(x) / rate), 60):
            g = gap[steady & (own[1:] >= a * rate) & (own[1:] < (a + 60) * rate) & (gap < 2.5)]
            print(f"   minute {a // 60 + 1}: {len(g):3d} steady gaps" + (f", {np.percentile(g, 10):.2f} to {np.percentile(g, 90):.2f} s, middle {np.median(g):.2f}" if len(g) > 4 else ""))
    if sys.argv[2:]:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        f, axes = plt.subplots(len(males), 2, figsize=(13, 0.4 + 3.4 * len(males)), width_ratios=(2.2, 1), sharex="col", squeeze=False)
        for (name, (t, gap, parts)), (a, b) in zip(found.items(), axes):
            a.axhspan(0, FAST, color="#c8641e", alpha=0.10, lw=0)
            a.axhspan(SLOW, 2.4, color="#1f5f99", alpha=0.10, lw=0)
            a.scatter(t[1:], gap, s=7, color=np.where(gap <= FAST, "#c8641e", np.where(gap >= SLOW, "#1f5f99", "0.5")), lw=0)
            a.set_ylim(0, 2.4)
            a.set_xlim(0, len(x) / rate)
            a.set_ylabel("time between clicks, s")
            a.set_title(name, loc="left", fontsize=11)
            a.text(len(x) / rate - 6, 2.27, "by the rule an adult male", color="#1f5f99", ha="right", va="top", fontsize=9)
            a.text(len(x) / rate - 6, 0.06, "by the rule a social group", color="#c8641e", ha="right", va="bottom", fontsize=9)
            for (word, (ms, _, mean)), colour, up in zip(parts.items(), ("#c8641e", "#1f5f99"), (0, 21)):
                b.plot((np.arange(len(mean)) - 25) / rate * 1e3, up + mean, color=colour, lw=1.6)
                b.axvline(ms, color=colour, lw=0.8, ls=":")
                b.text(11.3, up + 0.5, f"{word}: second pulse after {ms:.2f} ms", color=colour, ha="right", va="top", fontsize=9)
            b.set_xlim(-1.5, 11.5)
            b.set_ylim(-24, 24)
            b.set_yticks([])
        axes[-1, 0].set_xlabel(f"seconds of the recording that begins at {begins:%H:%M:%S} UTC on {begins.day} {begins:%B %Y}")
        axes[-1, 1].set_xlabel("ms after the first pulse. Mean of the 30 loudest clicks, dB")
        plt.tight_layout()
        plt.savefig(sys.argv[2], dpi=100)
