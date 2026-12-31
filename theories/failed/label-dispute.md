# T-674 · Does another start flag disagreement between two coda classifiers?

[#674](https://github.com/DenisSergeevitch/whales2human/pull/674) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Plan 76a4548](https://github.com/weals-theater/whales2human/blob/76a4548fd4fb0d7426da87dc1232bea883ecc04c/experiments/label-dispute-plan.md) · [Replay](../../experiments/README.md#coda-label-disagreement)

**Retire the prediction of more disagreements.** Of 132 wearer codas with a second role starting during their opening, two had opposite labels. Of 591 without a marked start, 37 did. Including this cue cut date-mean Brier loss by only 1.05%, **in the opposite direction** to the prediction. The cue had a negative coefficient in every training fold. Selection on having two definite labels may explain this result.

## What is selected

The [field definitions](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/README.9t6qu.md) describe a human category for the entire coda. The automated method assigns a definite category only for uniform click classifications. Thus a mixed automated sequence loses eligibility. The two assessments use the same recordings and cannot serve as independent truth labels. [#323](https://github.com/DenisSergeevitch/whales2human/pull/323) audits missing labels, [#565](https://github.com/DenisSergeevitch/whales2human/pull/565) and [#639](https://github.com/DenisSergeevitch/whales2human/pull/639) assess switches. Here both methods classify **one** coda.

We screened 1,078 wearer B rows on one tag per date from [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment). Disputed wearer credits removed 53 rows (another tag that day with the same count and every interval within 2 ms). We linked the remaining rows by coda number to [Beguš et al. S58B](../../SOURCES.md#s58b-spectral-labels). The cue is any nonwearer start strictly after click 1 through click 3 inclusive. These are local retrospective assignments. No onset in the table cannot establish silence. No independent path or travel correction verifies who heard what.

| Another start | Eligible before label check | Missing or ambiguous label | Missing sensor history | Scored disagreements |
| --- | ---: | ---: | ---: | ---: |
| Yes | 203 | 71 (35.0%) | 0 | 2 / 132 |
| No | 822 | 226 (27.5%) | 5 | 37 / 591 |

A higher fraction went unclassified with the cue. We cannot tell which of the omitted rows would have shown disagreement under a forced choice. An overlap effect could be concentrated there.

## Frozen comparison

At click 3 we know both opening gaps, counts of wearer and nonwearer starts during the 5 s before onset and mean pressure-derived depth and pitch over ten prior 10 Hz samples from [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture). For the last two, end the slice just before the sample at floor(10 × onset). Apply the [planned sensor trims](../../experiments/label-dispute-plan.md). No labels enter these features. We added the binary cue to a linear ridge model, using training-only weighted standardization, penalty 10, an unpenalized intercept and predictions clipped to [0,1]. Weights give each training date equal influence and sum to the number of training rows. The score averages squared probability errors within each held-out date, then across dates.

| Held-out tag | Rows | Cue present | Opposite labels | History | With cue |
| --- | ---: | ---: | ---: | ---: | ---: |
| 061b | 327 | 70 | 12 | .036495 | .035615 |
| 078a | 61 | 8 | 12 | .171943 | .166937 |
| 085a | 148 | 30 | 9 | .057142 | .056716 |
| 090a | 115 | 17 | 1 | .027521 | .034317 |
| 091a | 29 | 2 | 5 | .155969 | .152539 |
| 097a | 13 | 0 | 0 | .000058 | .000184 |
| 100a | 5 | 1 | 0 | .010317 | .007985 |
| 106a | 18 | 3 | 0 | .001697 | .001529 |
| 115b | 7 | 1 | 0 | .003878 | .004320 |

Nine dates qualified, eight had both exposures and five had disagreements. On the two exposed disagreements (S19A data rows 213 and 1655, header excluded), adding the cue reduced predicted risk from 11.21% to 3.76% and from 11.41% to 4.00%, increasing both errors. Mean standardized coefficient was −0.03139. Omitting one date score at a time gave gains from −0.000016 to +0.001459. For 9,999 rotations of the cue within dates, the central 95% of gains was [−0.000422, +0.000460]. The observed gain of +0.000542 had a one-sided rank of 0.0119, above the batch threshold 0.05/15. It also missed the 2% improvement requirement.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):* with the [drifting posture put right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides) every omission leaves a gain, +.000003 to +.001475. The cue stays retired: it saves 1.09% where 2% are asked.

| Challenge | N | History | With cue | Mean coefficient |
| --- | ---: | ---: | ---: | ---: |
| Exposure 2 s earlier | 723 | .051669 | .051856 | −.00855 |
| Exclude nonwearer marks within 10 ms | 655 | .057865 | .057115 | −.03419 |
| Full length indicators, retrospective | 723 | .052451 | .051939 | −.03050 |
| Exact REC, onset and role in [S01](../../SOURCES.md#s01-dominica-dialogues) | 545 | .051379 | .050865 | −.03056 |
| Starts ≥5 s apart | 477 | .055797 | .055190 | −.03576 |

Sharma et al. S01 overlaps these dates. No check supplies a fresh encounter or demonstrates a protective effect. Codex wrote a second implementation deriving automated labels directly from the per-click strings, checking exposure and all outcomes from the selected rows and solving the two regressions by augmented least squares from printed features. All 723 predictions per model agreed to 2 × 10⁻¹⁵. This checks arithmetic conditional on selection. No criterion changed after scoring.

**Next test.** Ask blind raters to classify the same localized recordings including uncertain and mixed cases on new dates.
