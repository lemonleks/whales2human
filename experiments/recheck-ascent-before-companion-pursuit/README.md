# T-5371 · Ascent onset before another whale's pursuit

2026-12-31 · @SeiOkami with OpenAI Codex · [PR #5371](https://github.com/DenisSergeevitch/whales2human/pull/5371) · [Frozen plan](plan.md)

A new sustained rise on A did not improve B's forecast of entering a marked pursuit within two minutes. On 484 B decisions from six reused Norwegian encounters, date-weighted log loss rose from **0.656983 to 0.657641 nats**. The two forecasts use the same previously recorded depth, motion and sound history from both wearers. The expanded forecast adds the ascent flag from A's four completed depth minutes. The predicted decrease in pursuit probability had the expected negative coefficient in five of six fits but missed the forecast test.

| Encounter | Decisions | Marked pursuits | Ascent decisions | Marked pursuits after ascent | History log loss | With ascent |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 | 97 | 34 | 4 | 2 | 0.522435 | 0.523176 |
| 2017-07-01 | 39 | 10 | 3 | 1 | 0.577181 | 0.577198 |
| 2017-07-05 | 82 | 22 | 3 | 1 | 0.706709 | 0.708007 |
| 2019-09-01 | 68 | 41 | 4 | 1 | 0.708498 | 0.710334 |
| 2019-09-12 | 73 | 42 | 3 | 2 | 0.746888 | 0.746986 |
| 2019-09-16 | 125 | 81 | 6 | 3 | 0.680188 | 0.680146 |
| Total or equal-date mean | 484 | 230 | 23 | 10 | 0.656983 | 0.657641 |

The 484 rows span 13 directions, 13 tag deployments and 435 distinct B search trains. Each of the 23 onset rows refers to a different A onset time and B train. There were 10 marked transitions and 13 nontransitions on these rows. Without an onset, 220 of 461 were transitions. The schedule and clock coverage floors passed. There were 11,743 excluded direction-times: 6,249 without the required past depth or session, 2,575 with A's latest complete depth minute too old, 2,107 without a completed A minute, 745 outside a qualifying B search train, 45 without continuous minute coverage and 22 failing session or sonar screening. Among all 254 scored nontransitions, 14 trains continued through the horizon, 104 had an unpaired first buzz mark and 136 ended without a subsequent buzz mark within the horizon.

The date bootstrap gave nominal 95% ranges of 0.588862 to 0.715980 for the rival, 0.589535 to 0.716744 with the flag and **−0.001264 to −0.000131** for the gain (rival minus with flag). The interval resamples dates with the held-out predictions fixed. Brier error also rose from 0.232324 to 0.232645. The forecast moved probability away from the observed result on 269 rows, including 12 onset rows. For example, at 03:35:58.2 UTC on 6 July 2017, the pursuit by sw17_186b after the observed ascent onset of sw17_186a had probability 0.5450 from history and 0.5107 with the onset. Its search and pursuit are data rows 14233 and 14234 in the pinned audit extract. The four preceding A depth rows are 20157–20160 in the pinned minute extract. The overnight case stays with the July 5 encounter.

| Guard or control | Scored decisions | Gain in nats |
| --- | ---: | ---: |
| Refit without 16 September 2019 | 359 | −0.000898 |
| Refit without 12 September 2019 | 411 | −0.000644 |
| A clock −15 s | 483 | −0.000393 |
| A clock +15 s | 483 | −0.000592 |
| Before both tags' first marked sonar | 246 | −0.005413 |
| Nonoverlapping B horizons | 242 | −0.002994 |
| Stale onset, 120 s earlier | 484 | −0.004471 |
| Future onset, 120 s later | 484 | +0.002128 |

The clock shifts removed six opportunities and added five each. Among retained rows they changed six ascent flags at −15 s and 15 at +15 s. Every fixed-prediction date omission had a negative gain. The future control is unavailable at issue and cannot be a forecast. Its better fit weakens a directional interpretation and could reflect shared foraging conditions or placement of the annotation and depth windows.

**Verdict: retire the fixed forecast on these records.** Only 23 observed ascent onsets had a companion still in the eligible search risk set. Minimum depth is a minute-scale summary. The source provides neither direct arrivals nor the location of prey, and the sole Norwegian pair with verified sustained proximity lacks the paired minute depths needed here. The result cannot bound effects of smaller or shorter responses or establish what a whale heard. A decisive comparison would use synchronized acoustic and depth tags on new verified associates and time actual arrivals independently of the observed response. [Pair proximity audit](../../theories/failed/norway-pair-separation.md) · [Retired prediction](../../theories/failed/ascent-before-companion-pursuit.md).

## Replay

Python 3.11 or later with NumPy and SciPy. Tested with NumPy 1.26.4 and SciPy 1.16.2. Run from the repository root with a writable destination for the cases. The scorer verifies both [pinned S2648R adaptations](plan.md#pinned-records-and-allocation), reads them locally or from the frozen Git tree, and uses no external downloads. The following paths use the study's private directory layout.

```sh
python -I -B -X utf8 experiments/recheck-ascent-before-companion-pursuit/score.py --cases ../private/ascent-cases.json
python -I -B -X utf8 experiments/recheck-ascent-before-companion-pursuit/check.py --cases ../private/ascent-cases.json
```

Expect `primary cases=484 cue=23 pursuit=230 dates=6` and `VERDICT: NOT SUPPORTED`. The checker independently reads the inputs, rebuilds all nominal opportunities and exclusions, matches prior feature values and source locators, and refits both models with Newton iteration. It reproduced the date losses within 0.00000001 and the probabilities within 0.0000001. It also checks that changing the future depth or marked onset leaves the pre-issue decision intact. Case-level output and misses stay out of Git.
