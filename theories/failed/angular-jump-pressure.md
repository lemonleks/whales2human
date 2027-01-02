# T-2042 · Short angular jumps near calls and record edges

**Repairing flagged pressure excursions removes the apparent joint record-edge signal. The call comparison remains inconclusive.** Across the 20 primary 10 Hz profiles, the 55 joint outliers within five seconds of the original record edges fell to zero after pressure repair, while the 607 angular outliers remained. With both pressure repair and a cut at estimated tag release, joint outliers occurred in **22/2,648 call windows versus 4/10,592 matched control windows**. The date-balanced contrast was **+0.00648**, positive on six of 11 dates, below the frozen eight-date requirement. The [post-review audit](#pressure-faults-and-estimated-tag-release) uses the same recordings.

**The original result on the unmodified release.** In the primary within-tag comparison, the date-balanced excess of one-second windows containing a joint angular and pressure outlier was **+0.01074** at annotated S19A starts versus four matched non-call moments. It remained positive when any one date was left out and at all four fixed timing shifts. The joint contrast was **positive on seven dates, negative on none and zero on four**. On those four dates neither calls nor controls had any joint outlier. The plan requires positive contrasts on at least eight of all 11 dates. It does not discard empty dates.

Before repairing pressure, the descriptive edge inventory of 20 primary 10 Hz profiles found that the first or last five seconds had **607 angular outliers in 2,040 bins (29.75%)** and **55 joint angular/pressure outliers (2.70%)**. From 5 to 60 seconds inside the record, the angular rate was **5,298/22,000 (24.08%)** and there were no joint outliers. More than 60 seconds from either edge, angular outliers were **649,676/7,053,004 (9.21%)**, with **1,368 joint outliers (0.0194%)**. The edge angular rate exceeded the far-interior rate in 17 of 20 profiles. Joint edge outliers occurred in 13 profiles across 10 of 12 calendar dates represented by the profiles. The full-file interior includes time after estimated tag release. Cutting at release and recomputing the angular cutoff gave **106,118/5,608,618 (1.89%)** more than 60 seconds inside the trimmed files and **449/2,040 (22.0%)** within five seconds of the new edges. We independently reproduced both sets of counts from the pinned MAT profiles after the [owner review](https://github.com/DenisSergeevitch/whales2human/pull/2042#pullrequestreview-6489064644). The percentages are descriptive because neighboring bins are dependent.

## Call comparison

Each event is one S19A call start mapped to its own S06 tag clock. The response is whether the following ten 10 Hz intervals contain a shortest-arc ZYX orientation step and an absolute pressure step above that profile's `median + 6 × 1.4826 × MAD` cutoff, in the same or adjacent bin. Controls are four earlier within-tag moments selected by the plan's fixed state distance. Events and tags are averaged within date; dates receive equal weight. The data are previously studied Dominica recordings.

| Date | Events | Joint at calls | Joint at four controls | Date contrast |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 141 | 0/141 | 0/564 | .00000 |
| 2014-04-24 | 51 | 0/51 | 0/204 | .00000 |
| 2014-04-29 | 187 | 3/187 | 0/748 | +.01613 |
| 2015-03-02 | 707 | 2/707 | 1/2828 | +.00248 |
| 2015-03-19 | 195 | 0/195 | 0/780 | .00000 |
| 2015-03-26 | 314 | 1/314 | 0/1256 | +.00318 |
| 2015-03-31 | 555 | 8/555 | 0/2220 | +.01418 |
| 2015-04-01 | 224 | 2/224 | 0/896 | +.00893 |
| 2015-04-07 | 41 | 1/41 | 0/164 | +.02439 |
| 2015-04-10 | 165 | 8/165 | 4/660 | +.04886 |
| 2016-04-12 | 122 | 0/122 | 0/488 | .00000 |

Overall, joint windows occurred **25/2,702 (0.925%)** at calls and **5/10,808 (0.046%)** at controls. Windows with an angular outlier were **379/2,702 (14.0%)** versus **293/10,808 (2.71%)**; windows with a pressure outlier were **88/2,702 (3.26%)** versus **176/10,808 (1.63%)**. The date-balanced joint difference was +0.01074; leave-one-date values ranged from +0.00693 to +0.01182. Shifting the same pairs by −0.5, −0.1, +0.1 and +0.5 seconds gave +0.01291, +0.01076, +0.01066 and +0.00590. Removing the three tags with a known first-axis sign error gave +0.00928. Angular and pressure counts include joint windows. For the angular indicator alone, ten dates had a positive contrast, none had a negative contrast and one had no angular outlier in either arm.

The main comparison scored 2,702 starts on 19 tags and 11 dates. `sw16_133aprh10.mat` was excluded for its known clock issue; the only 12.5 Hz file, `sw16_134aprh13.mat`, was descriptive-only. On 115b, 2 of 45 rows were too close to a file edge and the other 43 lacked four eligible controls. No scored start was dropped for nonfinite target or history samples. S19A's numeric and Hebrew date spellings were normalized before grouping.

## Pressure faults and estimated tag release

The [review by @sergey-nechaev with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/2042#issuecomment-8009398462) suggested two changes. This post hoc check reimplements the pressure-fault convention from [#1927 as used in #2032](https://github.com/DenisSergeevitch/whales2human/pull/2032) at [its reviewed commit](https://github.com/sergey-nechaev/whales2human/tree/795b46f4df1a58a8bcdb31f2f60500745b2961d5). It uses the same pinned inputs and independently implements the method. The original scripts and frozen plan remain intact.

Flag nonfinite depths, values outside −5 to 2,000 m, values more than 5 m from a reflected five-second running median, and all samples in a one-second interval when its two endpoints differ by more than 10 m. For fault detection only, replace nonfinite depths with zero before the median and endpoint calculations. Use an odd window of 51 samples at 10 Hz. Group flagged samples when successive flags are less than ten seconds apart. Widen each group by one second on each side. Replace the union of those ranges with a straight line between the nearest unflagged pressure samples, using the nearest available value if a fault reaches the first or last sample. Apply repair to the full pressure trace before any release cut. The angular samples are left as released.

For the release sensitivity, truncate every channel before the sample at `off_whale_s × fs` using the [T-1632 wear estimates](../../experiments/behaviour-labels/deployments.csv) credited in [S1821W](../../SOURCES.md#s1821w-wear-estimates). The same 60 s buffer is measured from the resulting record end. Recompute angular and pressure thresholds on the available interior, rematch controls, and preserve the original within-tag and date weighting. The release estimates come from posture and inspection. Cutting at the estimated end does not certify attachment throughout the retained interval.

| Variant | Call starts | Joint at calls | Joint at controls | Angular outliers at calls / controls | Date contrast | Positive dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 2,702 | 25/2,702 | 5/10,808 | 379 / 293 | +.01074 | 7/11 |
| Pressure repair | 2,702 | 23/2,702 | 5/10,808 | 379 / 293 | +.00976 | 7/11 |
| Estimated release end | 2,648 | 24/2,648 | 4/10,592 | 530 / 533 | +.00746 | 6/11 |
| Both changes | 2,648 | 22/2,648 | 4/10,592 | 530 / 533 | +.00648 | 6/11 |

In `sw14_119b`, the pressure detector flagged the span from **1,021.2 to 1,021.3 s**. Repair removed the joint classification from two nearby calls at zero-based samples 10,209 and 10,214. It also changed one retained call’s matched control set. Cutting at estimated release removed **54 call starts**, all on `sw14_106a`. The remaining controls kept their original time locators under the cut alone, but the refit outlier thresholds changed their classifications. All four variants had zero negative date contrasts. The smallest leave-one-date-out contrast with both changes was +.00373.

In a post hoc check, we also removed samples before `on_whale_s × fs` using the same wear table. We applied the 60 s margin at both trimmed ends, refit cutoffs, and rematched controls on the original tag clock. This removed 33 additional starts, all on `sw14_106a`. The 2,615 remaining calls had **22 joint-positive windows versus 4 among 10,460 controls**, with the same date-balanced **+.00648** contrast and six positive dates. The newly defined edges contained three joint bins in 2,040 after pressure repair.

Within five seconds of the original file edges, the pressure repair changed **55/2,040 joint bins to 0/2,040**, while the angular count was **607/2,040** in both runs. With release trimming, the new boundaries had **66/2,040 joint bins** before repair and **0/2,040** after it. These counts show that the joint edge finding depends on the identified pressure excursions. The residual angular edge outliers and the call-time angular peak cannot decide whether the tag moved or processing shaped the trace.

## How close to the call? Post-review check, 23 December 2026

Following the [independent timing check](https://github.com/DenisSergeevitch/whales2human/pull/2042#issuecomment-7994520510), we kept the original 2,702 starts and moved just the one-second event window. We averaged the angular indicator within tag, then within date, then over dates. The percentages differ from the pooled event rate above because the weights differ.

| Window start relative to the call (s) | −3 | −2 | −1 | 0 | +1 | +2 | +3 | +4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Angular outlier | 4.62% | 2.48% | 9.85% | 12.91% | 3.78% | 2.69% | 7.63% | 9.29% |

On 10 of 11 dates the rate at zero exceeded the mean at −3, −2, +2 and +3 s. This local peak ties the angular signal to the annotated start within about one second. The rise farther away could reflect neighboring calls. We did not test that explanation.

Overlapping windows can count the same disturbance more than once. The 25 joint-positive call windows include 79 distinct tag-by-time bins. Joining windows that share a joint-positive bin, including transitive links, leaves 20 groups. The external check reports 21 separate outliers. A group of linked windows and a physical disturbance need not coincide. Neither count establishes independent events. The scorer reports these diagnostics under `post_review`.

### Acceleration also changes before the first listed click

We independently reproduced the [reviewer's correction](https://github.com/DenisSergeevitch/whales2human/pull/2042#issuecomment-7995365736) with the pinned inputs. This separate, post-score diagnostic measures the size of the change in acceleration between adjacent samples. It uses previously examined recordings and does not change the seven positive dates in the joint screen.

| Lag from annotated start (s) | −1.0 | −0.6 | −0.2 | 0 | +0.2 | +0.6 | +1.0 | +1.4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Relative to baseline, 1,350 starts on 19 tags | 1.06 | 1.22 | 1.43 | 1.55 | 1.62 | 1.52 | 1.37 | 1.24 |
| Excluding sw133a, 1,320 starts on 18 tags | 1.05 | 1.19 | 1.40 | 1.51 | 1.58 | 1.47 | 1.34 | 1.23 |

To reproduce the first row, follow the [timing program](https://github.com/sergey-nechaev/whales2human/blob/a54d982341909fde3a6028be99abe3321d4620ed/recounts/call-shake-timing.py) on the pinned `*prh10.mat` files. Count distinct S19A start/end pairs with at least two clicks, keeping tags with at least 15 such pairs. Require a gap of more than 3.2 s since every earlier listed call ended and over 40 samples of margin on each side. At each lag from `floor(10 × TsTo)`, take `log(‖A[i+1] − A[i]‖ + 10⁻⁶)` and subtract its mean from −3.0 to −1.6 s inclusive for that call. Average first within tag and then equally across tags, and exponentiate. The second row drops sw133a because of its known clock issue, as in the main screen. Both rows omit the separate `prh13` file.

## What this can and cannot establish

The rise before the first listed click persists without sw133a. With aligned clocks and no temporal spreading, vibration from the marked clicks alone cannot explain that earlier rise. Filtering, clock offsets, earlier unmarked clicks and real movement around calling remain possible. See [#1493](https://github.com/DenisSergeevitch/whales2human/pull/1493) and [#1671](https://github.com/DenisSergeevitch/whales2human/pull/1671) for related checks. Timing alone cannot identify the caller or distinguish among these mechanisms. In the frozen run the pooled pressure rate was 3.26% at calls versus 1.63% at controls. Both post hoc changes reduced the pressure counts to 39/2,648 and 44/10,592, respectively.

**Practical check.** For a turn analysis at 10 Hz, repeat the analysis after excluding windows that overlap roughly 0.8 s on either side of the annotated start. Report how the result changes. The interval is a sensitivity check and does not estimate the duration of interference.

There is no independent calibrated orientation or pressure reference and no raw sensor diagnostic stream. These processed S06 traces cannot establish absolute accuracy, calibration drift, or altered measurement precision. The 22 S06 profiles are reused, the S19A table's separate terms are unclear, and no raw rows or traces are included. S06 v2 is Jacobs et al. (2024), CC BY 4.0; S19A is Assayag et al.'s retagged Dominica table.

**Reproduce** from the repository root with CPython 3.11+, NumPy and SciPy. Place the pinned files outside the checkout as `DATA/S06/*.mat` and `DATA/S19A/retagged.csv`.

```sh
python3 -I experiments/angular_jump_pressure.py DATA
python3 -I experiments/angular_jump_pressure_check.py DATA
python3 -I experiments/angular_jump_pressure_sensitivity.py DATA
python3 -I experiments/angular_jump_pressure_sensitivity.py DATA --check
python3 -I experiments/angular_jump_pressure_sensitivity.py DATA --wear-start
python3 -I experiments/angular_jump_pressure_sensitivity.py DATA --check --wear-start
```

The first program verifies all input hashes and emits all matched event/control scores. The second uses an independent quaternion calculation and independently rebuilds the matched dates and contrasts. Both returned **2,702** matching events, the same control samples, all 11 date contrasts and the same +0.010742 primary score. The sensitivity program verifies the same input hashes plus the wear table hash. Its `--check` mode independently computes the reflected median, fault coverage, interpolation, orientation steps, matching and date aggregation. Expect four contrasts of +0.010742, +0.009764, +0.007461 and +0.006484, with 55, 0, 66 and 0 joint edge bins. The `release end` output gives angular counts of 449 edge and 106,118 far-interior bins. With `--wear-start`, both implementations also return `both wear bounds` with 2,615 calls, joint counts of 22 and 4, and contrast +0.006484.

Owner @SeiOkami with Codex · exploratory, reused dates · [plan](../../experiments/angular-jump-pressure-plan.md) · [T-2042](https://github.com/DenisSergeevitch/whales2human/pull/2042) · sources [S06](../../SOURCES.md#s06-depth-and-posture), [S19A](../../SOURCES.md#s19a-retagged-deployment).
