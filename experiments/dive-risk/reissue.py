"""Pressure clocks on the original local 1 Hz axis. See plan.md for the estimands."""
import hashlib
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.special import expit

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path[:0] = [str(HERE), str(EXP / "dive-memory-again")]
import risk
import tags

DEPLOY = EXP / "behaviour-labels/deployments.csv"
DEPLOY_SHA = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"


def check(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(path)


def links(c, roster):
    ids = {k: set(c.IDN[(c.Tag == "sw" + k[-4:]) &
                         (c.Focal == "1.0")].dropna()) - {9999} for k in roster}
    print("unlinked", sorted(k for k in roster if not ids[k]))
    group = {k: k[:8] for k in roster}
    for k in roster:
        for j in roster:
            if ids[k] & ids[j]:
                a, b = sorted((group[k], group[j]))
                group = {u: a if g == b else g for u, g in group.items()}
    print("components", {g: sorted({k[:8] for k in group if group[k] == g})
                         for g in sorted(set(group.values()))})
    return group


def dominica(root, table, revised=False):
    check(DEPLOY, DEPLOY_SHA)
    d = pd.read_csv(DEPLOY, index_col="tag")
    if revised:  # Post hoc release sensitivity, PR #2572
        for k, end in zip(["sw16_115b", "sw16_134a", "sw15_061c", "sw14_119a",
                           "sw16_133b", "sw15_078c"], [3196, 13469, 21804, 33419, 16265, 36146]):
            d.loc[k, "off_whale_s"] = end
    roster = {}
    for label, folder in zip("AB", ["next-move", "next-move-again"]):
        for line in (EXP / folder / "inputs.sha256").read_text().splitlines():
            digest, name = line.split()
            if name == "retag.csv":
                check(table, digest)
            elif name.endswith(".mat"):
                check(root / name, digest)
                roster[Path(name).name[:9]] = (label, root / name)
    c = pd.read_csv(table, usecols=["TsTo", "Duration", "Tag", "Focal", "IDN"],
                    dtype={"Focal": str})
    groups = links(c, roster)
    items, full, trim = [], set(), set()
    for k, (panel, path) in sorted(roster.items()):
        if k == "sw15_061c":
            continue
        v = loadmat(path, variable_names=["fs", "p"])
        fs, p = float(v["fs"].item()), v["p"].ravel().astype(float)
        s = np.arange(int((len(p) - 1) / fs))
        z = p[np.rint(s * fs).astype(int)]
        assert np.isfinite(z).all()
        first, stop = d.loc[k, ["on_whale_s", "off_whale_s"]]
        if k == "sw15_078c":
            stop = min(stop, 16346)
            z = z[:16346]
        full.update((k, t) for t in risk.old_keys(z, 0))
        cuts = [first] + ([6433] if k == "sw15_091a" else []) + [stop]
        for lo, hi in zip(cuts, cuts[1:]):
            part = z[lo:hi]
            trim.update((k, t) for t in risk.old_keys(part, lo))
            items.append((k, lo, part, groups[k], k[:8], panel))
    return c, items, full, trim


def local_ticks(c, items):
    frames = []
    for k, lo, z, group, date, panel in items:
        ticks = list(risk.issue(z))
        if not ticks:
            continue
        t, a, b, peak, dry = np.array(ticks).T
        t = t.astype(int)
        t = t[t < len(z)]
        n = len(t)
        sel = c[c.Tag == "sw" + k[-4:]]
        start = sel.TsTo.to_numpy() - lo
        end = start + sel.Duration.to_numpy()
        other = sel.Focal.fillna("").str.startswith("0").to_numpy()

        def count(x, ago, until=1):
            at = np.sort(x[(x >= 0) & (x < len(z))])
            return at.searchsorted(t - until, "right") - at.searchsorted(t - ago, "right")

        def wet(window, depth):
            u = np.r_[0, np.cumsum(z >= depth)]
            return (u[t] - u[t - window]) / window

        h, deep = risk.targets(z, t)
        frames.append(pd.DataFrame(dict(tag=k, date=date, group=group, panel=panel, t=t + lo,
            H=h, D=deep, age=np.log((t - b[:n]) / 600), duration=np.log((b[:n] - a[:n]) / 1800),
            maximum=peak[:n] / 500, depth=z[t - 1] / 10, slope=(z[t - 1] - z[t - 31]) / 30,
            w60=wet(60, 2), w300=wet(300, 2), w5=wet(60, 5), dry=np.log1p(dry[:n]),
            older=np.minimum(10, count(end, 301, 61)) / 10, cue=count(end, 61) > 0,
            start=count(start, 61) > 0,
            old_starts=np.minimum(10, count(start, 301, 61)) / 10,
            other=count(end[other], 61) > 0,
            clear=count(end[~other], 301) == 0)))
    return pd.concat(frames, ignore_index=True)


def fit(x, y, test, linear=False):
    """Summed loss, unit ridge. The intercept also has a small fixed penalty."""
    r = np.eye(x.shape[1])
    r[0, 0] = 1e-6
    if linear:
        return test @ np.linalg.solve(x.T @ x + r, x.T @ y)
    if len(np.unique(y)) != 2:
        return np.full(len(test), np.nan)
    b = np.zeros(len(r))
    for _ in range(100):
        p = expit(x @ b)
        step = np.linalg.solve(x.T @ ((p * (1 - p))[:, None] * x) + r, x.T @ (y - p) - r @ b)
        b += np.clip(step, -1, 1)
        if abs(step).max() < 1e-10:
            return expit(test @ b)
    raise ArithmeticError("did not converge")


def predict(q, features, added, bridge=False, fold="group"):
    q = q.reset_index(drop=True).copy()
    x = np.c_[np.ones(len(q)), q[features + [added]].to_numpy(float)]
    for i, y in enumerate([x[:, :-1], x]):
        for g in sorted(q[fold].unique()):
            test = (q[fold] == g).to_numpy()
            train = ~test & q.D.notna().to_numpy()
            first = "D" if bridge else "H"
            hit = train & (q[first].to_numpy() == 1)
            if bridge and hit.sum() < 2:
                raise ValueError("insufficient deep training examples")
            p = fit(y[train], q[first].to_numpy()[train], y[test])
            z = q.peak.to_numpy() / 500 if bridge else q.D.to_numpy()
            s = fit(y[hit], z[hit], y[test], linear=bridge)
            q.loc[test, ("p" if bridge else "h") + str(i)] = p
            q.loc[test, ("depth" if bridge else "r") + str(i)] = s * (500 if bridge else 1)
    return q


def grouped(q, cols):
    return (q.groupby(["group", "date", "tag"])[cols].mean()
            .groupby(level=[0, 1]).mean().groupby(level=0).mean())


FEATURES = "age depth slope w60 w300 w5 duration maximum dry older".split()
SCORES = ["binary", "cross", "given", "joint"]


def scores(q):
    def gain(p0, p1, y):
        return np.log2(np.where(y == 1, p1 / p0, (1 - p1) / (1 - p0)))

    q["binary"] = gain(q.h0 * q.r0, q.h1 * q.r1, q.D)
    q["cross"] = gain(q.h0, q.h1, q.H)
    q["given"] = q.H * gain(q.r0, q.r1, q.D)
    q["joint"] = q.cross + q.given
    q.loc[q.D.isna(), SCORES] = np.nan
    return q


def show(name, q):
    s = q.dropna(subset=["binary", "joint"])
    print(name, len(s), int(s.H.sum()), int(s.D.sum()), "abstain", q.D.count() - len(s),
          (1000 * grouped(s, SCORES).mean()).round(6).to_list())


def live(c, items, full, trim):
    x = local_ticks(c, items)
    new = set(zip(x.tag, x.t))
    print("old unpaired full native / trimmed / issued / shared with trimmed",
          len(full), len(trim), len(new), len(new & trim), "trim lost/gained",
          len(full - trim), len(trim - full))
    q = scores(predict(x, FEATURES, "cue"))
    print("issued", len(q), "wet and scored", sum((q.w60 >= 50/60) & q.D.notna()))
    print(q.groupby(["cue", "H", "D"], dropna=False).size().to_string())
    show("all", q)
    print((grouped(q, SCORES) * 1000).round(6).to_string())
    for panel, u in x.groupby("panel"):
        show(panel + " pooled fit", q.loc[u.index])
        show(panel + " own fit", scores(predict(u, FEATURES, "cue")))
    moved = x.groupby("tag").cue.transform(lambda v: np.roll(v, len(v) // 2))
    for name, df, add in [
            ("recent start", x, "start"),
            ("all starts", x.assign(older=x.old_starts), "start"),
            ("other only", x[x.clear], "other"),
            ("exclude two", x[~x.tag.isin(["sw15_078c", "sw15_091a"])], "cue"),
            ("maximum", x, "cue"), ("older", x, "cue"),
            ("rotate", x.assign(cue=moved), "cue"), ("date", x, "cue")]:
        features = [f for f in FEATURES if f != name]
        show(name, scores(predict(df, features, add, fold="date" if name == "date" else "group")))
    for key in ["group", "date", "tag"]:
        for v in sorted(x[key].unique()):
            show("refit minus " + key + " " + v, scores(predict(x[x[key] != v], FEATURES, "cue")))
    return q


def gulf(root):
    with tempfile.TemporaryDirectory() as tmp:
        name = "accessory.csv.zip"
        (Path(tmp) / name).symlink_to((root / "GULF" / name).resolve())
        data = tags.load(tmp)
    for k, (t, z) in sorted(data.items()):
        cuts = np.r_[0, np.flatnonzero(np.diff(t) != 1) + 1, len(t)]
        group = "2007" if k.startswith("44") else k
        for a, b in zip(cuts, cuts[1:]):
            assert np.isfinite(z[a:b]).all()
            yield k, a, z[a:b], group, group, "G"


def bridge(items):
    rows = [(tag, group, date, *r) for tag, lo, z, group, date, _ in items
            for r in risk.crossings(z, lo)]
    q = pd.DataFrame(rows, columns="tag group date t age duration maximum D peak typical".split())
    q.age = np.log(q.age / 600)
    q.duration = np.log(q.duration / 1800)
    q.maximum /= 500
    q = predict(q, ["age", "duration"], "maximum", bridge=True)
    for i in ["0", "1"]:
        q["brier" + i] = (q.D - q["p" + i]) ** 2
        q["mse" + i] = ((q.peak - q["depth" + i]) ** 2).where(q.D == 1)
    print("bridge eligible, scored, deep", len(q), q.D.count(), int(q.D.sum()))
    s = grouped(q, ["brier0", "brier1", "mse0", "mse1"])
    print(s.to_string(), s.mean().round(8).to_list())
    # Post hoc. Can an uninformative second copy of typical depth also help
    # by reducing the effective penalty on that coefficient?
    q.typical /= 500
    q["deviation"] = q.maximum - q.typical
    q["copy_mean"] = q.typical
    for field in ["maximum", "deviation", "copy_mean"]:
        v = predict(q, ["age", "duration", "typical"], field, bridge=True)
        v["save"] = ((v.peak - v.depth0) ** 2 - (v.peak - v.depth1) ** 2).where(v.D == 1)
        print("over running mean", field, round(grouped(v, ["save"]).save.mean(), 3))
    return q


def challenge(q):
    """Post hoc. The single return period that contains both 061b cue hits."""
    key = (q.tag == "sw15_061b") & q.cue & (q.H == 1)
    b = q.t - np.rint(600 * np.exp(q.age))
    assert key.sum() == 2 and b[key].nunique() == 1
    keep = (q.tag != "sw15_061b") | (b != b[key].iloc[0])
    show("omit one period", scores(predict(q[keep], FEATURES, "cue")))
    print("cue + crossing bins, periods, tags, dates, groups, wet")
    hit = q[q.cue & (q.H == 1)].assign(returned=b)
    print(len(hit), len(hit.drop_duplicates(["tag", "returned"])), hit.tag.nunique(),
          hit.date.nunique(), hit.group.nunique(), int((hit.w60 >= 50/60).sum()))
    # Post hoc timing control. A common phase fraction for all tags of a date.
    rng = np.random.default_rng(2863)
    observed = grouped(q, SCORES).mean().to_numpy()
    draws = []
    for _ in range(199):
        phase = {d: rng.random() for d in sorted(q.date.unique())}
        moved = q.groupby("tag").cue.transform(
            lambda v: np.roll(v, int(len(v) * phase[v.name[:8]])))
        s = scores(predict(q.assign(cue=moved), FEATURES, "cue"))
        draws.append(grouped(s, SCORES).mean().to_numpy())
    print("rotations >= observed of 199", (np.array(draws) >= observed).sum(axis=0))


if __name__ == "__main__":
    base, path = map(Path, sys.argv[1:])
    inputs = dominica(base, path)
    forecasts = live(*inputs)
    challenge(forecasts)
    _, parts, _, _ = dominica(base, path, revised=True)
    show("revised releases", scores(predict(local_ticks(inputs[0], parts), FEATURES, "cue")))
    bridge(inputs[1])
    bridge(gulf(base))
