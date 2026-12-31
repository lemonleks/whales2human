# T-341 · Does an accelerating opening predict another whale following a turn?

[#341](https://github.com/DenisSergeevitch/whales2human/pull/341) · @ildarshidullin-png with OpenAI Codex · exploratory

**Inconclusive.** Seven openings met the [frozen rule](../../experiments/paired-turn-cue/plan.md). At click three, the caller A was already turning and the
other tag B had a stable heading. None had a second gap at least 10%
shorter than the first. Over the next five seconds, one B turned with
A, one turned against A and five finished within 5° of their starting
heading. This cannot estimate an acceleration effect.

The [plan](../../experiments/paired-turn-cue/plan.md) was set locally before scoring.
The [public copy](https://github.com/ildarshidullin-png/whales2human/commit/4a32003c1f40168d601b7bd2aad28599a94ed3d9) follows the local analysis. All encounters were reused.

The [earlier paired descent test](paired-descent.md) found a related
problem separating an ongoing dive from a newly initiated one.
[#309](https://github.com/DenisSergeevitch/whales2human/pull/309)
compared movement magnitudes using signed turns and
[#329](https://github.com/DenisSergeevitch/whales2human/pull/329)
asks about turning after a five-click rhythm. Here we forecast
the direction of a turn by a previously steady B using two
intervals. OpenAI Codex wrote the analysis and a separate recount.
These are the same deployments used in
[#14](https://github.com/DenisSergeevitch/whales2human/pull/14),
[#90](https://github.com/DenisSergeevitch/whales2human/pull/90)
and [#103](https://github.com/DenisSergeevitch/whales2human/pull/103).

## Where the contrast disappeared

Of the seven S01 development dates, three yielded clock anchors.
As in [paired descent](../../experiments/paired_descent.py), we used the unique
modal rounded onset difference in seconds supported by at least five
matches on four gaps. The table gives second tag minus first. Both
views of an opening stay together when withholding a date.

| Date | Tags | Offset | Five-click links | Directed three-click links | Accelerated | Strict |
|---|---|---:|---:|---:|---:|---:|
| 2014-04-29 | 119a, b | −1870 | 74 | 27 | 1 | 1 |
| 2015-03-19 | 078a, c | −2467 | 11 | 4 | 2 | 0 |
| 2015-03-31 | 090a, b | −1450 | 188 | 81 | 8 | 6 |

The five-click screen reproduced 97 directed links from 273. Requiring
only two matched gaps (<2 ms error each) in the calibrated bins yielded
298 one-to-one pairs. Both tags credited their wearer on 45, neither
on 129, and another mark came within 2 ms of a prefix click on 12
more. All 112 remaining pairs (224 views, 336 paired arrival times)
agreed on acceleration. Both S19A focal flags agreed with S01 roles
on unique prefix matches. This verifies consistency of labels derived
from the same recordings. It cannot establish the exact source, remove
every echo or show that the wearer heard the sound.

| Strict screen in order | Accelerated | Other |
|---|---:|---:|
| Directed | 11 | 101 |
| Lost to missing data or recording limit | 0 | 0 |
| Lost to pitch above 60° in magnitude | 5 | 39 |
| Lost to prior motion criteria | 6 | 54 |
| Lost to overlapping five-second forecasts on B | 0 | 1 |
| Kept | **0** | **7** |

We required A to turn ≥5° in two seconds with ≥1° in each second
in that sign. B's heading range had to stay ≤3° throughout the prior
two seconds and the opening. The table reports S01 row numbers
(header = 1) and changes in trailing five-sample means of unwrapped
heading, in degrees. B's change uses the five-second endpoint.
A sign refers to the tag coordinate convention.

| A → B | A prior change | B prior range | B change | Outcome |
|---|---:|---:|---:|---|
| 2065 → 2351 | −7.30 | 1.46 | −10.14 | with |
| 2153 → 2438 | −5.59 | 1.23 | +0.54 | neutral |
| 2155 → 2440 | −5.34 | 1.78 | +5.17 | against |
| 2157 → 2442 | −8.24 | 1.69 | +3.29 | neutral |
| 2166 → 2451 | +6.21 | 2.41 | +0.55 | neutral |
| 2211 → 2499 | +7.79 | 1.85 | −3.09 | neutral |
| 3525 → 3430 | −9.17 | 2.15 | −2.98 | neutral |

The first six are 090a → 090b and the last is 119b → 119a.
A [separate calculation](../../experiments/paired-turn-cue/check.py) at the listed clock offsets rebuilt the
matches from CSV and integrated signed circular differences in short
raw windows. It recovered the same seven row pairs, signs, outcomes,
11 original accelerations and both broad accelerated examples.

## Forecasts and attempts to break the result

The [plan](../../experiments/paired-turn-cue/plan.md) fixes the movement and context baseline. Train
only on other dates using all eligible movements, including turns in
progress. The five nearest neighbours give a smoothed probability of
B following. The cue multiplies those odds by 1.5 on accelerated
openings. The controls apply the multiplier always or after moving
the cue one case forward cyclically within date. Brier loss averages
within date then across scorable dates. Lower is better.

| Test | Cases | Accelerated | Prior | Cue | Always | Shifted |
|---|---:|---:|---:|---:|---:|---:|
| Strict | 7 | 0 | .210884 | .210884 | .289472 | .210884 |
| Strict, #14 subset | 6 | 0 | .216327 | .216327 | .291312 | .216327 |
| Broad | 20 | 2 | .181519 | .181331 | .249586 | .185813 |
| Broad, #14 subset | 18 | 2 | .180926 | .180709 | .251429 | .185880 |
| All movements | 46 | 2 | .173696 | .173602 | .207679 | .173023 |

Strict prior and cue both gave 2/7 for row 2065 and 3/7 elsewhere.
Their losses were .238095 on 090 and .183673 on 119. Omitting 078
from training left .282313 for both. Omitting either 090 or 119 left
fewer than five training cases for the surviving strict date. With
only two scorable dates and an empty arm, no cluster interval for the
contrast is defensible. The strict test missed both the ten-case
minimum and the requirement for both arms on two dates.

The planned broad screen required ≥2° on A with consistent sign and
≤6° range on B. It lost 44 to pitch, 45 to prior motion and three to
overlap. Both accelerated cases were 090a → 090b. B followed at
2156 → 2441 and stayed neutral at 2077 → 2363. Other openings produced
three followers, four opposite and eleven neutral. The .000188 gain
rests entirely on 090. Prior → cue losses were .081633 → .081633 on
078 (1 case), .243537 → .242972 on 090 (15) and .219388 → .219388
on 119 (4). Dropping 078 gave .262415 → .262133. Dropping 090 or 119
left only 078 scorable, with ties at .183673 or .081633 respectively.
Allowing all movements including those already underway gave a better
score to the shifted control than the real cue.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
the gain of .000188 is a loss of .00105. Without 078 it is a loss too,
.239158 to .240737. The result stays inconclusive.

Moving both tag windows one second earlier or later left three strict
cases in either direction. Prior → cue losses were .183673 → .193469
and .311224 → .311224 respectively. The broad results reversed sign
in both checks (.127551 → .137347 and .295300 → .313100). A further
post hoc check shifting B alone by −1 or +1 s left six or three strict
cases with no accelerated opening. These stress tests change who
qualifies. Later windows use information after click three and cannot
serve as forecasts at that time.

The clock calibration and source labels are retrospective. Device-local
arrival times avoid assuming zero travel time, but the sound path and
relative timing remain uncertain. The pitch check also conditions on
B's follow-up. A small prior heading range does not exclude gradual
drift, shared travel or tag motion. Heading at five seconds cannot
resolve a turn followed by a return. A useful next test needs new
simultaneously tagged encounters with calibrated clocks and both
opening types during stable-B turns on multiple dates. Keep the
original rule fixed.

## Replay

From the repository root, set `D` to an external input directory.
Use [Sharma et al. 2024, S01](../../SOURCES.md#s01-dominica-dialogues)
for timing and roles, [Assayag et al. 2026, S19A](../../SOURCES.md#s19a-retagged-deployment)
for focal flags and [Jacobs et al. 2024, S06 v2](../../SOURCES.md#s06-depth-and-posture)
for 10 Hz posture and pressure. Put the six `prh10.mat` files for the
tag pairs above directly in `S06/`. Checksums are enforced from
[inputs.sha256](../../experiments/inputs.sha256) and the S19A digest in
[turn.py](../../experiments/paired-turn-cue/turn.py). S06 is CC BY 4.0. Separate dataset terms for
the two CSVs are unclear. No source files are included.

```sh
python3 -I experiments/paired-turn-cue/turn.py \
  "$D/S01/sperm-whale-dialogues.csv" \
  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06" --details
```

For the independent turn check, use the same three paths with
`experiments/paired-turn-cue/check.py` and omit `--details`.

Tested with Python 3.14.7, NumPy 2.5.3 and SciPy 1.18.1.
Detail rows give day, A and B CSV rows, A sign, acceleration flag,
outcome (with = 1, neutral = 0, against = −1) and both probabilities.
