"""Killer whale calls and sperm whale clicks in the daily 16 kHz files of the MARS hydrophone off Monterey. The method is in plan.md.

  python3 monterey.py scan DAYS OUT K N    every Nth day of the list DAYS from K on, one line for each ten minutes

Killer whales: MBARI's detector orca_v10 (Edgington and Ryan 2026) on Google's Perch V2, in windows of 5 s. Its files go into port/ and mbari/, see the guide.
Sperm whales: the chain of clicks of one whale in every minute, as in T-2565, between 2.5 and 7.5 kHz.
Could a whale have been heard? Into every minute one whale from library.json is laid as loud as it was, and searched for in the same way.
"""

import base64
import concurrent.futures
import datetime
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request
import zlib

import numpy as np
from scipy import fft, signal

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE / "port"), str(HERE.parent / "air-gun-pause"), str(HERE.parent / "air-gun-beat")]
import air_gun_pause as g

UTC, FS, HEAD = datetime.UTC, 16000, 332  # samples a second, bytes before the first sample
CHUNK, MINUTE, WINDOW = 600, 60, 5  # s
BAND, STEP = (2500.0, 7500.0), 0.00025  # Hz and s, for clicks
LIBRARY = json.loads((HERE / "library.json").read_text())  # minutes with a sperm whale from April 2018: click times, heights in dB of full scale


def url(day):
    return f"https://pacific-sound-16khz.s3.amazonaws.com/{day[:4]}/{day[5:7]}/MARS-{day.replace('-', '')}T000000Z-16kHz.wav"


def sound(day, start, seconds):
    """Samples of a day from `start` s on, as numbers between -1 and 1. Fewer if the file ends, none if there is no file."""
    a = HEAD + start * FS * 3
    ask = urllib.request.Request(url(day), headers={"Range": f"bytes={a}-{a + seconds * FS * 3 - 1}"})
    for wait in (3, 10, 30, 90, None):
        try:
            with urllib.request.urlopen(ask, timeout=90) as r:
                b = np.frombuffer(r.read(), np.uint8)
            b = b[: len(b) // 3 * 3].reshape(-1, 3).astype(np.int32)
            return ((b[:, 0] | b[:, 1] << 8 | b[:, 2] << 16) << 8 >> 8).astype(np.float32) / 2**23
        except urllib.error.HTTPError as e:
            if e.code in (404, 416):  # no such file, or it ends before
                return np.zeros(0, np.float32)
            if wait is None:
                raise
        except OSError:
            if wait is None:
                raise
        time.sleep(wait)


def level(x):
    """Size of the sound between 2.5 and 7.5 kHz every 0.25 ms."""
    n = fft.next_fast_len(len(x), real=True)
    spec = fft.rfft(x - x.mean(), n)
    p, q = int(BAND[0] * n / FS), int(BAND[1] * n / FS)
    size = int(2 ** np.ceil(np.log2(max((q - p) * 2, n / FS / STEP))))
    part = np.zeros(size, np.complex64)
    part[: q - p] = spec[p:q] * signal.windows.tukey(q - p, 0.1).astype(np.float32)
    env = np.abs(fft.ifft(part)) * (size / n * 2)
    tick = n / FS / size
    k = max(1, round(STEP / tick))
    m = size // k * k
    t = (np.arange(m // k) * k + (k - 1) / 2) * tick
    return t, np.sqrt(np.mean(env[:m].reshape(-1, k) ** 2, axis=1))


def lay(t, env, times, heights):
    """Clicks of 1 ms on top of the sound, as loud as they were (dB of full scale)."""
    out, step = env.astype(float) ** 2, t[1] - t[0]
    k = max(1, round(0.001 / step))
    for c, h in zip(times, heights):
        i = round((c - t[0]) / step - k / 2)
        if 0 <= i and i + k <= len(out):
            out[i : i + k] += 10 ** (h / 10)
    return np.sqrt(out)


def search(t, env, seed):
    at, q = g.a.clicks(t, env)
    return g.whale(np.round(at, 4), np.round(q, 1), seed) if len(at) >= g.a.MIN_CLICKS else None


def whales(x, seed):
    """For every full minute: the clicks of one sperm whale (times in s, heights in dB) or nothing, the background in dB, and whether a laid whale is found."""
    t, env = level(x)
    found, noise, laid = [], [], []
    for i in range(len(x) // (MINUTE * FS)):
        w = slice(*np.searchsorted(t, (i * MINUTE, (i + 1) * MINUTE)))
        f = search(t[w], env[w], seed + i)
        found.append(f and [np.round(f[0], 3).tolist(), np.round(f[1], 1).tolist()])
        noise.append(round(float(20 * np.log10(np.median(env[w]) + 1e-12)), 1))
        times, heights = LIBRARY[np.random.default_rng([seed, i]).integers(len(LIBRARY))]
        times = np.array(times) + i * MINUTE
        f = search(t[w], lay(t[w], env[w], times, heights), seed + i)
        laid.append(
            int(bool(f) and np.mean(np.abs(np.asarray(f[0])[:, None] - times).min(axis=1) <= 0.005) >= 0.5)
        )  # its own clicks, not those of another whale
    return found, noise, laid


class Detector:
    """orca_v10: five numbers for each window. The file is plain JSON."""

    def __init__(self):
        import openvino
        import torch
        from perch_embedder_torch import PerchModel

        j = json.loads((HERE / "mbari/orca_v10.pt").read_text())
        self.names = j["classes"]
        self.weights = np.frombuffer(base64.b64decode(j["beta"]), np.float32).reshape(-1, len(self.names))
        self.bias = np.frombuffer(base64.b64decode(j["beta_bias"]), np.float32)
        model = PerchModel(str(HERE / "port/perch_weights")).eval()
        self.torch, self.front = torch, model.frontend
        with torch.no_grad():
            net = openvino.convert_model(model.embedder, example_input=torch.zeros(8, 500, 128))
        net.reshape([-1, 500, 128])
        self.net = openvino.Core().compile_model(net, "CPU", {"PERFORMANCE_HINT": "THROUGHPUT", "INFERENCE_PRECISION_HINT": "f32"})
        self.queue = openvino.AsyncInferQueue(self.net)

    def __call__(self, x):
        w = x[: len(x) // (WINDOW * FS) * WINDOW * FS].reshape(-1, WINDOW * FS)
        y = signal.resample_poly(w, 2, 1, axis=1)
        y = (y * 0.25 / np.maximum(np.abs(y).max(axis=1, keepdims=True), 1e-12)).astype(np.float32)
        got = {}
        self.queue.set_callback(lambda r, i: got.__setitem__(i, r.get_output_tensor(0).data.copy()))
        with self.torch.no_grad():
            for i in range(0, len(y), 8):
                self.queue.start_async({0: self.front(self.torch.from_numpy(y[i : i + 8])).numpy()}, i)
        self.queue.wait_all()
        return np.concatenate([got[i] for i in sorted(got)]) @ self.weights + self.bias if got else np.zeros((0, len(self.names)))


def scan(days, out):
    detect = Detector()
    out = pathlib.Path(out)
    out.touch()
    with out.open("rb+") as f:
        f.truncate(f.read().rfind(b"\n") + 1)
    done = {(r["day"], r["start"]) for r in map(json.loads, out.read_text().splitlines())}
    todo = [(d, s) for d in days for s in range(0, 86400, CHUNK) if (d, s) not in done]
    with concurrent.futures.ThreadPoolExecutor(4) as load, concurrent.futures.ProcessPoolExecutor(3) as search, out.open("a") as f:
        ahead = 8
        sounds = {}
        for n, (day, start) in enumerate(todo):
            for j in todo[n : n + ahead]:
                if j not in sounds:
                    sounds[j] = load.submit(sound, *j, CHUNK)
            x = sounds.pop((day, start)).result()
            r = {"day": day, "start": start, "seconds": round(len(x) / FS, 1)}
            if len(x) >= MINUTE * FS:
                clicks = search.submit(whales, x, zlib.crc32(f"{day} {start}".encode()) % 2**31)
                r["calls"] = np.round(detect(x), 2).tolist()
                r["whale"], r["noise"], r["laid"] = clicks.result()
                r["rms"] = round(float(20 * np.log10(np.std(x) + 1e-12)), 1)
            f.write(json.dumps(r, separators=(",", ":")) + "\n")
            f.flush()
            if start == 0:
                print(day, time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "scan" and len(rest) == 4:
        scan(pathlib.Path(rest[0]).read_text().split()[int(rest[2]) :: int(rest[3])], rest[1])
    else:
        sys.exit(__doc__)
