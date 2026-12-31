"""Independently recount opportunity sets and the score from saved predictions."""

import argparse
import gzip
import io
import math
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

SOURCE = "0fd5f0587ef4e06e9b1d7768d007c9ca36f1fdc6:experiments/papa-season"
SPAN_START = pd.to_datetime(["2020-12-01", "2021-06-01", "2021-12-01", "2022-06-01"])
SPAN_END = pd.to_datetime(["2021-02-28", "2021-08-31", "2022-02-28", "2022-08-23"])
RECORDER = "nrs_02_2020-2022"
KEY = ["begin", "piece"]


def read_table(name):
    content = subprocess.check_output(["git", "show", f"{SOURCE}/{name}"])
    return pd.read_csv(io.BytesIO(gzip.decompress(content)))


def audited_population():
    pieces = read_table("pieces-02-12-1-2-6-7-8.csv.gz").query("deployment == @RECORDER").copy()
    manifest = read_table("files/02.csv.gz").query("deployment == @RECORDER")
    pieces = pieces[pieces.begin.isin(manifest.begin)]
    seconds = pd.to_timedelta(pieces.begin.str[13:].astype(int), unit="s")
    pieces["ts"] = pd.to_datetime(pieces.begin.str[:13], format="%Y%m%dT%H%M") + seconds
    pieces["day"] = pieces.ts.dt.normalize()
    pieces["group"] = -1
    for g in range(4):
        pieces.loc[pieces.day.between(SPAN_START[g], SPAN_END[g]), "group"] = g
    pieces = pieces.query("group >= 0")
    complete = pieces.groupby("begin").agg(
        pieces=("piece", "size"), unique=("piece", "nunique"), first=("piece", "min"),
        last=("piece", "max"), shortest=("seconds", "min"), longest=("seconds", "max"),
    )
    complete = complete.query("pieces == 4 and unique == 4 and first == 0 and last == 3 and shortest == 200 and longest == 200")
    pieces = pieces[pieces.begin.isin(complete.index)].sort_values(KEY)
    fields = ["wide", "noise", "full"]
    before = pieces.groupby("begin")[fields].shift()
    after = pieces[["full", "clock", "thump", "noise", "score", "clicks"]]
    valid = np.isfinite(before).all(axis=1) & np.isfinite(after).all(axis=1) & (before.full < 1000)
    pieces = pieces[valid].query("piece > 0 and full < 1000 and clock == 0 and thump < -4").copy()
    pieces["slot"] = (pieces.ts.dt.hour // 4).astype("int64")
    pieces["band"] = np.floor(pieces.noise / 4).astype("int64")
    by_group = pieces.groupby(["slot", "band", "group"]).begin.nunique().unstack(fill_value=0)
    shared = (by_group >= 10).all(axis=1)
    kept = pieces.merge(shared[shared].rename("keep").reset_index()[["slot", "band"]], on=["slot", "band"])
    kept["mark"] = ((kept.score >= 15) & (kept.clicks >= 10)).astype(int)
    kept["block"] = [(day - SPAN_START[g]).days // 14 for day, g in zip(kept.day, kept.group)]
    return pieces, kept, int(shared.sum())


def verify_scores(kept, audit):
    prediction = pd.read_csv(audit / "predictions.csv")
    observed = kept.query("group >= 2")
    columns = [*KEY, "group", "block", "mark"]
    pd.testing.assert_frame_equal(
        observed[columns].sort_values(KEY).reset_index(drop=True),
        prediction[columns].sort_values(KEY).reset_index(drop=True),
        check_dtype=False,
    )
    losses = []
    for predictor in ("p_base", "p_calendar"):
        prediction["loss"] = [
            -math.log(p) if y else -math.log1p(-p)
            for y, p in zip(prediction.mark, prediction[predictor])
        ]
        losses.append(prediction.groupby(["group", "block"]).loss.mean().groupby("group").mean().mean())
    print(f"Independent test targets: {len(prediction)}; marks {int(prediction.mark.sum())}")
    print(f"Independent test loss: {losses[0]:.6f} -> {losses[1]:.6f}; gain {losses[0] - losses[1]:+.6f}")
    return prediction


def verify_recovery(kept, audit):
    trials = read_table("laid-02-12-1-2-6-7-8.csv.gz")
    trials = trials.query("level == 60").merge(kept[KEY + ["group", "block", "slot", "band"]], on=KEY)
    trials = trials.query("group >= 2").copy()
    trials["found"] = ((trials.score >= 15) & (trials.clicks >= 10)
                       & (trials.clock == 0) & (trials.thump < -4) & (trials.own >= 0.5)).astype(int)
    trial_audit = pd.read_csv(audit / "recoveries.csv")
    trial_columns = [*KEY, "group", "block", "donor", "found"]
    pd.testing.assert_frame_equal(
        trials.rename(columns={"whale": "donor"})[trial_columns].sort_values(KEY).reset_index(drop=True),
        trial_audit[trial_columns].sort_values(KEY).reset_index(drop=True),
        check_dtype=False,
    )
    joined = trials.merge(trial_audit[KEY + ["p_recovery"]], on=KEY, validate="one_to_one")
    joined["residual"] = joined.found - joined.p_recovery
    cells = joined.groupby(["group", "slot", "band"]).residual.agg(["size", "mean"]).unstack("group").dropna()
    n_winter, n_summer = cells["size"][2], cells["size"][3]
    weights = 1 / (1 / n_winter + 1 / n_summer)
    contrast = np.average(cells["mean"][3] - cells["mean"][2], weights=weights)
    print(f"Independent recovery hosts: {len(joined)}; found {int(joined.found.sum())}")
    print(f"Independent matched recovery residual: {contrast:+.4f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audit", type=Path)
    args = parser.parse_args()
    raw, kept, cells = audited_population()
    print(f"Independent common support: {cells} cells, {len(kept)}/{len(raw)} eligible targets")
    verify_scores(kept, args.audit)
    verify_recovery(kept, args.audit)


if __name__ == "__main__":
    main()
