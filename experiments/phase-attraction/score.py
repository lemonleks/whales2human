"""Onset-conditioned pitch forecast. Run with Python 3.11+ and DATA as in plan.md."""
from dataclasses import dataclass
from decimal import Decimal
from functools import lru_cache
from math import ceil
from pathlib import Path
import csv
import hashlib
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
WEAR = "experiments/behaviour-labels/deployments.csv"
PINS = "experiments/same-call/inputs.sha256"
TAGS = """sw14_106a sw14_114b sw14_119a sw15_061b sw15_078a sw15_085a
          sw15_090b sw15_091b sw15_097a sw15_100b sw16_103a sw16_133a""".split()
GROUPS = ("106", "114 100 133", "119 091 097", "061", "078 085 090", "103")


def verify(folder):
    for name, h in [
        (WEAR, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"),
        (PINS, "9277d0151b241688eb84b2eb22fe1d19558def599648c222134ec86577ea0f30"),
        ("tools/s06.py", "092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225"),
        ("experiments/nose-axis/stays.csv",
         "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82"),
    ]:
        if hashlib.sha256((ROOT/name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != h:
            raise ValueError(name)
    pins = {n: h for h, n in map(str.split, (ROOT/PINS).read_text().splitlines())}
    for name in [TABLE] + [f"S06/{t}prh10.mat" for t in TAGS]:
        with (folder/name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != pins[name]:
                raise ValueError(name)


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def design(samples, f):
    t = samples / 10
    return np.column_stack([np.ones_like(t), t, np.cos(2*np.pi*f*t), np.sin(2*np.pi*f*t)])


@lru_cache(None)
def designs(low):
    frequencies = np.arange(low, 36) / 100
    before = np.array([design(np.arange(-160, 0), f) for f in frequencies])
    after = np.array([design(np.arange(10, 70), f) for f in frequencies])
    return frequencies, before, np.linalg.pinv(before), after, np.linalg.pinv(after)


@dataclass
class Case:
    day: str
    group: int
    line: int
    k: int
    z: complex
    base: list
    wave: np.ndarray
    inverse: np.ndarray
    pitch: np.ndarray

    def target(self, trace):
        beta = self.inverse @ trace
        return (beta[2] - 1j*beta[3]) / (1 + abs(self.z))

    def extra(self, harmonic):
        return self.z / (1 + abs(self.z)) * (self.z / abs(self.z))**(harmonic-1)


def extract(pitch, depth, index, s, marks, low, day, group, line):
    history = pitch[index-160:index]
    freq, prior, fit, after, inv = designs(low)
    coeff = fit @ history
    err = history - (prior @ coeff[..., None])[..., 0]
    rss = np.sum(err**2, axis=1)
    j = np.argmin(rss)
    f = freq[j]
    _, slope, c, d = coeff[j]
    z = c - 1j*d
    amplitude = abs(z)
    line_fit = prior[j, :, :2]
    line_err = history - line_fit @ np.linalg.lstsq(line_fit, history, rcond=None)[0]
    total = line_err @ line_err
    if amplitude < 1 or total <= 0 or rss[j] > .8*total:
        return None
    scale = 1 + amplitude
    counts = [role for start, _, role in marks if s-20 <= start < s]
    h = [amplitude/scale, f, z.real/scale, z.imag/scale, f*z.real/scale, f*z.imag/scale,
         history.mean(), slope/scale, np.sqrt(rss[j]/160)/scale, depth[index-1],
         depth[index-1] - depth[index-51], np.log1p(len(counts)), np.log1p(counts.count("1.0"))]
    return Case(day, group, line, index, z, h, after[j], inv[j], pitch[index+10:index+70].copy())


def panels(folder):
    import s06
    rows = table(folder / TABLE)
    wear = {r["tag"]: r for r in table(ROOT/WEAR)}
    panels = {(low, shift): [] for low in (12, 8) for shift in (0, 30)}
    panels[12, 7] = []
    for tag in TAGS:
        day = tag[-4:-1]
        group = next(i for i, names in enumerate(GROUPS) if day in names.split())
        marks = []
        for i, r in enumerate(rows, 2):
            if r["Tag"] == "sw" + tag[-4:]:
                s = Decimal(r["TsTo"] or "NaN")
                if s.is_finite() and s >= 0:
                    marks.append((s, i, r["Focal"]))
        marks.sort()
        anchors = [(s, line) for i, (s, line, role) in enumerate(marks)
                   if role == "0.0" and (not i or s - marks[i-1][0] > 1)
                   and (i+1 == len(marks) or marks[i+1][0] != s)]
        file = folder / f"S06/{tag}prh10.mat"
        mat = s06.loadmat(file, repair=s06.KNOWN, blame="acc",
                          variable_names=["p", "pitch", "fs"])
        if mat["fs"].item() != 10:
            raise ValueError(tag)
        pitch = np.rad2deg(mat["pitch"].ravel())
        depth = mat["p"].ravel()
        on, off = int(wear[tag]["on_whale_s"]), int(wear[tag]["off_whale_s"])
        if day == "106":
            off = min(30000, off)
        first = 10*(on + 30)
        stop = min(10*(off - 30), len(pitch), len(depth))
        blocked = [(v, v) for v in s06.jumps(tag)]
        blocked += [(a-1, b+1) for a, b in s06.FAULTS.get(tag, [])]
        print(day, "marks and candidates", len(marks), len(anchors), end=" ")
        for shift in (0, 30, 7):
            counts = [0, 0, 0]
            for stamp, line in anchors:
                s = stamp - shift
                k = ceil(s*10)
                a, b = k-160, k+70
                if (a < first or b > stop or any(a/10 <= v and u < b/10 for u, v in blocked)
                        or not np.isfinite(pitch[a:b]).all() or not np.isfinite(depth[a:b]).all()):
                    continue
                counts[0] += 1
                for j, low in enumerate((12, 8), 1):
                    if shift == 7 and low == 8:
                        continue
                    r = extract(pitch, depth, k, s, marks, low, day, group, line)
                    if r is not None:
                        panels[low, shift].append(r)
                        counts[j] += 1
            print("lag", shift, counts[:2] if shift == 7 else counts, end=" ")
        print()
    return panels


def weights(groups, days):
    result = np.empty(len(groups))
    ids = np.unique(groups)
    for g in ids:
        dates = np.unique(days[groups == g])
        for day in dates:
            mask = days == day
            result[mask] = 1 / (len(ids)*len(dates)*mask.sum())
    return result


def ridge(x, y, point, wt, check):
    mean = wt @ x
    scale = np.sqrt(wt @ (np.abs(x-mean)**2))
    scale[scale < 1e-10] = 1
    x, point = (x-mean)/scale, (point-mean)/scale
    y0 = wt @ y
    n = x.shape[1]
    m = x.conj().T * wt
    beta = np.linalg.solve(m @ x + .05*np.eye(n), m @ (y-y0))
    prediction = point @ beta + y0
    if check:
        # A second solution uses a real design and penalty rows, no normal equations.
        xx = np.vstack([np.sqrt(wt[:, None])*x, np.sqrt(.05)*np.eye(n)])
        yy = np.r_[np.sqrt(wt)*(y-y0), np.zeros(n)]
        matrix = np.block([[xx.real, -xx.imag], [xx.imag, xx.real]])
        coef = np.linalg.lstsq(matrix, np.r_[yy.real, yy.imag], rcond=None)[0]
        ref = point @ (coef[:n] + 1j*coef[n:]) + y0
        np.testing.assert_allclose(prediction, ref, atol=1e-9, rtol=1e-9)
    return prediction


class Forecast:
    def __init__(self, cases):
        self.cases = cases
        self.days = np.array([r.day for r in cases])
        self.groups = np.array([r.group for r in cases])
        self.wt = weights(self.groups, self.days)
        self.h = np.array([r.base for r in cases])
        self.y = np.array([r.target(r.pitch) for r in cases])
        self.x = np.array([r.extra(2) for r in cases])
        self.j = np.array([r.extra(3) for r in cases])

    def errors(self, y, third=False, check=False):
        designs = [self.h, np.column_stack([self.h, self.x])]
        if third:
            designs.append(np.column_stack([self.h, self.j]))
        error = np.empty((len(self.cases), len(designs)), dtype=complex)
        for g in np.unique(self.groups):
            test = self.groups == g
            train = ~test
            wt = weights(self.groups[train], self.days[train])
            for j, x in enumerate(designs):
                pred = ridge(x[train], y[train], x[test], wt, check)
                error[test, j] = y[test] - pred
        return error

    def report(self, detail):
        e = self.errors(self.y, third=True, check=True)
        sq = np.abs(e)**2
        loss = self.wt @ sq
        print("n groups", len(self.y), len(set(self.groups)), "H M J", loss,
              "gains", 1-loss[1:]/loss[0], "absolute", self.wt @ np.abs(e))
        if detail:
            for label, field in (("day", self.days), ("group", self.groups)):
                for key in sorted(set(field)):
                    mask = field == key
                    sub = (self.wt[mask] @ sq[mask]) / self.wt[mask].sum()
                    print(label, key, mask.sum(), sub, "M gain", 1-sub[1]/sub[0])
            i = np.argmax(sq[:, 1]-sq[:, 0])
            print("largest M penalty at line", self.cases[i].line, sq[i])
        return 1-loss[1]/loss[0]


def intervals(a, b, c):
    """Closed subsets of the nonnegative axis with a*r*r + b*r + c <= 0."""
    inf = float("inf")
    if a == 0:
        if b == 0:
            return [(0, inf)] if c <= 0 else []
        x = -c/b
        if b < 0:
            return [(max(0, x), inf)]
        return [(0, x)] if x >= 0 else []
    discr = b*b - 4*a*c
    if discr < 0:
        return [(0, inf)] if a < 0 else []
    left, right = sorted([(-b+s*np.sqrt(discr))/(2*a) for s in (-1, 1)])
    if a > 0:
        return [(max(0, left), right)] if right >= 0 else []
    if left == right:
        return [(0, inf)]
    return ([(0, left)] if left >= 0 else []) + [(max(0, right), inf)]


def amplitude_test(test):
    u = test.errors(test.y)
    v = test.errors(test.x)
    contrast = np.array([-.98, 1])
    c = test.wt @ (np.abs(u)**2) @ contrast
    a = test.wt @ (np.abs(v)**2) @ contrast
    g = test.wt @ (u.conj()*v) @ contrast
    # H loss must be positive for every complex multiplier.
    min_h = test.wt @ np.abs(u[:, 0])**2 - (
        abs(test.wt @ (u[:, 0].conj()*v[:, 0]))**2 / (test.wt @ np.abs(v[:, 0])**2))
    if min_h <= 1e-10:
        raise ArithmeticError("check denominator")
    print("quadratic a, 2|g|, c", a, 2*abs(g), c, "min H", min_h)
    for label, slope in (("some", -2*abs(g)), ("every", 2*abs(g))):
        ranges = intervals(a, slope, c)
        print(label, [(float(l), float(r)) for l, r in ranges])
    worst = 0
    for radius in (.25, .5, 1.):
        for angle in np.r_[np.arange(8)*np.pi/4, -np.angle(g), np.pi-np.angle(g)]:
            b = radius*np.exp(1j*angle)
            residual = test.errors(test.y + b*test.x)
            direct = test.wt @ (np.abs(residual)**2) @ contrast
            expected = c + 2*(b*g).real + a*radius**2
            worst = max(worst, abs(direct-expected))
    print("max quadratic error", worst)
    if worst > 1e-9:
        raise ArithmeticError("refit")


def plants(z, d, phi):
    reset = z*np.exp(1j*np.arcsin(d*np.sin(phi-np.angle(z))))/(1+d)
    additive = (z + np.abs(z)*d*np.exp(1j*phi))/(1+d)
    return reset, additive


def ideal():
    phases = np.arange(256)*np.pi/128
    t = np.arange(70)/10
    z = 2*np.exp(1j*phases[:, None])
    wave = np.exp(2j*np.pi*.2*t)
    ramp = .5*np.minimum(1, t)
    max_err = 0
    for phi in np.arange(4)*np.pi/2:
        reset, additive = plants(z, ramp, phi)
        c = np.cos(phi-phases[:, None])
        envelope = (np.sqrt(1-ramp**2+(ramp*c)**2) - ramp*c)/(1+ramp)
        common = 2*ramp*np.exp(1j*phi)/(1+ramp)
        alternative = envelope*z + common
        np.testing.assert_allclose(reset, alternative, atol=1e-12, rtol=0)
        max_err = max(max_err, np.abs((reset*wave).real - (alternative*wave).real).max())
        if np.max(np.diff(envelope, axis=1)) > 1e-12:
            raise ArithmeticError("increasing amplitude")
        np.testing.assert_allclose(envelope.min(axis=0), (1-ramp)/(1+ramp), atol=1e-12)
        np.testing.assert_allclose(envelope.max(axis=0), 1, atol=1e-12)
        # Check all samples of the ramp and a sustained stronger displacement.
        for d in (ramp, .8):
            reset, additive = plants(z, d, phi)
            component = np.exp(-2j*phases[:, None])
            np.testing.assert_allclose((reset*component).mean(axis=0),
                                       -d*np.exp(-1j*phi)/(1+d), atol=1e-12)
            np.testing.assert_allclose((additive*component).mean(axis=0), 0, atol=1e-12)
    print("ideal ramp max error in degrees", max_err)
    if max_err >= 1e-10:
        raise ArithmeticError("waveform")


def changed_pitch(test, w, ideal_wave):
    z = np.array([r.z for r in test.cases])
    y = []
    for r, value in zip(test.cases, w):
        change = value if ideal_wave else value-r.z
        trace = r.wave[:, 2]*change.real - r.wave[:, 3]*change.imag
        if not ideal_wave:
            trace += r.pitch
        y.append(r.target(trace))
    y = np.array(y)
    expected = w/(1+np.abs(z)) if ideal_wave else test.y + (w-z)/(1+np.abs(z))
    np.testing.assert_allclose(y, expected, atol=1e-10, rtol=0)
    return y


def full_plant_test(test):
    z = np.array([r.z for r in test.cases])
    for d in (.5, .8):
        for quadrant in range(4):
            gains = []
            for w in plants(z, d, quadrant*np.pi/2):
                for ideal_wave in (False, True):
                    y = changed_pitch(test, w, ideal_wave)
                    h, m = test.wt @ (np.abs(test.errors(y))**2)
                    gains.append(1-m/h)
            print("d, quadrant", d, quadrant, "gains reset real/ideal, additive real/ideal",
                  np.array(gains))


def disjoint(cases):
    previous = {}
    result = []
    for r in sorted(cases, key=lambda r: (r.day, r.k)):
        if r.day not in previous or r.k-previous[r.day] >= 230:
            result.append(r)
            previous[r.day] = r.k
    return result


def dates(cases):
    return {day for day in {r.day for r in cases} if sum(r.day == day for r in cases) >= 5}


def summary(rows):
    for low in (12, 8):
        active = dates(rows[low, 0]) & dates(rows[low, 30])
        actual, earlier = [[r for r in rows[low, lag] if r.day in active] for lag in (0, 30)]
        print("band", low, sorted(active))
        if len({r.group for r in actual}) < 4 or len(actual) < 200:
            print("insufficient coverage")
            continue
        print("actual")
        real_gain = Forecast(actual).report(True)
        print("30 s earlier")
        earlier_gain = Forecast(earlier).report(True)
        print("gain difference", real_gain-earlier_gain)
        for g in sorted({r.group for r in actual}):
            print("omit", GROUPS[g])
            Forecast([r for r in actual if r.group != g]).report(False)
        if low != 12:
            continue
        print("omit 106,061,090")
        Forecast([r for r in actual if r.day not in ("106", "061", "090")]).report(False)
        print("7 s earlier")
        lead_dates = active & dates(rows[12, 7])
        lead = [r for r in rows[12, 7] if r.day in lead_dates]
        Forecast(lead).report(True)
        common = {r.line for r in lead} & {r.line for r in actual} & {r.line for r in earlier}
        same_dates = dates([r for r in actual if r.line in common])
        print("common dates", sorted(same_dates))
        for lag, panel in ((0, actual), (7, lead), (30, earlier)):
            sample = [r for r in panel if r.line in common and r.day in same_dates]
            print("common rows, seconds earlier", lag)
            if len(sample) < 200 or len({r.group for r in sample}) < 4:
                print("insufficient coverage")
            if len({r.group for r in sample}) >= 2:
                Forecast(sample).report(False)
        print("disjoint")
        test = Forecast(disjoint(actual))
        test.report(False)
        amplitude_test(test)
        full_plant_test(test)


if __name__ == "__main__":
    np.set_printoptions(precision=9)
    ideal()
    if len(sys.argv) != 2:
        sys.exit("usage: score.py DATA or score.py --ideal")
    if sys.argv[1] != "--ideal":
        folder = Path(sys.argv[1])
        verify(folder)
        sys.path.insert(0, str(ROOT/"tools"))
        summary(panels(folder))
