"""Run a published program unedited on displaced and planted copies of its inputs.

Planted arrays reach the program through wrapped readers. Files on disk stay original,
so the program's own checksum tests still hold.
"""
import contextlib, csv, hashlib, io, os, runpy, sys, time, traceback
from pathlib import Path
import numpy as np

SEED = 20261224
HALF = bool(os.environ.get("W2H_HALF"))


class Done(BaseException):
    """Raised from stdout once the decision rule is settled."""


class Tap(io.StringIO):
    def __init__(self, stop=None):
        super().__init__()
        self.stop, self.part = stop, ""

    def write(self, s):
        super().write(s)
        if self.stop:
            self.part += s
            while "\n" in self.part:
                line, self.part = self.part.split("\n", 1)
                if self.stop(line, self):
                    raise Done
        return len(s)


def run(program, argv, stop=None):
    """Return everything the program printed; stop(line, tap) may end it early."""
    tap, old = Tap(stop), sys.argv
    sys.argv = [str(program), *map(str, argv)]
    try:
        with contextlib.redirect_stdout(tap):
            try:
                runpy.run_path(str(program), run_name="__main__")
            except Done:
                pass
            except SystemExit as e:
                if e.code not in (0, None):
                    raise RuntimeError(f"program exit {e.code}")
    finally:
        sys.argv = old
    return tap.getvalue()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rng(test, cell, draw):
    return np.random.default_rng([SEED, test, cell, draw])


def ramp(u):
    """Raised cosine from 0 to 1 on u in [0, 1]."""
    return (1 - np.cos(np.pi * np.clip(u, 0, 1))) / 2


def pulse(t, start, rise, hold_until, back_until):
    """Envelope on times t: up over `rise`, held to start+hold_until, zero at start+back_until."""
    x = t - start
    return ramp(x / rise) * (1 - ramp((x - hold_until) / (back_until - hold_until)))


def displacement(r, lo=60, hi=300):
    if HALF:                       # check of the plan, section 10: half the range
        hi = (lo + hi) / 2
    return r.uniform(lo, hi) * r.choice([-1, 1])


def displace(a, k):
    """Move a record by k samples; samples with no source become missing."""
    out = np.full(np.shape(a), np.nan, dtype=float)
    n = len(a)
    if k >= 0:
        out[k:] = a[:n - k]
    else:
        out[:k] = a[-k:]
    return out


def bouts(times, gap=10.0):
    """Cues that can start an answer: more than gap s after the last cue that could."""
    times = np.asarray(times, float)
    first, last = [], -np.inf
    for i in np.argsort(times, kind="stable"):
        if times[i] - last > gap:
            first.append(i)
            last = times[i]
    return np.array(first, int)


def responders(r, n, q, vary=None):
    """Which of n bouts answer. vary: array of date labels, for a share that differs by date."""
    if vary is None:
        return r.random(n) < q
    p = {d: (r.beta(2 * q, 2 * (1 - q)) if q < 1 else 1.0) for d in sorted(set(vary))}
    return r.random(n) < np.array([p[d] for d in vary])


def ordinary(test, real=False):
    """The ordinary move: median over the cases scored in displaced worlds, or at the real alignment."""
    import json
    here = Path(__file__).resolve().parent
    if real:
        return json.loads((here / "S-real.json").read_text())[test]
    return json.loads((here / f"S-{test}.json").read_text())["S"]


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (np.nan, np.nan)
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def work(args):
    module, cell, draw = args
    import importlib
    m = importlib.import_module(module)
    t0 = time.time()
    try:
        row = m.one(cell, draw)          # dict: stat, support, survive, passed, change ...
        row["error"] = ""
    except Exception as e:
        row = {"error": f"{type(e).__name__}: {e} @ {traceback.extract_tb(e.__traceback__)[-1].lineno}"}
    return {"cell": cell, "draw": draw, "seconds": round(time.time() - t0, 2), **row}


FIELDS = ["cell", "draw", "seconds", "stat", "support", "survive", "passed", "change", "cases",
          "planted", "note", "error"]


def drive(module, jobs, out, workers):
    """Resume from out; jobs = [(cell name, number of worlds)]."""
    from concurrent.futures import ProcessPoolExecutor, as_completed
    out, done = Path(out), set()
    if out.exists():
        done = {(r["cell"], int(r["draw"])) for r in csv.DictReader(out.open())}
    todo = [(module, c, d) for c, n in jobs for d in range(n) if (c, d) not in done]
    new = not out.exists()
    with out.open("a", newline="") as f, ProcessPoolExecutor(workers) as pool:
        w = csv.DictWriter(f, FIELDS, extrasaction="ignore")
        if new:
            w.writeheader()
        for fut in as_completed([pool.submit(work, t) for t in todo]):
            w.writerow(fut.result())
            f.flush()
