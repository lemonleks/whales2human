"""Audit whether received peaks rank new turns above prior visible movement."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from itertools import combinations
import json
from pathlib import Path
import subprocess

PIN = "5be377c45d0599daf8bc54cd611a02b191f9782a:experiments/turn-window/anchors.csv"
DIGEST = "1d9de1fb05b025b2d9898b223c685cc99c72c6036ca84b7a4cb087457fdf737c"
GROUPS = "DM"
SPACINGS = (25, 80)
BINARY = {"0", "1"}
EXCLUSIONS = ("roles", "visual", "unknown_turn", "disagreement")


@dataclass(frozen=True)
class Anchor:
    identifier: str
    approacher: int
    overlap: int
    prior: int
    future: int
    counts: dict

    @property
    def stratum(self):
        return self.identifier[0], self.approacher, self.overlap


def load():
    raw = subprocess.check_output(["git", "show", PIN])
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Pinned anchor table digest mismatch")
    rows = list(csv.DictReader(StringIO(raw.decode("utf-8"))))
    identifiers = {row["id"] for row in rows}
    if len(rows) != 35 or len(identifiers) != 35:
        raise ValueError("Expected 35 unique anchors")
    if Counter(identifier[:1] for identifier in identifiers) != {"D": 26, "M": 9}:
        raise ValueError("Unexpected camera composition")
    retained = []
    excluded = []
    for row in sorted(rows, key=lambda row: row["id"]):
        reason = None
        if row["flag"] == "roles":
            reason = "roles"
        elif any(row[field] not in BINARY for field in ("A", "B", "overlap")):
            reason = "visual"
        elif any(row[field] not in BINARY for field in ("judge1", "judge2")):
            reason = "unknown_turn"
        elif row["judge1"] != row["judge2"]:
            reason = "disagreement"
        if reason:
            excluded.append((row["id"], reason))
            continue
        counts = {spacing: int(row[f"n{spacing}"]) for spacing in SPACINGS}
        if min(counts.values()) < 0:
            raise ValueError(f"Negative peak count on {row['id']}")
        retained.append(Anchor(
            row["id"], int(row["A"]), int(row["overlap"]), int(row["B"]),
            int(row["judge1"]), counts,
        ))
    return retained, excluded


def sign(number):
    return int(number > 0) - int(number < 0)


def tally(anchors, spacing):
    strata = defaultdict(list)
    for row in anchors:
        strata[row.stratum].append(row)
    cells = {group: Counter() for group in GROUPS}
    pairs = []
    for stratum, rows in sorted(strata.items()):
        for first, second in combinations(rows, 2):
            count = sign(first.counts[spacing] - second.counts[spacing])
            prior = first.prior - second.prior
            future = first.future - second.future
            key = (count * prior, count * future, count == 0, prior == 0, future == 0)
            cells[stratum[0]][key] += 1
            pairs.append((first.identifier, second.identifier, *key))
    return cells, pairs


@dataclass(frozen=True)
class Result:
    pairs: int
    count_ties: int
    label_ties: tuple
    signs: tuple
    both_informative: int
    difference_signs: tuple

    @property
    def totals(self):
        return tuple(positive - negative for negative, _, positive in self.signs)

    @property
    def gap(self):
        prior, future = self.totals
        return Fraction(future - prior, self.pairs) if self.pairs else None

    @property
    def comparison(self):
        if any(negative + positive == 0 for negative, _, positive in self.signs):
            return "unsupported"
        prior, future = self.totals
        return "lead" if future > 0 and future > prior else "miss"


def summarize(cells):
    signs = tuple(
        tuple(sum(n for key, n in cells.items() if key[i] == value) for value in (-1, 0, 1))
        for i in (0, 1)
    )
    difference_signs = tuple(
        sum(n for (prior, future, *_), n in cells.items() if sign(future - prior) == value)
        for value in (-1, 0, 1)
    )
    return Result(
        cells.total(),
        sum(n for key, n in cells.items() if key[2]),
        tuple(sum(n for key, n in cells.items() if key[i]) for i in (3, 4)),
        signs,
        sum(n for (prior, future, *_), n in cells.items() if prior and future),
        difference_signs,
    )


def verdict(states):
    if "miss" in states:
        return "criterion failed"
    if "unsupported" in states:
        return "criterion unresolved"
    return "directional lead"


def fmt(value):
    return "NA" if value is None else f"{float(value):+.6f}"


def emit(anchors, excluded, baseline, deletions):
    refused = Counter((i[0], reason) for i, reason in excluded)
    strata = defaultdict(list)
    for row in anchors:
        strata[row.stratum].append(row)
    for group in GROUPS:
        print(group, "retained", sum(row.identifier.startswith(group) for row in anchors),
              "exclusions " + " ".join(f"{why}={refused[group, why]}" for why in EXCLUSIONS))
        for a in (0, 1):
            for overlap in (0, 1):
                rows = strata[group, a, overlap]
                print(f"{group} A={a} overlap={overlap} anchors={len(rows)} "
                      f"prior_yes={sum(row.prior for row in rows)} "
                      f"future_yes={sum(row.future for row in rows)} "
                      f"pairs={len(rows) * (len(rows) - 1) // 2}")
    for spacing in SPACINGS:
        for group in GROUPS:
            result = baseline[spacing, group]
            prior, future = (
                Fraction(total, result.pairs) if result.pairs else None
                for total in result.totals
            )
            print(f"{spacing} ms {group}: pairs={result.pairs} prior={fmt(prior)} "
                  f"future={fmt(future)} gap={fmt(result.gap)} {result.comparison}")
            print(f"  count_ties={result.count_ties} label_ties(P,F)={result.label_ties} "
                  f"prior(-,0,+)={result.signs[0]} future(-,0,+)={result.signs[1]} "
                  f"both_informative={result.both_informative} "
                  f"gap_signs={result.difference_signs}")
            for name, label_ties, signs in zip(("prior", "future"), result.label_ties, result.signs):
                discordant = result.pairs - label_ties
                negative, _, positive = signs
                half_ties = discordant - negative - positive
                auc = Fraction(2 * positive + half_ties, 2 * discordant) if discordant else None
                print(f"  {name}: different_labels={discordant} concordance={fmt(auc)}")
            retests = [deleted[spacing, group] for deleted in deletions.values()]
            supported = [r.gap for r in retests if r.comparison != "unsupported"]
            print(f"  leave-one gap={fmt(min(supported, default=None))} "
                  f"to {fmt(max(supported, default=None))} "
                  f"unsupported={len(retests) - len(supported)}/{len(retests)}")
        gaps = [baseline[spacing, group].gap for group in GROUPS]
        mean = sum(gaps) / len(gaps) if None not in gaps else None
        print(f"{spacing} ms equal-group gap={fmt(mean)}")

    status = verdict({result.comparison for result in baseline.values()})
    retests = Counter(verdict({r.comparison for r in deleted.values()}) for deleted in deletions.values())
    print(f"Verdict: {status}")
    print(f"Leave-one verdicts: failed={retests['criterion failed']} "
          f"unresolved={retests['criterion unresolved']} leads={retests['directional lead']}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", type=Path, help="write the complete private case audit")
    args = parser.parse_args()
    anchors, excluded = load()
    baseline = {}
    deletions = {row.identifier: {} for row in anchors}
    details = {"excluded": excluded, "retained": [row.identifier for row in anchors], "pairs": {}}
    for spacing in SPACINGS:
        cells, pairs = tally(anchors, spacing)
        baseline.update({(spacing, group): summarize(cells[group]) for group in GROUPS})
        details["pairs"][spacing] = [
            dict(zip(("first", "second", "prior_score", "future_score", "count_tie",
                      "prior_label_tie", "future_label_tie"), pair))
            for pair in pairs
        ]
        for omitted, results in deletions.items():
            remaining = [row for row in anchors if row.identifier != omitted]
            cells, _ = tally(remaining, spacing)
            results.update({(spacing, group): summarize(cells[group]) for group in GROUPS})
    emit(anchors, excluded, baseline, deletions)
    if args.cases:
        args.cases.write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
