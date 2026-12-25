# Does the past-only buzz-rate design detect the 2019 sonar response?

T-478 · [#478](https://github.com/DenisSergeevitch/whales2human/pull/478) · @gulldan with Claude · 2026-12-21 · exploratory, reused records

**No. With full coverage the design saw no reduction, and a placebo test
shows why.** The open [#449](https://github.com/DenisSergeevitch/whales2human/pull/449)
could not reach its coverage floor on the 2005–2010 exposures. On the 2019
experiments of Wensveen et al. the same rules scored 26 of 27 sonar
sessions in all nine experiments. Whales produced 303 buzz minutes against
295.4 expected, a ratio of 1.03 where the rule needed 0.67 or less. The
planned reading is **not sensitive enough at this sample**.

The reason is in the expectation, not in the whales. Scored by the same
rule, 41-minute windows with no sonar at all gave a ratio of 5.35 when the
whale had not buzzed in the previous five minutes and 0.51 when it had
buzzed in two or more of them. A rate fixed from the last five minutes
does not hold for forty.

[Plan, committed before any count around a session](../../experiments/sonar-rate/plan.md) ·
[script](../../experiments/sonar-rate/rate.py) ·
[recount and post hoc checks](../../experiments/sonar-rate/check.py) ·
[replay](../../experiments/README.md#sonar-rate-control) ·
sources [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) and
[S164F](../../SOURCES.md#s164f-double-deployments) ·
follows [T-89](positive-control.md)

## The test

A null from a listener test means little until the same design has
detected a response known to exist. Wensveen et al. (2025) exposed tagged
sperm whales to 40-minute sonar passes and report fewer buzz starts as
received exposure rises. The records have hours of unexposed time before
the first session on every tag, which the earlier dataset lacked.

- **Episode.** A run of minutes with positive `SEL_max_incr` on one tag
  (sonar) or with `NS` true (no-sonar pass).
- **Stratum.** Buzz minutes among the five minutes before the session: 0,
  1 or at least 2.
- **Expectation.** The add-one buzz rate of the same tag's earlier
  pre-exposure minutes in the same stratum, times the session length. At
  least 20 reference minutes.
- **Inference.** Sign flips, bootstrap and leave-one-out over the nine
  experiments, because whales tagged together receive the same passes.
- **Pass.** At least 18 of 27 sessions in six experiments, `O/E ≤ 2/3`
  with `p < 0.05`, bootstrap upper limit below one, below one after every
  omission, and controls not meeting the same rule.

## Planned result

| | Episodes | Experiments | O | E | O/E | Sign-flip p | 95% bootstrap | Leave one out |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Sonar | 26 | 9 | 303 | 295.38 | 1.026 | 0.832 | 0.64–2.12 | 0.92–1.38 |
| No sonar | 3 | 3 | 30 | 6.42 | 4.672 | 0.875 | 0.00–10.61 | 1.84–6.99 |

One sonar session abstained with 14 reference minutes. Coverage was met.
The effect, precision and robustness items were not.

Experiments disagree by two orders of magnitude: 0.31 (259), 0.39
(244–245), 0.50 (241), 0.94 (255), 1.24 (250), 1.59 (248), 1.68 (254),
5.39 (243) and 73.8 (253). The whale on 253c never buzzed in 188 reference
minutes and then buzzed in 15 and 18 minutes of its two sessions.

Variants named in the plan, without a vote: reference limited to the last
120 minutes 0.84 (10 episodes), state added to the stratum 0.77 (19),
the authors' wider baseline 1.07 (27), tag as the cluster 1.03 with
p = 0.77, first sessions 0.87, later sessions 1.19. None meets the rule.

## Why it failed (post hoc, no vote)

**The split by stratum.** Sessions that began after five buzz-free minutes
gave 137 buzz minutes against 28.1 expected (13 sessions, ratio 4.88).
Sessions that began during foraging gave 161 against 256.7 (12 sessions,
0.63). All three no-sonar passes began in the buzz-free stratum and gave
4.67.

**Placebo windows.** We cut each tag's pre-exposure record into
consecutive 41-minute windows and scored them by the same rule, with only
earlier minutes as reference. No sonar was present.

| Stratum at window start | Windows | O | E | O/E |
| --- | ---: | ---: | ---: | ---: |
| 0 buzz minutes | 69 | 673 | 125.76 | 5.351 |
| 1 | 6 | 42 | 72.77 | 0.577 |
| 2 or more | 59 | 756 | 1,477.39 | 0.512 |
| All | 134 | 1,471 | 1,675.92 | 0.878 |

A whale that has not buzzed for five minutes is often at the surface or
starting a dive and will be foraging ten minutes later. A whale buzzing
now will surface within the session. The frozen stratum carries neither
forward, so the design reports a rise or a fall that depends only on when
the window starts. The sonar ratios by stratum (4.88 and 0.63) sit beside
the placebo ratios (5.35 and 0.51).

**An expectation matched to the session length.** For each session we took
earlier pre-exposure minutes in the same stratum and averaged the buzz
minutes over the following window of the same length (at least 20 such
windows). This is a different design chosen after the result.

| | Episodes | O | E | O/E | 95% bootstrap |
| --- | ---: | ---: | ---: | ---: | --- |
| Sonar | 26 | 303 | 303.52 | 0.998 | 0.66–1.58 |
| No sonar | 3 | 30 | 50.62 | 0.593 | 0.00–0.92 |
| Placebo | 121 | 1,347 | 1,477.89 | 0.911 | 0.80–1.21 |

With the bias removed, sonar sessions look like unexposed time. Leaving
out the whale that never buzzed in its reference gives 0.89, the same as
the placebo. The documented response is not visible at the level of a
whole session on these records. The source study found it as a dose
effect within foraging states, with depth and time of day in the model.

## What this means for #449

Its exposure ratio on the earlier dataset was 0.53 (37 against 69.71). Its
[episode table](https://github.com/DenisSergeevitch/whales2human/pull/449)
has one scored exposure in the 2+ stratum, sw09_160a MFAS with 7 against
28.20. That episode supplies 21.2 of the 32.7 missing buzz minutes. In our
placebo windows this stratum reads 0.51 with no stimulus. Whether the
earlier ratio reflects sonar or the start state cannot be told without a
placebo on that file. This is a caution for that PR and not a recount of
it.

## What to keep

- A rate design needs a placebo test on unexposed windows before it is
  used on a cue. This one fails it.
- Coverage alone does not make a positive control. Here coverage was 26
  of 27 and the design still could not see a published response.
- The repository still has no passed positive control. Every listener
  null that uses a short-history rate over a longer horizon inherits this
  bias.

**Next test.** Freeze the matched expectation with its own placebo
criterion (placebo `O/E` within 0.9–1.1 by stratum) before any cue. Then
score sessions by received level, as the source study did, because a
session-wide contrast is too coarse for this response.

## Limits

All records are reused and the outcome of the source study was known.
Three no-sonar passes cannot exclude a response to the vessel. One of
them followed two sonar sessions. Sessions on whales tagged together are
not independent, which the experiment clusters address only in part. The
placebo windows precede every session and may differ in time of day. The
matched expectation was built after seeing the planned result.

## The same rule on narwhals

25 December 2026, [#2797](https://github.com/DenisSergeevitch/whales2human/pull/2797). On [narwhals known to stop hunting near a ship](../current/narwhal-control.md) this rule scored 22 of 22 events and said "yes": 50 buzz minutes against 521.7 expected. Without one of the six whales it does not. There was no harmless event, so its control half was not run. The result here does not change.
