"""Reproduce the sample from public sound: python3 scan.py PORT ORCA_V10 [SAMPLE].

Another model (GPT-6.3 Astra) wrote this from plan.md alone, including the
plans it links to, without seeing the first program. These assumptions were
confirmed afterwards: signed little-endian PCM decoded to float32; peak
normalization to 0.25, classifier columns in file order and alarms on rounded
scores; no upper-band test, original relative heights, absolute changes of
natural log intervals; rounded two-second blocks from the first level and
peaks in relative dB; minute-relative library times, restarting the shuffle
seed, and counting matches as a fraction of the recovered chain.
"""

import argparse
import base64
import gzip
import itertools
import json
import sys
import urllib.request
import zlib
from pathlib import Path

import numpy as np
import torch
from scipy import fft, signal

HERE = Path(__file__).resolve().parent
M = 2**23
STEP = 3 * 600 / M


def sound(day, start):
    """Fetch only the requested ten minutes and decode packed signed PCM."""
    url = f"https://pacific-sound-16khz.s3.us-west-2.amazonaws.com/{day[:4]}/{day[5:7]}/MARS-{day.replace('-', '')}T000000Z-16kHz.wav"
    first = 332 + start * 48000
    size = 600 * 48000
    span = f"{first}-{first + size - 1}"
    request = urllib.request.Request(url, headers={"Range": f"bytes={span}"})
    with urllib.request.urlopen(request, timeout=120) as response:
        if response.status != 206 or not response.headers.get("Content-Range", "").startswith(f"bytes {span}/"):
            raise ValueError(f"Unexpected byte range for {day} {start}")
        data = response.read()
    if len(data) != size:
        raise ValueError(f"Incomplete audio for {day} {start}")
    pcm = np.frombuffer(data, "u1").reshape(-1, 3)
    samples = (pcm[:, 2].view("i1").astype("i4") << 16) + (pcm[:, 1].astype("i4") << 8) + pcm[:, 0]
    return samples.astype("f4") / 8388608.0


def detector(port, weights):
    """Load the port and the five-column linear classifier once."""
    sys.path.insert(0, str(port.resolve()))
    from perch_embedder_torch import PerchModel

    # Keep the port's float64 spectrogram frontend; its output and the network are float32.
    model = PerchModel(port / "perch_weights").eval()
    params = json.loads(weights.read_text())
    if params["classes"] != ["dolphin_call", "humpback_song", "orca_call", "other", "ship_noise"]:
        raise ValueError("Unexpected orca_v10 class order")
    beta = np.frombuffer(base64.b64decode(params["beta"]), "<f4").reshape(1536, 5)
    bias = np.frombuffer(base64.b64decode(params["beta_bias"]), "<f4")
    return model, beta, bias


@torch.inference_mode()
def calls(samples, model, beta, bias):
    """Return detector scores in integer hundredths, processing eight windows at a time."""
    scores = np.empty((120, 5), dtype=np.int32)
    for i, block in enumerate(samples.reshape(15, 8, 80000)):
        audio = signal.resample_poly(block, 2, 1, axis=1)
        peak = np.max(abs(audio), axis=1, keepdims=True)
        np.divide(audio, peak, out=audio, where=peak != 0)
        audio *= 0.25
        embedding = model(torch.from_numpy(audio)).numpy()
        scores[8 * i : 8 * i + 8] = np.rint((embedding @ beta + bias).astype(float) * 100)
    return scores


def alarms(scores):
    """Apply the three alarm rules in hundredths, including the song veto."""
    dolphin, song, orca, _, ship = scores.T
    return np.array([(orca > 231) & (orca - song >= 200), dolphin > 193, ship > 181])


def chain(times, heights):
    """Keep the best path into each pair, then trace back the highest-scoring path."""
    n = len(times)
    reward = np.minimum(heights, 30) / 15
    # Row j, column k represents an ordinary edge from k to j. A pause resets both costs.
    scores = np.full((n, n), -np.inf)
    pace = np.empty((n, n))
    parent = np.empty((n, n), int)
    best = reward.copy()
    previous = np.full(n, -1)
    lower, upper = np.searchsorted(times, times[:, None] + [0.35, 2.2]).T
    for j in range(n):
        fresh, source = reward[j], -1
        left = np.searchsorted(times, times[j] - 10)
        right = np.searchsorted(times, times[j] - 2.2, side="right")
        if right > left:
            k = left + best[left:right].argmax()
            if best[k] > 4:
                fresh += best[k] - 4
                source = k
        if fresh > best[j]:
            best[j], previous[j] = fresh, source

        a, b = lower[j], upper[j]
        if a == b:
            continue
        # All possible next clicks compete against beginning a stretch at j.
        intervals = np.log(times[a:b] - times[j])
        candidate = np.full(b - a, fresh - 1)
        predecessor = np.full(b - a, source)
        speed = intervals.copy()
        incoming = np.flatnonzero(np.isfinite(scores[j, :j]))
        if incoming.size:
            for shift, cost in [(0, 0), (np.log(2), 1.5)]:
                adjusted = intervals - shift
                options = scores[j, incoming, None] - np.minimum(4, 50 * (pace[j, incoming, None] - adjusted) ** 2) - cost
                choice = options.argmax(0)
                value = options[choice, np.arange(b - a)]
                take = value > candidate
                candidate[take] = value[take]
                predecessor[take] = incoming[choice[take]]
                speed[take] = adjusted[take]
        candidate += reward[a:b] - np.minimum(3, (heights[a:b] - heights[j]) ** 2 / 50)
        scores[a:b, j], pace[a:b, j], parent[a:b, j] = candidate, speed, predecessor
        take = candidate > best[a:b]
        best[a:b][take] = candidate[take]
        previous[a:b][take] = j

    j = best.argmax()
    value = best[j]
    path = [j]
    k = previous[j]
    while k >= 0:
        path.append(k)
        j, k = k, (parent[j, k] if np.isfinite(scores[j, k]) else previous[k])
    return value, path[::-1]


def detect(power, first_time, seed):
    """Find the strongest click chain and test its regularity and five shuffled controls."""
    level = np.sqrt(np.convolve(power, np.full(5, 0.2), "same"))
    block = round(2 / STEP)
    medians = [np.median(level[a : a + block]) for a in range(0, len(level) - block // 2, block)]
    background = np.interp(np.arange(len(level)), (np.arange(len(medians)) + 0.5) * block, medians)
    db = 20 * np.log10(level / background)
    peaks = signal.find_peaks(db, height=7, distance=round(0.03 / STEP))[0]
    if peaks.size < 25:
        return None
    if peaks.size > 400:
        peaks = np.sort(peaks[np.argsort(db[peaks])[-400:]])
    times = (first_time + peaks * STEP).round(4)
    heights = db[peaks].round(1)
    adjusted = 1.5 * (heights - 5)
    score, path = chain(times, adjusted)
    clicks = times[path]
    if len(clicks) < 25 or clicks[-1] - clicks[0] <= 20:
        return None
    if not 0.004 <= np.median(abs(np.diff(np.log(np.diff(clicks))))) <= 0.15:
        return None
    rng = np.random.default_rng([20261223, seed])
    for _ in range(5):
        moved = times + rng.uniform(-0.5, 0.5, len(times))
        order = moved.argsort()
        if score <= 1.5 * chain(moved[order], adjusted[order])[0]:
            return None
    return clicks, heights[path]


def band_power(samples):
    """Form squared levels in the click band over the whole ten-minute stretch."""
    spectrum = fft.rfft(samples - samples.mean())[1500000:4500000]
    spectrum *= signal.windows.tukey(len(spectrum), 0.1)
    amplitude = abs(fft.ifft(spectrum, n=M)) * (2 * M / len(samples))
    return (amplitude[: M // 3 * 3].reshape(-1, 3) ** 2).mean(1)


def lay_whale(power, first_time, minute, checksum, library):
    """Add library clicks in place after measuring the original minute, then search again."""
    times, heights = library[np.random.default_rng([checksum, minute]).integers(len(library))]
    times = np.array(times) + 60 * minute
    starts = np.rint((times - first_time) / STEP - 2.5).astype(int)
    for start, height in zip(starts, heights):
        power[max(start, 0) : start + 5] += 10 ** (height / 10)
    found = detect(power, first_time, checksum + minute)
    return found is not None and np.mean(np.min(abs(found[0][:, None] - times), axis=1) <= 0.005) >= 0.5


def compare(samples, row, library, classifier):
    """Count agreements and opportunities, counting unmatched clicks on either side."""
    calculated = calls(samples, *classifier)
    expected = np.rint(np.array(row["calls"]) * 100).astype(int)
    counts = np.zeros((6, 2), dtype=int)
    counts[4] = np.count_nonzero(calculated == expected), calculated.size
    flags = alarms(calculated)
    counts[5] = np.count_nonzero(flags == alarms(expected)), flags.size
    checksum = zlib.crc32(f"{row['day']} {row['start']}".encode()) % 2**31
    power = band_power(samples)
    times = (np.arange(len(power)) * 3 + 1) * (600 / M)
    limits = times.searchsorted(np.arange(11) * 60)
    for i, (left, right) in enumerate(itertools.pairwise(limits)):
        section = power[left:right]
        noise = round(float(20 * np.log10(np.median(np.sqrt(section)))), 1)
        counts[2] += [noise == row["noise"][i], 1]
        found = detect(section, times[left], checksum + i)
        reference = row["whale"][i]
        counts[0] += [(found is None) == (reference is None), 1]
        if found is None and reference is None:
            laid = lay_whale(section, times[left], i, checksum, library)
            counts[3] += [laid == row["laid"][i], 1]
        elif found is None or reference is None:
            counts[1, 1] += len((found or reference)[0])
        else:
            # Neighbours in each chain are at least 350 ms apart, so matches are unique.
            close = abs(found[0][:, None] - reference[0]) <= 0.001000001
            similar = abs(found[1][:, None] - reference[1]) <= 0.100000001
            counts[1] += [np.count_nonzero(close & similar), len(found[0]) + len(reference[0]) - close.sum()]
    return counts


def report(label, counts):
    """Print matching counts over the number compared for each measurement."""
    fields = ["whale", "clicks", "noise", "laid", "calls", "alarms"]
    print(label, *(f"{name}={good}/{total}" for name, (good, total) in zip(fields, counts)), flush=True)


def main():
    """Compare each sample row with a new measurement of its public recording."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("PORT", type=Path)
    parser.add_argument("ORCA_V10", type=Path)
    parser.add_argument("SAMPLE", type=Path, nargs="?", default=HERE / "sample.jsonl.gz")
    args = parser.parse_args()
    library = json.loads((HERE.parent / "library.json").read_text())
    torch.set_num_threads(2)
    classifier = detector(args.PORT, args.ORCA_V10)
    total = np.zeros((6, 2), dtype=int)
    with gzip.open(args.SAMPLE, "rt") as sample:
        for line in sample:
            row = json.loads(line)
            day, start = row["day"], row["start"]
            counts = compare(sound(day, start), row, library, classifier)
            report(f"{day} {start}", counts)
            total += counts
    report("Total", total)


if __name__ == "__main__":
    main()
