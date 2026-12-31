"""T-5177: replay the locked watch schedules on pinned hourly labels."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timedelta
from hashlib import sha256
from io import StringIO
from math import log, log1p
from pathlib import Path
from statistics import mean
import subprocess

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
INPUT = "experiments/killer-whale-visits/hourly"
ROOT = Path(__file__).resolve().parents[2]
PINS = {
    "AB": "c3a9c54efd5d245a52a722f373c3163ead99b30223da94b7cfa672c06ad747af",
    "CB-1": "7152171596c71d8098223eaa0bffe6630e6d37d960de46893c3d7e0bd3917ad1",
    "CB-2": "2d8eeb52cee7fb611eaa9555b8c6d49457f102942b496481fc3e1ef8e473312c",
    "KOA": "7601a50f59db916fcdceb88a0763691e0f5fbc0c549cd8e26369e8707acf43ec",
    "PT": "ebd601ffd8876d53809177e9195e1a8d8b0c56aa5d0c20ede0b763f47cc7a17b",
    "QN": "b5733f0700bf627bec0e80d5afa1d1c3a69deee92f487559997a827548791e16",
}
MASKS = ((1, 2, 7, 8), (3, 4, 5, 6), (1, 3, 5, 7), (2, 4, 6, 8))


@dataclass(frozen=True)
class View:
    target: tuple
    season: int
    schedule: int
    positives: int
    negative_hours: int
    lag: int
    outcome: int

    @property
    def cell(self):
        return self.target[0], self.season, self.positives, self.negative_hours

    @property
    def short(self):
        return self.lag <= 3

    @property
    def age_only_cell(self):
        return self.cell[:3], self.short


@dataclass(frozen=True)
class Prediction:
    view: View
    baseline: float
    elapsed: float
    elapsed_only: float

    def losses(self):
        return tuple(
            -log(probability) if self.view.outcome else -log1p(-probability)
            for probability in (self.baseline, self.elapsed, self.elapsed_only)
        )


def read_rows():
    hourly = defaultdict(lambda: defaultdict(list))
    for filename, digest in PINS.items():
        raw = subprocess.check_output(
            ["git", "show", f"{BASE}:{INPUT}/{filename}.csv"], cwd=ROOT
        )
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"Input hash mismatch for {filename}")
        site = filename.split("-")[0]
        for row in csv.DictReader(StringIO(raw.decode("utf-8"))):
            timestamp = datetime.strptime(row["tbin"], "%m/%d/%Y %H:%M")
            hourly[site][timestamp].append(row)
    if sum(len(rows) for site in hourly.values() for rows in site.values()) != 85576:
        raise ValueError("Wrong source row count")
    return hourly


def make_roster(hourly):
    source_years = {stamp.year for site in hourly.values() for stamp in site}
    years = range(min(source_years), max(source_years) + 1)
    candidates = Counter()
    eligible = {}
    excluded = {}
    views = []
    no_hit = Counter()
    for site, stamps in sorted(hourly.items()):
        for stamp in sorted(stamps):
            if stamp.hour != 12 or stamp.minute != 0:
                continue
            day = stamp.date()
            key = site, day
            candidates[day.year] += 1
            hours = [stamps.get(stamp - timedelta(hours=lag), []) for lag in range(9)]
            reasons = set()
            for rows in hours:
                if not rows:
                    reasons.add("missing")
                elif len(rows) != 1:
                    reasons.add("duplicate")
                elif (rows[0]["Effort_Bin"], rows[0]["Effort_Sec"]) != ("12", "3600"):
                    reasons.add("effort")
            if reasons:
                excluded[key] = sorted(reasons)
                continue
            counts = [int(rows[0]["Count_Bin"]) for rows in hours]
            if any(not 0 <= count <= 12 for count in counts):
                raise ValueError(f"Invalid count in complete opportunity {key}")
            labels = [int(count > 0) for count in counts]
            eligible[key] = labels[0]
            for schedule, lags in enumerate(MASKS, 1):
                hits = [lag for lag in lags if labels[lag]]
                if not hits:
                    no_hit[day.year] += 1
                    continue
                recent = min(hits)
                views.append(
                    View(key, (day.month - 1) // 3, schedule,
                         len(hits), lags.index(recent), recent, labels[0])
                )
    return years, candidates, eligible, excluded, views, no_hit


def fit(training):
    base = defaultdict(list)
    sub = defaultdict(list)
    age_only = defaultdict(list)
    for view in training:
        base[view.cell].append(view)
        sub[view.cell, view.short].append(view)
        age_only[view.age_only_cell].append(view)
    supported = {
        cell for cell in base
        if all(len({v.target for v in sub[cell, short]}) >= 20 for short in (True, False))
    }
    return base, sub, age_only, supported


def smoothed(views):
    return (sum(view.outcome for view in views) + 0.5) / (len(views) + 1)


def held_predictions(views, years):
    for year in years:
        within = [v for v in views if v.target[1].year == year]
        training = [v for v in views if v.target[1].year != year]
        base, sub, age_only, supported = fit(training)
        predictions = []
        for view in within:
            cell = view.cell
            if cell not in supported:
                continue
            p = smoothed(base[cell])
            age = sub[cell, view.short]
            elapsed = (sum(other.outcome for other in age) + 20 * p) / (len(age) + 20)
            predictions.append(Prediction(view, p, elapsed, smoothed(age_only[view.age_only_cell])))
        yield year, predictions


def metrics(predictions):
    per_day = defaultdict(list)
    for prediction in predictions:
        per_day[prediction.view.target].append(prediction.losses())
    losses = tuple(mean(mean(values) for values in by_model)
                   for by_model in zip(*(zip(*day) for day in per_day.values())))
    positive_days = len({p.view.target for p in predictions if p.view.outcome})
    return len(per_day), positive_days, losses


def formatted(losses):
    if not losses:
        return "effort=NA elapsed=NA gain=NA elapsed_only=NA"
    base, elapsed, elapsed_only = losses
    return f"effort={base:.6f} elapsed={elapsed:.6f} gain={base - elapsed:+.6f} elapsed_only={elapsed_only:.6f}"


def per_year_losses(held):
    return [metrics(predictions)[2] for _, predictions in held if predictions]


def site_counts(held):
    return Counter(site for _, predictions in held
                   for site, _ in {p.view.target for p in predictions})


def show_breakdown(held, groups, attribute, name):
    for group in groups:
        pool = [p for _, predictions in held for p in predictions if attribute(p.view) == group]
        days, hits, losses = metrics(pool)
        print(f"{name} {group} days={days} positive_days={hits} views={len(pool)} {formatted(losses)}")


def save_details(directory, eligible, excluded, views, held):
    if ROOT == directory.resolve() or ROOT in directory.resolve().parents:
        raise ValueError("Put detailed output outside the worktree")
    directory.mkdir(parents=True, exist_ok=True)
    found = {p.view: p for _, predictions in held for p in predictions}
    with (directory / "views.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("site", "date", "mask", "positives", "negative_hours", "lag",
                         "label", "effort", "elapsed", "elapsed_only", "effort_call", "elapsed_call"))
        by_key = {(v.target, v.schedule): v for v in views}
        for target, outcome in eligible.items():
            for schedule in range(1, len(MASKS) + 1):
                view = by_key.get((target, schedule))
                if view is None:
                    writer.writerow((*target, schedule, 0, "", "", outcome, "no-hit", "", "", "", ""))
                    continue
                prediction = found.get(view)
                prefix = (*target, schedule, view.positives, view.negative_hours, view.lag, outcome)
                if prediction is None:
                    writer.writerow((*prefix, "unsupported", "", "", "", ""))
                    continue
                p, q = prediction.baseline, prediction.elapsed
                writer.writerow((*prefix, p, q, prediction.elapsed_only, int(p >= 0.5), int(q >= 0.5)))
    with (directory / "exclusions.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("site", "date", "reasons"))
        for target, reasons in excluded.items():
            writer.writerow((*target, "+".join(reasons)))


def run(details=None):
    years, candidates, eligible, excluded, views, no_hit = make_roster(read_rows())
    held = list(held_predictions(views, years))
    eligible_year = Counter(day.year for _, day in eligible)
    excluded_year = Counter(day.year for _, day in excluded)
    causes = Counter(reason for reasons in excluded.values() for reason in reasons)
    print(f"candidate_days={sum(candidates.values())} eligible_days={len(eligible)} "
          f"excluded_days={len(excluded)} missing={causes['missing']} "
          f"duplicate={causes['duplicate']} effort={causes['effort']} no_hit_views={sum(no_hit.values())}")
    for year, predictions in held:
        days, hits, losses = metrics(predictions)
        print(f"year {year} candidate_days={candidates[year]} eligible_days={eligible_year[year]} "
              f"excluded_days={excluded_year[year]} no_hit_views={no_hit[year]} "
              f"scored_days={days} positive_days={hits} views={len(predictions)} {formatted(losses)}")
    scored_years = per_year_losses(held)
    average = tuple(mean(values) for values in zip(*scored_years))
    sites = site_counts(held)
    days = sum(sites.values())
    used_views = sum(len(predictions) for _, predictions in held)
    print(f"held years={len(scored_years)} sites={len(sites)} days={days} views={used_views} {formatted(average)}")
    show_breakdown(held, sorted({v.target[0] for v in views}), lambda v: v.target[0], "site")
    show_breakdown(held, range(1, len(MASKS) + 1), lambda v: v.schedule, "schedule")
    if details is not None:
        save_details(details, eligible, excluded, views, held)
    if not scored_years:
        print("verdict=INCONCLUSIVE reason=no_scored_years")
        return
    gains = [base - elapsed for base, elapsed, _ in scored_years]
    year_deletions = [mean(gains[:i] + gains[i + 1:]) for i in range(len(gains))] if len(gains) > 1 else []
    if year_deletions:
        print(f"delete_year gain_range={min(year_deletions):+.6f} to {max(year_deletions):+.6f}")
    largest = min(sites, key=lambda site: (-sites[site], site))
    reduced = list(held_predictions([v for v in views if v.target[0] != largest], years))
    reduced_losses = per_year_losses(reduced)
    reduced_sites = len(site_counts(reduced))
    reduced_average = tuple(mean(values) for values in zip(*reduced_losses))
    print(f"delete_site {largest} years={len(reduced_losses)} sites={reduced_sites} {formatted(reduced_average)}")
    support = len(gains) >= 4 and len(sites) >= 2 and len(reduced_losses) >= 4 and reduced_sites >= 2
    improves = (support and mean(gains) >= 0.005 and 4 * sum(gain > 0 for gain in gains) >= 3 * len(gains)
                and min(year_deletions) > 0 and reduced_average[0] > reduced_average[1])
    if improves:
        verdict = "USEFUL"
    elif support and mean(gains) <= 0:
        verdict = "NO_AVERAGE_GAIN"
    else:
        verdict = "INCONCLUSIVE"
    print(f"verdict={verdict} positive_years={sum(gain > 0 for gain in gains)}/{len(gains)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--details", type=Path)
    run(parser.parse_args().details)
