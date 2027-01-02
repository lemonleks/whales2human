import argparse
import bisect
import csv
import gzip
import hashlib
import io
import math
import os
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logsumexp

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
INPUT = "experiments/marmoset-call-again/cage-kinds.csv.gz"
SHA256 = "8451a78dee4c176cc022f2b9c8e83aaeaecde6768a4ecfe10f15dd598dd7338d"
FIELDS = ["pair", "setting", "animal", "start_s", "end_s", "kind"]
KINDS = ("trill", "phee", "other", "unknown")
SETTINGS = ("together", "1-out", "2-out")
AGE_BINS = tuple(map(Decimal, ("0", ".25", ".5", "1", "2", "4", "8", "16", "30")))
D = Decimal
SOURCE_LABELS = {"tr": "trill", "ph": "phee"}


@dataclass(frozen=True)
class Call:
    line: int
    animal: int
    start: Decimal
    end: Decimal
    kind: str


@dataclass(frozen=True)
class Opportunity:
    pair: int
    setting: str
    cue: Call
    cutoff: Decimal
    block: int
    outcome: int
    outcome_lines: tuple
    columns: dict

    @property
    def support(self):
        return self.setting == "together", self.columns["duration_bin"]

    @property
    def trill(self):
        return self.cue.kind == "trill"


def load():
    root = Path(__file__).resolve().parents[2]
    source = root / INPUT
    if source.exists():
        data = source.read_bytes()
    else:
        data = subprocess.check_output(["git", "show", f"{BASE}:{INPUT}"], cwd=root)
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("unexpected extract digest")
    streams = defaultdict(list)
    data = io.StringIO(gzip.decompress(data).decode("utf-8"), newline="")
    reader = csv.DictReader(data)
    if reader.fieldnames != FIELDS:
        raise ValueError("unexpected extract columns")
    for line, row in enumerate(reader, 2):
        if None in row or None in row.values():
            raise ValueError(f"malformed row {line}")
        pair, animal = int(row["pair"]), int(row["animal"])
        start, end = D(row["start_s"]), D(row["end_s"])
        setting = row["setting"]
        if (pair not in range(1, 11) or animal not in (1, 2) or setting not in SETTINGS
                or not start.is_finite() or not end.is_finite() or start < 0 or end < start):
            raise ValueError(f"invalid event at row {line}")
        label = row["kind"].strip().casefold()
        streams[pair, setting].append(Call(line, animal, start, end, SOURCE_LABELS.get(label, label)))
    return {key: sorted(values, key=lambda r: (r.start, r.line)) for key, values in streams.items()}


def response_kind(label):
    if label in ("trill", "phee"):
        return label
    return "other" if label and label not in ("unknown", "na", "n/a", "?") else "unknown"


def features(history, cue, cutoff, setting):
    duration = cue.end - cue.start
    columns = {
        "housing": setting,
        "duration": float(min(duration, D(4))),
        "duration_bin": min(8, int(duration // D(".25"))),
    }
    for role, animal in (("A", cue.animal), ("B", 3 - cue.animal)):
        prior = [r for r in history if r.animal == animal and r.line != cue.line]
        completed = [r for r in prior if r.end <= cutoff]
        last = max(completed, key=lambda r: (r.end, r.start, r.line), default=None)
        columns[f"{role}_age"] = bisect.bisect_right(AGE_BINS, cutoff - last.end) if last else -1
        if role == "B":
            columns["B_kind"] = response_kind(last.kind) if last else "missing"
        for width in (10, 30):
            recent = [r for r in prior if cutoff - width < r.start]
            columns[f"{role}_{width}_start"] = min(10, len(recent))
            for kind in ("trill", "phee"):
                columns[f"{role}_{width}_{kind}"] = min(
                    10, sum(r.kind == kind and r.end <= cutoff for r in recent))
    return columns


def guard_reason(history, cue, cutoff, margin):
    before_at = [r for r in history if r.line != cue.line]
    if any(r.animal == cue.animal and r.start >= cue.start for r in before_at):
        return "later-or-tied-A"
    if any(r.animal != cue.animal and r.start >= cue.start - margin for r in before_at):
        return "B-started-before-cutoff"
    if any(r.start < cue.start <= r.end or r.end >= cutoff for r in before_at):
        return "overlap"
    return ""


def cases(streams, margin=D(".15"), recent_gap=False):
    kept, audit = [], []
    for (pair, setting), stream in sorted(streams.items()):
        ticks = [r.start for r in stream]
        by_b = {a: [r for r in stream if r.animal == a] for a in (1, 2)}
        by_b_ticks = {a: [r.start for r in rows] for a, rows in by_b.items()}
        previous = {}
        # End order defines the decisions online even if A calls overlap.
        for cue in sorted(stream, key=lambda r: (r.end, r.line)):
            if cue.kind not in ("trill", "phee"):
                continue
            target = 3 - cue.animal
            cutoff = cue.end + margin
            history = stream[:bisect.bisect_right(ticks, cutoff)]
            if not ticks[0] + 30 <= cutoff <= ticks[-1] - 2:
                reason = "outer-coverage"
            else:
                reason = guard_reason(history, cue, cutoff, margin)
            if not reason and recent_gap:
                recent = ticks[bisect.bisect_left(ticks, cutoff - 30):len(history)]
                if any(second - first > 10 for first, second in zip(recent, recent[1:])):
                    reason = "prior-gap"
            if not reason and previous.get(target, D("-Infinity")) + 2 > cutoff:
                reason = "already-open"
            audit.append((pair, setting, cue.line, cue.kind, str(cutoff), reason or "kept"))
            if reason:
                continue
            previous[target] = cutoff
            reply_ticks = by_b_ticks[target]
            reply_rows = by_b[target]
            lo = bisect.bisect_right(reply_ticks, cutoff)
            lines = ()
            outcome = 0
            if lo < len(reply_ticks) and reply_ticks[lo] <= cutoff + 2:
                hi = bisect.bisect_right(reply_ticks, reply_ticks[lo])
                replies = reply_rows[lo:hi]
                kinds = {r.kind for r in replies}
                label = response_kind(next(iter(kinds))) if len(kinds) == 1 else "unknown"
                outcome = 1 + KINDS.index(label)
                lines = tuple(r.line for r in replies)
            kept.append(Opportunity(pair, setting, cue, cutoff, int((cutoff - ticks[0]) // 120),
                                    outcome, lines, features(history, cue, cutoff, setting)))
    return kept, audit


def common_support(training):
    evidence = defaultdict(list)
    for row in training:
        evidence[row.support, row.trill].append(row.pair)
    return {key for key, _ in tuple(evidence)
            if all(len(evidence.get((key, cue), ())) >= 5 and len(set(evidence[key, cue])) >= 2
                   for cue in (False, True))}


CATEGORICAL = {"housing", "duration_bin", "A_age", "B_age", "B_kind"}


def design(training, test):
    numeric = sorted(training[0].columns.keys() - CATEGORICAL)
    categories = [(key, value) for key in sorted(CATEGORICAL)
                  for value in sorted({r.columns[key] for r in training})]

    def block(rows):
        return np.array([[1, *(r.columns[key] for key in numeric),
                          *(r.columns[key] == value for key, value in categories)]
                         for r in rows], dtype=float)

    return block(training), block(test)


def with_type(matrix, is_trill):
    return np.column_stack((matrix, np.asarray(is_trill, dtype=float)))


def train_binary(matrix, labels):
    def objective(beta):
        scores = matrix @ beta
        loss = np.logaddexp(0, scores).sum() - scores @ labels + .5 * beta @ beta
        return loss, matrix.T @ (expit(scores) - labels) + beta

    return fit(objective, matrix.shape[1])


def train_choice(matrix, labels):
    width = matrix.shape[1]
    target = np.eye(len(KINDS))[labels]

    def objective(weights):
        beta = weights.reshape(width, len(KINDS))
        scores = matrix @ beta
        norms = logsumexp(scores, axis=1)
        loss = (norms - (scores * target).sum(axis=1)).sum() + .5 * weights @ weights
        residual = np.exp(scores - norms[:, None]) - target
        return loss, (matrix.T @ residual + beta).ravel()

    return fit(objective, width * len(KINDS)).reshape(width, len(KINDS))


def fit(objective, length):
    model = minimize(objective, np.zeros(length), method="L-BFGS-B", jac=True,
                     options={"maxiter": 2000, "ftol": 1e-12, "gtol": 1e-7})
    if not model.success or not np.isfinite(model.x).all():
        raise ValueError(f"fitting failed: {model.message}")
    return model.x


def predict_choice(matrix, beta):
    scores = matrix @ beta
    return (scores - logsumexp(scores, axis=1, keepdims=True)) / math.log(2)


def predict_start(matrix, beta):
    value = matrix @ beta
    return np.column_stack((-np.logaddexp(0, value), -np.logaddexp(0, -value))) / math.log(2)


def log_choice(scores, outcome):
    return np.where(outcome > 0, scores[np.arange(len(outcome)), outcome - 1], 0.)


def components(reference_start, updated_start, reference_choice, updated_choice, outcome):
    onset_index = (np.arange(len(outcome)), (outcome > 0).astype(int))
    start = (updated_start - reference_start)[onset_index]
    choice = log_choice(updated_choice - reference_choice, outcome)
    return np.column_stack((choice, start, choice + start))


def fitted_fold(training, test):
    train_x, test_x = design(training, test)
    train_cues = [r.trill for r in training]
    train_x_typed = with_type(train_x, train_cues)
    phee_x = with_type(test_x, np.zeros(len(test)))
    trill_x = with_type(test_x, np.ones(len(test)))
    outcome = np.array([r.outcome for r in training])
    initiated = outcome > 0
    if initiated.all() or not initiated.any():
        raise ValueError("training sample lacks initiation variation")
    baseline_start = predict_start(test_x, train_binary(train_x, initiated))
    cue_beta = train_binary(train_x_typed, initiated)
    base_choice = predict_choice(test_x, train_choice(train_x[initiated], outcome[initiated] - 1))
    cue_choice = train_choice(train_x_typed[initiated], outcome[initiated] - 1)
    choice_phee = predict_choice(phee_x, cue_choice)
    choice_trill = predict_choice(trill_x, cue_choice)
    return (baseline_start, predict_start(phee_x, cue_beta), predict_start(trill_x, cue_beta),
            base_choice, choice_phee, choice_trill)


def pair_summary(values):
    means = np.array([v.mean(axis=0) for v in values])
    mean = means.mean(axis=0)
    omit = (means.sum(axis=0) - means) / max(1, len(means) - 1)
    rng = np.random.default_rng(5343)
    boot = means[rng.integers(len(means), size=(4000, len(means)))].mean(axis=1)
    return mean, omit, np.quantile(boot, [.025, .975], axis=0)


def rendered_gain(label, means, omit, interval):
    print(label + " " + ", ".join(
        f"{key} {m * 100:+.4f} [omit {lo * 100:+.4f},{hi * 100:+.4f}; "
        f"pair bootstrap {lower * 100:+.4f},{upper * 100:+.4f}]"
        for key, m, lo, hi, lower, upper in zip(
            ("choice", "onset", "joint"), means, omit.min(axis=0), omit.max(axis=0), *interval)))


def shuffled(folds):
    rng = np.random.default_rng(65)
    changes, means = [], []
    for _ in range(199):
        changed = total = 0
        pair_gain = []
        for test, _, phee_scores, trill_scores, ref_scores, outcome in folds:
            typed = np.array([r.trill for r in test])
            labels = typed.copy()
            groups = defaultdict(list)
            for index, row in enumerate(test):
                groups[row.setting, row.cue.animal, row.columns["duration_bin"], row.block].append(index)
            for indices in groups.values():
                labels[indices] = rng.permutation(labels[indices])
            chosen = np.where(labels[:, None], trill_scores, phee_scores)
            pair_gain.append(log_choice(chosen - ref_scores, outcome).mean())
            changed += np.count_nonzero(labels != typed)
            total += len(labels)
        changes.append(changed / total)
        means.append(np.mean(pair_gain))
    return np.array(means), np.array(changes)


def coverage(label, rows, audit):
    reasons = Counter((r[3], r[5]) for r in audit)
    for kind in ("trill", "phee"):
        print(f"{label} {kind} cue audit " + ", ".join(
            f"{reason} {count}" for (cue, reason), count in sorted(reasons.items()) if cue == kind))
    classes = defaultdict(Counter)
    for row in rows:
        classes[row.support, row.cue.kind][row.pair] += 1
    for housing, duration in sorted({row.support for row in rows}):
        trills = classes[(housing, duration), "trill"]
        phees = classes[(housing, duration), "phee"]
        setting_label = "together" if housing else "out"
        print(f"{label} {setting_label} duration bin {duration}: "
              f"trill {trills.total()} calls/{len(trills)} pairs, "
              f"phee {phees.total()} calls/{len(phees)} pairs")


def write_evidence(export, audit, rows, records):
    headers = ("pair", "setting", "cue_line", "cue_animal", "cutoff", "cue_kind", "outcome", "response_lines",
               "base_no", "base_start", "cue_no", "cue_start",
               *(f"{model}_{kind}" for model in ("base", "cue") for kind in KINDS),
               "choice_gain", "onset_gain", "joint_gain")
    with export.open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output, delimiter="\t")
        writer.writerow(headers)
        writer.writerows(records)
    with export.with_name("exclusions.tsv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output, delimiter="\t")
        writer.writerow(("pair", "setting", "cue_line", "cue_kind", "cutoff", "status"))
        writer.writerows(audit)
    with export.with_name("eligible.tsv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output, delimiter="\t")
        writer.writerow(("pair", "setting", "cue_line", "cutoff", "cue_kind", "outcome",
                         "response_lines", "duration_bin"))
        writer.writerows((r.pair, r.setting, r.cue.line, str(r.cutoff), r.cue.kind, r.outcome,
                          ",".join(map(str, r.outcome_lines)), r.columns["duration_bin"]) for r in rows)


def score(rows, label, audit, export=None, shuffle=False):
    coverage(label, rows, audit)
    values, folds, contrasts, informative, records, unsupported = [], [], [], [], [], Counter()
    scored_counts = Counter()
    for pair in range(1, 11):
        train = [r for r in rows if r.pair != pair]
        support = common_support(train)
        test = [r for r in rows if r.pair == pair and r.support in support]
        supportless = [r for r in rows if r.pair == pair and r.support not in support]
        unsupported.update(r.cue.kind for r in supportless)
        if not test:
            print(f"{label} pair {pair:02} zero supported opportunities")
            continue
        positive_kinds = {r.outcome for r in test if r.outcome}
        informative.append(len({r.trill for r in test}) == 2 and len(positive_kinds) >= 2)
        train = [r for r in train if r.support in support]
        try:
            base_start, phee_start, trill_start, base_choice, phee_choice, trill_choice = fitted_fold(train, test)
        except ValueError as error:
            print(f"{label} pair {pair:02} {error}")
            return
        mask = np.array([r.trill for r in test])[:, None]
        outcome = np.array([r.outcome for r in test])
        selected_start = np.where(mask, trill_start, phee_start)
        selected_choice = np.where(mask, trill_choice, phee_choice)
        gain = components(base_start, selected_start, base_choice, selected_choice, outcome)
        contrasts.append((np.exp2(trill_choice[:, 0]) - np.exp2(phee_choice[:, 0])).mean())
        values.append(gain)
        folds.append((test, pair, phee_choice, trill_choice, base_choice, outcome))
        counts = Counter((r.cue.kind, bool(r.outcome)) for r in test)
        scored_counts.update(counts)
        print(f"{label} pair {pair:02} n {len(test)} starts {sum(outcome > 0)} "
              f"trill cues {sum(mask[:, 0])} response types {len(positive_kinds)} choice {gain[:, 0].mean()*100:+.4f}")
        if export:
            for index, row in enumerate(test):
                records.append((row.pair, row.setting, row.cue.line, row.cue.animal, str(row.cutoff),
                                row.cue.kind, row.outcome, ",".join(map(str, row.outcome_lines)),
                                *base_start[index], *selected_start[index],
                                *base_choice[index], *selected_choice[index], *gain[index]))
    if export:
        write_evidence(export, audit, rows, records)
    if not values:
        print(f"{label} supported 0/{len(rows)} across 0 pairs")
        print(f"{label} unsupported cue trill {unsupported['trill']} phee {unsupported['phee']}")
        print(f"{label} VERDICT INCONCLUSIVE (no common support)")
        return
    means, omit, interval = pair_summary(values)
    rendered_gain(label, means, omit, interval)
    usable = np.array([v.mean(axis=0)[0] for v, ok in zip(values, informative) if ok])
    plus, minus = sum(usable > 0), sum(usable < 0)
    p = sum(math.comb(plus + minus, j) for j in range(plus, plus + minus + 1)) / 2 ** (plus + minus)
    print(f"{label} supported {sum(map(len, values))}/{len(rows)} across {len(values)} pairs; "
          f"informative {len(usable)}; choice signs {plus}+ {minus}-; sign p {p:.6f}; "
          f"P(B trill | start) cue contrast {np.mean(contrasts):+.4f}")
    print(f"{label} unsupported cue trill {unsupported['trill']} phee {unsupported['phee']}")
    for kind in ("trill", "phee"):
        n = scored_counts[kind, False] + scored_counts[kind, True]
        print(f"{label} {kind} cues starts {scored_counts[kind, True]}/{n}")
    if shuffle:
        shuffled_scores, change = shuffled(folds)
        beaten = np.count_nonzero(shuffled_scores < means[0])
        meaningful = np.count_nonzero(change >= .10)
        print(f"{label} choice gain beats {beaten}/199 local label shuffles; "
              f"{meaningful}/199 change >=10% of scored labels")
        if len(usable) < 8 or len(values) < 2:
            verdict = "INCONCLUSIVE (insufficient informative pairs)"
        else:
            passes = means[0] > 0 and p < .05 and all(omit[:, 0] > 0) and np.mean(contrasts) > 0
            verdict = ("HOLDS" if passes and beaten >= 189 and meaningful >= 100
                       else "PREDICTION FAILED")
        print(f"{label} VERDICT {verdict}")

def fixture():
    assert SOURCE_LABELS == {"tr": "trill", "ph": "phee"} and response_kind("trph") == "other"
    cue = Call(2, 1, D(40), D(41), "trill")
    margin = D(".15")
    cutoff = cue.end + margin
    finished = Call(1, 2, D(37), D(38), "phee")
    active = Call(3, 2, D(37), D(43), "phee")
    cutoff_call = Call(4, 2, cutoff, cutoff, "trill")
    future = Call(5, 2, cutoff + D(".01"), cutoff + 1, "trill")
    tie = Call(6, 1, cue.start, cue.end, "phee")
    assert not guard_reason([finished, cue], cue, cutoff, margin)
    assert guard_reason([active, cue], cue, cutoff, margin) == "overlap"
    assert guard_reason([finished, cue, cutoff_call], cue, cutoff, margin) == "B-started-before-cutoff"
    assert guard_reason([finished, cue, tie], cue, cutoff, margin) == "later-or-tied-A"
    bounds = [Call(7, 1, D(0), D(0), "other"), Call(8, 1, D(90), D(90), "other")]
    before, _ = cases({(1, "together"): sorted(bounds + [finished, cue], key=lambda r: r.start)})
    after, _ = cases({(1, "together"): sorted(bounds + [finished, cue, future], key=lambda r: r.start)})
    before_cue = next(row for row in before if row.cue.line == cue.line)
    after_cue = next(row for row in after if row.cue.line == cue.line)
    assert not common_support([before_cue])
    assert before_cue.columns == after_cue.columns
    assert before_cue.outcome == 0 and after_cue.outcome == 1
    onset_null = np.log2(np.array([[.5, .5], [.5, .5]]))
    onset_signal = np.log2(np.array([[.75, .25], [.25, .75]]))
    choice_null = np.log2(np.array([[.25] * 4] * 2))
    choice_signal = np.log2(np.array([[.7, .1, .1, .1], [.1, .7, .1, .1]]))
    assignment = np.array([0, 2])
    timing = components(onset_null, onset_signal, choice_null, choice_null, assignment)
    assert not timing[:, 0].any() and all(timing[:, 1] > 0)
    choice = components(onset_null, onset_null, choice_null, choice_signal, np.array([1, 2]))
    assert all(choice[:, 0] > 0) and not choice[:, 1].any()
    print("FIXTURES PASS: cutoff, overlap, independent choice and initiation contrasts")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, help="write private prediction and audit tables")
    args = parser.parse_args()
    fixture()
    streams = load()
    print(f"INPUT {sum(map(len, streams.values()))} calls, {len(streams)} pair-setting streams")
    rows, audit = cases(streams)
    score(rows, "MAIN", audit, args.cases, shuffle=True)
    for label, margin, gap in (("GUARD .30", D(".30"), False), ("PRIOR GAP", D(".15"), True)):
        rows, audit = cases(streams, margin, gap)
        score(rows, label, audit)


if __name__ == "__main__":
    main()
