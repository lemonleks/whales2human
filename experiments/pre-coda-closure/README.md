# How early did the depth records predict the 10 m closures?

[Plan before scoring](plan.md) · [Scores](score.txt) · [All leads](profile.csv) · [Clock check](clocks.txt) · [Independent replay](audit.txt) · [Later diagnostics](challenge.md)

On three already studied Dominica dates, extending each wearer's preceding minute of motion **from 30 seconds before a coda began** correctly classified all 41 closures and all 16 non-closures at the nominal clock settings. The average absolute error in the amount of closure was still **26.61 m**. The forecast was conditional on the windows selected for analysis. It could not tell when a coda would start.

The [parent audit](../deep-coda-gap-attribution/README.md) already showed that the two prior motions continued from the coda end could explain all 41 closures. Reviewers checked [different lengths of motion history](https://github.com/DenisSergeevitch/whales2human/pull/4662#issuecomment-8177397780) and [intermediate clock offsets](https://github.com/DenisSergeevitch/whales2human/pull/4662#issuecomment-8177787092). I held history length fixed at 60 s and moved the last usable sample back before the **first** click. I also forecast the starting separation, so neither of the two depth gaps used to score closure enters the advance prediction.

## What was predictable

A coda is a short sequence of clicks. On each tag the last pressure sample strictly before issue and its counterpart 60 s earlier define a line, clipped at zero depth. That line forecasts every future sample. Only in scoring do we ask whether the predicted absolute depth difference at the annotated coda end shrinks by ≥10 m over the following 60 s. Caller C is the tag credited with the coda. R is the other wearer, a potential recipient. No click pattern, caller label, duration or later sample enters the two projected paths. The actual coda and both end-time depths do determine which forecasts we evaluate.

| Date | Listed | After mask | Mapped | Full wear | Both ≥5 m | Gap ≥10 m | Closed | Correct at 30 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 85 | 84 | 28 | 1 | 1 | 1 | 1 | 1 |
| 2014-04-24 | 29 | 28 | 28 | 28 | 17 | 17 | 8 | 17 |
| 2015-04-10 | 80 | 80 | 69 | 69 | 41 | 39 | 32 | 39 |
| Total | 194 | 192 | 125 | 98 | 59 | 57 | 41 | 57 |

The [T-4592 mask](https://github.com/DenisSergeevitch/whales2human/pull/4592) removes two credited calls. No equal-count cross-tag Focal interval shapes meet the 2 ms duplicate rule even ignoring time. No pressure history abstains or uses a repair in the input interval on these windows.

| Nominal forecast | Correct closures / 41 | Correct negatives / 16 | Mean absolute error in closure |
| --- | ---: | ---: | ---: |
| Both held | 0 | 16 | 98.34 m |
| C continues, R held, 30 s before | 40 | 9 | 57.08 m |
| R continues, C held, 30 s before | 21 | 9 | 86.57 m |
| Both continue, 30 s before | 41 | 16 | 26.61 m |
| Both continue, last pre-onset reading | 41 | 16 | 18.19 m |
| Both continue at coda end, parent | 41 | 16 | 18.00 m |

The 30 s result passes the exact nominal reconstruction criterion. Deleting any one date leaves zero classification errors. In a greedy subset without any shared input or target samples, 6 of 9 closed and all 9 were correctly classified. Only 6 of 57 windows had no earlier listed onset on either tag during the preceding 90 seconds. Three closed and all six were classified correctly. Neither check supplies new encounters or establishes silence. The primary panel has only three dates and the shortest has one observation. The [parent comparison with quiet times](../companion-depth-other-pairs/README.md) still has zero cases meeting its eight-control rule.

**A correct binary answer can coexist with a poor movement forecast.** In a later diagnostic, the pooled absolute error in R's own signed displacement over the minute was 21.48 m using the 30 s forecast, 16.42 m using the last pre-onset reading and 41.07 m holding depth constant. On the single window of 16 April, holding depth constant did better than the 30 s forecast (.16 vs 4.04 m). These are descriptive errors, not an estimate of the benefit of hearing a call.

## Where the prediction breaks

I tested all 301 leads in 0.1 s steps. At nominal alignment all windows were correct through a lead of 14.5 s. A missed closure occurs from 14.6 to 16.5 and 16.7 to 19.7 s, with a correct forecast at 16.6 s. In total 250 of 301 leads were perfect. Adjacent forecasts use much of the same pressure history.

I then varied the camera alignment continuously, with one constant offset per date. This changes both the measurements and the eligible set. Between 57 and 59 windows qualify, 56 always qualify and 60 qualify somewhere. At 30 s all actual closures remain detected, but one false alarm is possible. Across all leads and allowed alignments at most one label is wrong at a time. Only leads 4.2, 4.3 and 4.4 s always classify every window. Those three values were found by inspection and do not estimate a response delay.

Two S19A rows on 10 April 2015 account for **every** possible error. Both remain eligible over the full clock range. In the following examples the wearers reverse their depth order during the minute. Absolute separation can shrink and then grow. These forecasts extrapolate before any click of the selected coda.

| Row | Lead | A minus B clock | Observed closure | Forecast | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| 2872 | Last pre-onset sample | 2748.8794593 s | 8.71 m | 10.01 m | False alarm |
| 2872 | 14.6 s | 2749.3794593 s | 10.11 m | 5.45 m | Miss |
| 2872 | 30 s | 2747.8294593 s | 5.66 m | 10.23 m | False alarm |
| 2874 | 30 s | 2753.24899165 s | −0.20 m | 10.32 m | False alarm |

For 2872 the observed classification itself varies with the clock. For 2874 it stays negative. At 30 s, substituting R's two recorded depths fixes each false alarm. Substituting C's alone does not. At 14.6 s the miss is fixed by C's endpoints alone. These diagnostic substitutions use hindsight. They do not assign agency. At 30 s the alignment values producing an error cover 4.3535186 s of that date's 10 s allowed span. This length is **not a probability**. Removing the surface floor changes no binary predictions. See [offset lengths](spans.csv) and [coordinatewise bounds](bounds.csv).

## Limits and replay

These records show how much of a **selected** endpoint label was already predictable from earlier pressure. Earlier sounds, movement triggered before the current coda, shared dive conditions, tag processing or inaccurate synchronization could all matter. The data do not establish another animal's hearing, horizontal approach, intention or a lack of response. A decisive test needs independent source attribution, synchronized arrivals on the recipient, continuous motion and comparable moments selected before the cue on new dates. See [movement and hunting](../../theories/current/listener-summary.md). No progress check changes.

The Dominica Sperm Whale Project collected the observations. [S19A](../../SOURCES.md#s19a-retagged-deployment), [Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665), supplies [retagged annotations at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). No separate dataset license identified. Link only. [S06](../../SOURCES.md#s06-depth-and-posture), [Jacobs and colleagues (2024), Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0, supplies pressures. Credit the [original clock and pressure audit](https://github.com/DenisSergeevitch/whales2human/pull/4662), [camera alignment](https://github.com/DenisSergeevitch/whales2human/pull/2023) and [sample repairs](../../tools/s06.py). The [input list](../deep-coda-gap-attribution/settings.py) names the six tag stems and checksums. No original data are included.

From the repository root with Python 3.12.14, supply the original CSV and a directory containing each tag stem followed by prh10.mat. The upstream base is 5c2215c35d4472f93f8e0c2c9b8c0b1ce43782e7. The plan was recorded locally before scoring. The challenge was specified after seeing the primary outcome. There are no manual decisions.

```sh
set -eu
D=$(mktemp -d)
python3.12 -m venv "$D/env"
P="$D/env/bin/python3"
"$P" -m pip install numpy==2.3.5 scipy==1.16.3
S=experiments/pre-coda-closure
H=experiments/deep-coda-gap-attribution
: "${RETAG_CSV:?path to S19A CSV}" "${S06_DIR:?folder of six S06 MAT files}"
"$P" -IB -W error "$S/test.py"
"$P" -IB -W error "$H/score.py" "$RETAG_CSV" "$S06_DIR" > "$D/parent.txt"
"$P" -IB -W error "$H/check.py" "$RETAG_CSV" "$S06_DIR"
"$P" -IB -W error "$S/forecast.py" "$RETAG_CSV" "$S06_DIR" "$D/profile.csv" > "$D/score.txt"
"$P" -IB -W error "$S/clocks.py" "$RETAG_CSV" "$S06_DIR" "$D/bounds.csv" > "$D/clocks.txt"
"$P" -IB -W error "$S/audit.py" "$RETAG_CSV" "$S06_DIR" "$D/bounds.csv" "$D/profile.csv" "$D/spans.csv" > "$D/audit.txt"
for f in profile.csv score.txt bounds.csv clocks.txt spans.csv audit.txt; do
  diff -u "$S/$f" "$D/$f"
done
```

Expect nine synthetic tests, 230 parent checks and six matching outputs. In [profile.csv](profile.csv) and related tables one lead tick is 0.1 s. The two independent readings use a forward sweep of exact clock events and [intersections of inverse sampling intervals](inverse.py). The latter also evaluates all 57 × 301 nominal forecasts with scalar arithmetic. Its all-offset comparison holds each date's clock fixed across all rows. Minima for separate columns need not occur at the same clock. The smallest absolute distance from the 10 m cut was over 0.00006 m. [audit.py](audit.py) compares independent classifications, errors and all 16 bound columns. This is code verification on shared recordings.
