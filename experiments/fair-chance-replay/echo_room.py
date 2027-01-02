"""T-1488: audit the remaining echo-pace cell with the T-624 data."""
import argparse
from collections import defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import runpy

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent


def emit(*values):
    print(*(f"{v:.12f}" if isinstance(v, (float, np.floating)) else v for v in values))


def check(name, seen, expected):
    for val, ref in zip(seen, expected, strict=True):
        tol = .5000001 * 10**-len(ref.partition(".")[2])
        if not abs(val-float(ref)) <= tol:
            raise ValueError(f"{name}: expected {ref}, saw {val}")
    emit("replay", name, *seen)


def blocks(groups):
    return [np.flatnonzero(groups == g) for g in dict.fromkeys(groups)]


def means(groups, loss):
    return np.array([loss[i].mean() for i in blocks(groups)])


def report(name, groups, base, errors):
    baseline = means(groups, base)
    for tag, idx in zip(dict.fromkeys(groups), blocks(groups), strict=True):
        emit("unit", name, tag, len(idx), base[idx].mean(), *(loss[idx].mean() for loss in errors.values()))
    gains = {}
    for key, loss in errors.items():
        delta = baseline-means(groups, loss)
        without = (delta.sum()-delta)/(len(delta)-1)
        gains[key] = delta.mean()
        emit("gain", name, key, gains[key], without.min(), without.max())
    return gains


def echo(folder, details):
    m = runpy.run_path(str(EXP/"echo_pace.py"))
    manifest = (EXP/"echo-clock.sha256").read_text().splitlines()
    hashes = {name: digest for digest, name in map(str.split, manifest)}
    dives = m["read"](folder, "dive", "diving", hashes["sw17_196a_dive.mat"])
    echoes = m["read"](folder, "echo", "echo", hashes["sw17_196a_echo.mat"])
    with redirect_stdout(StringIO()) as log:
        rows = m["cases"](echoes, dives, "prey")
    print("flow echo", log.getvalue().strip())
    ids = rows[:, 0].astype(int)
    train, test = ids <= 13, ids > 13
    track_count = sum(sum(bool(c.size) for c in e["prey"].ravel()) for e in echoes if e["prey"].dtype.kind == "O")
    y, lag = rows[:, -1], rows[:, -2]
    weights = m["weights"](ids[train])
    center = weights@y[train]

    def fit(cue):
        x = rows[:, 2:-2]
        if cue is not None:
            x = np.column_stack((x, cue))
        keep = np.ptp(x[train], axis=0) > 0
        x = x[:, keep]-weights@x[train][:, keep]
        z = x/np.sqrt(weights@(x[train]**2))
        a = z[train]
        coef = np.linalg.solve(a.T@(weights[:, None]*a)+.01*np.eye(a.shape[1]), a.T@(weights*(y[train]-center)))
        return center+z@coef, coef[-1], z[:, -1]

    base = fit(None)[0]
    real, slope, z = fit(lag)
    miss = y-base
    baseline, actual = miss[test]**2, (y[test]-real[test])**2
    check("echo", [track_count, sum(train), sum(test), len(set(ids[test])), sum(actual < baseline),
                   sum(actual > baseline), means(ids[test], baseline).mean(), means(ids[test], actual).mean(), slope],
          ["6381", "3840", "1251", "10", "605", "646", ".01001757", ".01002922", ".005343"])

    def sort_within(values, residual):
        x = np.empty(len(y))
        for idx in blocks(ids):
            x[idx[np.argsort(residual[idx], kind="stable")]] = np.sort(values[idx])
        return x

    def shift(v):
        return v-v.max()+np.log(.1)

    # With all coefficients fixed, only the cross product of the delay
    # and residual at mean delay changes when reordering within a dive.
    at_mean = real-slope*z
    key = np.sign(slope)*(y-at_mean)
    fixed = np.where(test, at_mean+slope*sort_within(z, key), real)
    cutoff = np.exp(rows[:, 5])-.001
    results = {}
    for label, cue in (("real", lag), ("target", shift(y)), ("miss", shift(miss)),
                       ("high", sort_within(lag, miss)), ("low", sort_within(lag, -miss)),
                       ("fixed", np.where(test, sort_within(lag, key), lag))):
        pred, beta = (fixed, slope) if label == "fixed" else fit(cue)[:2]
        late = np.exp(cue) > cutoff
        emit("delay", label, beta, sum(late[train]), sum(late[test]))
        results[label] = (y[test]-pred[test])**2
    if details:
        for i, row in enumerate(rows[test]):
            emit("echo", int(row[0]), int(row[1]), baseline[i], *(loss[i] for loss in results.values()))
    gains = report("echo", ids[test], baseline, results)
    gains["any"] = max(gains["target"], gains["miss"])
    gains["this"] = max(gains["high"], gains["low"])
    return gains


def verify_tables():
    frozen = {
        "fair-chance/first.csv": "1a13fff14427bb5bbc190be18b09728d36ed548d4a92ddeae148a083152ba361",
        "fair-chance/corrected.csv": "3217cf105b4060ddf017e61ef66db81040f262af3c67c5bc5c63f1509f9547a8",
        "fair-chance/sample.csv": "44ec11e746816ac23d22c0f54e4d7a0701176ab9aba73568e22979c085b9499c",
        "fair-chance-replay/reach.csv": "0f401e7e7e75b773faaaf79d0755bee6adeae9af0433f35ef26e4129dab18f7d",
    }
    for path, digest in frozen.items():
        if sha256((EXP/path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Check T-1488 inputs: {path}")


def tally(gains):
    """Use #2701 for the other three tests and keep the original T-1467 strata."""
    score = runpy.run_path(str(EXP/"fair-chance"/"score.py"))
    read, folder = score["read"], score["HERE"]
    codes = {**read(folder/"first.csv"), **read(folder/"corrected.csv")}
    frozen = read(HERE/"reach.csv")
    for mode in ("any", "this"):
        labels = {p: v[mode+"_verdict"] for p, v in frozen.items()}
        # Published in #2701, reach-three.csv, both columns agree.
        labels.update({"buzz-clustering": "no room", "gap-shrink": "keeps", "gulf-ascent": "no room"})
        want = score["plausible"](codes["echo-pace.md"])
        # A construction can clear the target. A miss cannot prove an upper bound.
        labels["echo-pace"] = "keeps" if gains[mode] >= want else "cannot tell"
        emit("decision", mode, "echo-pace", want, gains[mode], "NA", labels["echo-pace"])
        by, sizes = defaultdict(list), {}
        for page, row in read(folder/"sample.csv").items():
            if row["use"] == "pilot":
                continue
            k = row["stratum"]
            state = labels.get(page[:-3], "keeps")
            data = codes[page]
            if state == "no room":
                data = dict(data, ceiling="yes")
            by[k].append("cannot tell" if state == "cannot tell" else score["verdict"](data))
            sizes[k] = int(row["stratum_pages"])
        verdicts = score["VERDICTS"][:5]
        _, most, reading = score["reading"](by, sizes)
        emit("tally", mode, *(list(labels.values()).count(v) for v in ("keeps", "no room", "cannot tell")),
             *[sum(x.count(v) for x in by.values()) for v in verdicts], reading)
        for v in verdicts:
            emit("share", mode, v, *score["share"](by, sizes, {v}, set(verdicts)))
        emit("share", mode, "unfair or unknown", *most)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    verify_tables()
    tally(echo(args.inputs/"S-AZORES-ECHO", args.details))
