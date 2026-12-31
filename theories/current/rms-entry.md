# Dropping older noise helped more when the RMS gap first crossed 0.475

T-2648 · @ivanbaluta · [#5290](https://github.com/DenisSergeevitch/whales2human/pull/5290) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/f43f1841e58835a66c3e432345bb6a5742c6a70a/experiments/noise-borrow/entry-plan.md) · [Code fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/0728b79b0b665b59fb29d5f30b2c097ec36fd37a/experiments/noise-borrow/entry.py) · [Counts, quartiles and omissions](../../experiments/noise-borrow/entry.txt)

**At a shift of 0.50, using only the latest 10 seconds reduced root mean squared error (RMSE) by 0.666% among newly eligible histories.** The reduction exceeded that for histories passing at both shifts. We could not determine which weight was better in that second group.

## What changed from the previous test?

[In #5250](../../theories/current/shared-histories.md) the comparison between two noise shifts depended on which histories passed the filters. Within the larger shift, histories newly above the RMS threshold appeared to benefit from dropping the older mean. A recount matched the checksum and found an RMSE benefit of 0.00050536 on 84,508 new qualifiers and a cost of 0.00015932 on 55,984 histories passing both times. We chose these groups after seeing that breakdown. Those earlier IDs informed planning only.

Here both groups were scored at **the same imposed shift of 0.50**. The 0.45 view served only to determine which group each history belonged to. We required both a benefit for the new qualifiers and a larger benefit than for the common histories. A difference in the significance of two group estimates would not establish that second condition.

## How the groups were defined

Generate 16,777,216 independent Gaussian noise histories (IDs 47679552-64456767). Each has three axes sampled at 12.5 Hz with lag-one correlation 0.5. Apply shifts of 0.45 and 0.50 to the same original 30 seconds using one random sign and direction. Each history keeps its last 10 seconds and the same four fresh seconds for comparing the two weights.

Before those four seconds begin, take the three-axis mean A of the first 30 seconds and B of the most recent 10. Divide the root mean square (RMS) of A minus B across axes by the pooled within-segment standard deviation to get [the gap](../../experiments/noise-borrow/rms.py). For the angle, form A minus B using the first halves and again using the second halves. Only [this angle calculation](../../experiments/noise-borrow/common.py) omits each segment's middle sample. Use the unrounded measurements.

| Selection | Retained | Removed at this step |
| --- | ---: | ---: |
| New histories | 16,777,216 | 0 |
| Angle over 60 degrees at 0.50 | 756,731 | 16,020,485 |
| Also gap at least 0.475 at 0.50 | 140,206 | 616,525 |
| Also angle over 60 degrees at 0.45 | 140,206 | 0 |

Of the 140,206 retained histories, **entrants** had a gap below 0.475 at the smaller shift. **Common histories** had a gap of at least 0.475 at both shifts. This is a comparison of two simulated versions of one history. The word "first" refers to increasing the imposed shift from 0.45 to 0.50, with no passage of time.

At 0.50, subtract B alone or 0.24691 A + 0.75309 B from the same four seconds. [Estimate lag-one correlation](../../experiments/noise-borrow/borrow.py) from adjacent values. Score both estimates against 0.5. Take the square root after averaging squared error over all IDs in a group. No other exclusions, training or changes after scoring.

## Does dropping help more?

D is RMSE with 24.691% weight on the older segment minus RMSE with zero. Positive favors dropping.

| Group | Histories | RMSE zero | RMSE fixed | Zero wins / ties / losses |
| --- | ---: | ---: | ---: | ---: |
| Entrants | 84,420 | 0.0718626085 | 0.0723440817 | 43,998 / 0 / 40,422 |
| Common | 55,786 | 0.0718651225 | 0.0719374462 | 28,182 / 0 / 27,604 |

Resample whole IDs with replacement 24,000 times, separately within each group. Retain both estimates per ID and the original group sizes. Recompute the two differences of roots and subtract the common estimate from the entrant estimate within every draw. The two-sided 98.33% intervals use quantiles 1/120 and 119/120, targeting 95% simultaneous coverage by Bonferroni.

| Planned contrast | Estimate | Adjusted interval |
| --- | ---: | ---: |
| Entrant D | +0.00048147 | [+0.00032763, +0.00063023] |
| Common D | +0.00007232 | [-0.00013133, +0.00027612] |
| Entrant D minus common D | +0.00040915 | [+0.00015369, +0.00066155] |

Both required lower limits exceeded zero. The benefit for entrants replicated. The common group estimate changed sign from the earlier exploratory result. Its interval allows both benefit and harm. These data support a larger benefit for entrants without establishing that the benefit is exclusive to them.

## Counterexamples and sensitivity

| Group | Largest squared error saving with zero | Largest cost with zero |
| --- | --- | --- |
| Entrants | 0.02933893 on ID 56287037 | 0.04135846 on ID 53904975 |
| Common | 0.03424602 on ID 50906622 | 0.02937799 on ID 47869049 |

For example, ID 53904975 crossed from a gap of 0.44894 to 0.49728. Dropping older noise moved the estimate from 0.27137 to 0.19401, further from 0.5. On ID 56287037 it moved from 0.20153 to 0.25557, closer to the target.

Omitting each ID once left entrant D between 0.00047911 and 0.00048491, common D between 0.00006807 and 0.00007600 and their difference between 0.00040548 and 0.00041341. ID 53904975 had the largest influence on entrant D. ID 50906622 had the largest influence on both other contrasts. The positive point estimates survived all individual omissions.

## Could the current gap explain the difference?

The gap at 0.50 differed sharply between groups even though the imposed magnitude was identical.

| Gap at 0.50 | Lower quartile | Median | Upper quartile |
| --- | ---: | ---: | ---: |
| Entrants | 0.48445 | 0.49521 | 0.50752 |
| Common | 0.53553 | 0.55243 | 0.57815 |

The middle halves of the distributions do not overlap. Proximity to the cutoff could account for the contrast. This experiment cannot isolate a causal effect of crossing. The alternative version at 0.45 would be unavailable on a real recording. No whale recordings, [click matching](../../discoveries/click-imprint.md), caller assignments or listener outcomes entered the test.

Next, compare the two groups on fresh histories at closely matched current gaps. Check how many comparable histories exist before scoring. A rule based only on the current gap should then be tested against both constant weights.

## Replay

From the repository root use Python 3.12.10 and NumPy 2.2.6. No recordings, extra inputs or pending PRs are needed. Use a new filename in an existing directory or omit `--records eligible.txt` for just the summary. The simulation uses four workers.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_entry.py
python3 -I experiments/noise-borrow/entry.py --records eligible.txt
python3 -I -c "from pathlib import Path; import hashlib; print(hashlib.sha256(Path('eligible.txt').read_bytes()).hexdigest())"
```

Expect four fixture tests, an 18-line summary ending in `Larger_benefit_for_entrants supported` and a header plus 140,206 pairs. The records file uses UTF-8 and LF endings. Its SHA-256 is `539c7900f0bbb2a8e6110a1a5f91585cfa917ea89f4e052d48e881626167cbbe`. Use the entrant flag for grouping. The script scores at full precision before printing measurements to twelve decimals.

A separate implementation used SciPy 1.15.3 filtering, within-segment variances and correlation from adjacent differences. The selected IDs, signs and groups matched exactly. All summary values agreed at printed precision. Independent measurements matched the saved rows within 5.1e-13. Recalculating from those rounded rows matched all 24,000 independent bootstrap draws and 140,206 omissions within 1.2e-14. This checks the calculation on the same random inputs. [Sources and reuse](../../SOURCES.md).
