# T-5343 · Does a marmoset's call type predict its partner's next call?

2026-12-31 · @SeiOkami with Codex · [#5343](https://github.com/DenisSergeevitch/whales2human/pull/5343)

**The fixed forecast failed.** Adding trill versus phee reduced the held-out score for the mate's next call choice by **0.0532 bits per 100 opportunities**, compared with the same forecast using recent partner and listener activity, the listener's recent call types, housing and cue duration. The score fell on five of ten reused pairs and improved on five. The choice loss persisted after omitting any one pair. The test leaves the underlying behavioral effect open.

We separated predictions of whether the mate starts and which call category would start. Each model returned probabilities for all outcomes at the same cutoff, 0.15 s after the marked cue ended. Choice score has zero contribution when there is no start. Roles and housing conditions of each pair were withheld together. [Plan](plan.md)

| Analysis | On common support / eligible | Choice gain | Any-start gain | Joint gain |
| --- | ---: | ---: | ---: | ---: |
| Main | 7,876 / 8,212 | −0.0532 | −0.0026 | −0.0558 |
| 0.30 s guard | 7,714 / 7,884 | −0.0727 | +0.0326 | −0.0401 |
| Screen for recent recording gaps | 3,956 / 4,452 | −0.1345 | +0.0668 | −0.0677 |

Gains are equal-pair means in bits per 100 opportunities. Main 95% bootstrap ranges, redrawing pairs' fixed held-out scores, were −0.1031 to −0.0092 (choice), −0.0713 to +0.0536 (any start) and −0.1629 to +0.0292 (joint). These ranges condition on the fitted forecasts and reuse the same training collection. The choice gain ranged from −0.0624 to −0.0378 when leaving out one scored pair at a time. The exact one-sided sign test was 0.623047. The fitted cue contrast in trill probabilities conditional on an initiation was −0.14 percentage points in the main analysis and changed sign with the stricter guard.

The annotated mate began a call after 1,326/7,557 supported trill cues and 48/319 phee cues. These are unadjusted counts. The forecasts used identical opportunities and evaluated prior behavior. All 10,393 cue decisions were retained for audit. The timing and overlap rules removed 2,181 opportunities and training-only duration and housing support removed another 336, including 175 of 494 eligible phee cues. The wavering start gains and the low number of phee-cued starts limit the behavioral comparison.

The choice gain beat 118/199 local cue-label shuffles. None met the planned 10% label-change floor. With 319 phee cues among 7,876 supported trials, even a shuffle unrestricted by local strata can move at most 638 labels (8.1%) while preserving type counts. This positive-verdict guard was unattainable in the scored sample. The forecast loss also missed the prespecified gain criterion by itself. A repeat needs a more balanced set of cues, matched duration and opportunities for the mate to use both call types.

## Input, replay and verification

Landman, Sharma, Hyman, Fanucci-Kiss, Meisner, Parmar, Feng and Desimone collected and annotated the calls. We reused all ten cage pairs from their MIT-licensed [S2627C](../../SOURCES.md#s2627c-marmosets-in-one-cage) extract. Verify the compressed file against the [corrected SHA-256](plan.md#input-digest-correction). Landman et al. describe phees as particularly hard to attribute because they can clip or have similar amplitudes on the two microphones. Original recording joins and each mate's actual received sound are unmarked in the extract. Misassignment, missed calls, unknown joins and a shared change in social activity could affect these scores. [Landman et al. methods](https://doi.org/10.1371/journal.pone.0227392)

The first invocation stopped at a fixture that selected the wrong cue. The next completed invocation selected zero cues because the reader expected full type names. The repair translates exact source abbreviations `tr` and `ph`; the hybrid `trph` stays outside the cue set. The abbreviations are corroborated by [Wu et al., §6.2](https://arxiv.org/html/2612.21430v1#S6.SS2), whose label scheme cites Landman et al. The first decoded invocation stopped in the support calculation on a stratum containing one cue label. The fix treats the missing type as zero observations. Both fixes were committed before the first substantive score and the forecast and decision rules stayed as planned.

From the repository root, with NumPy and SciPy installed:

```sh
python -I -B experiments/recheck-marmoset-trill-choice/check.py
```

The score was run with NumPy 1.26.4 and SciPy 1.16.2. It prints all fold gains, coverage by cue and duration, and the exact verdict. To save and independently recount case evidence, use a writable directory outside the repository in place of PRIVATE. The second script independently scans original rows for all 10,393 decisions, all 8,212 outcome links and all 7,876 supported cases. It reassembles the three scores from the exported model probabilities and checks for duplicated reply credit. Fixtures test the cutoff, overlap, response choice with constant initiation and initiation with constant response choice.

```sh
python -I -B experiments/recheck-marmoset-trill-choice/check.py --cases PRIVATE/cases.tsv
python -I -B experiments/recheck-marmoset-trill-choice/recount.py PRIVATE/cases.tsv
```

The comparison uses vocal starts and call labels in one captive collection. It does not resolve which calls B heard or whether hearing A caused B to choose a call. [#2627](https://github.com/DenisSergeevitch/whales2human/pull/2627), [#3566](https://github.com/DenisSergeevitch/whales2human/pull/3566) and [#2843](https://github.com/DenisSergeevitch/whales2human/pull/2843) ask different questions on these same animals and are not independent replicas.
