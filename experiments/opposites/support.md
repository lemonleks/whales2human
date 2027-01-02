# T-5520 · Which dates contribute?

2 January 2027 (JST) · @gulldan with OpenAI Codex · [Review](https://github.com/DenisSergeevitch/whales2human/pull/5520#discussion_r5117454620) · [Correction plan](review.md) · [Result](../../theories/failed/opposites.md)

The [day table](support.txt) gives the original selections for pairs 1, 2, 4 and 5. [Pair 3](pressure.md) and [pair 6](runs.md) have their own tables covering both the original and corrected inputs. The daily estimates describe support. The [program](score.py) pools rows before scoring each whole-day resample, so averaging daily estimates will generally give a different result.

## Dominica

For pairs 1–4 the [first block of the pressure table](pressure.txt#L1-L17) traces the same [S19A](../../SOURCES.md#s19a-retagged-deployment) role assignments by year and day of year. Start with 3,933 rows. Remove 59 after tag detachment, 2,319 other-whale rows, 157 without an assigned role and 102 with conflicting wearer assignments to get 1,296 wearer rows. The other and unknown rows remain available for the overlap screens. All wearer rows have a depth sample at the start. [S06](../../SOURCES.md#s06-depth-and-posture) filenames give the year and day used to label the dates. Each day number identifies just one date in this subset.

1. **Next listed start.** Of 1,296 wearer rows, 70 fail the 10 s depth check. Keep 1,226 including 21 last entries with an infinite gap in the frozen calculation. The columns `risk2` and `risk6` count gaps reaching 2 and 6 seconds. The corresponding starts in [2,4) and [6,10) are 306/1,219 and 89/278. On three dates no late start is listed. The log ratio is then minus infinity, shown as `undefined_rate`. The [original sign summary](after.txt) counted these as negative. Seven negative and four positive estimates are finite.
2. **Listed returns after overlap.** Apply the [plan](plan.md) in the program's order. The first failed check is an unknown role in the surrounding window (0), insufficient depth coverage (73), another entry already underway (295), possible double counting of the same clicks (8) or neither comparison group (516). Of 404 retained rows, 256/287 overlaps and 102/117 clean comparisons have another listed wearer start in the next 10 s. A blank interval does not establish silence.
3. **Pressure.** [Counts, exclusions and within-tag slopes](pressure.txt) include all three readings of the annotations. The zero on day 2016-115 is a measured zero.
4. **Dive.** Of 183 transitions from ≤30 to >30 m on tags in the call table, one lacks a return, 37 completed excursions stay below the required maximum depth of 300 m and 141 have no listed wearer start in the preceding five minutes. Four qualify, below the 15 dives and six dates required. No rank estimate is claimed.

### Where pair 2 has both groups

`strata_O/C` gives counts of overlaps and clean comparisons for 0, 1, 2 and ≥3 previous wearer starts in 20 s, in that order. Keep strata with both groups and weight their differences by their overlap counts. All four strata have both groups in the pooled data (`pooled_used`, 404). When each date stands alone only 359 rows have this support (`day_used`). The difference is a fraction.

The [original summary](after.txt) said five days had no value. **Two had an exact zero** (29 April 2014 and 12 April 2016). **Three lacked a shared stratum** (7 April 2015, 24 April and 12 May 2016). Of the remaining nine dates, seven give a negative and two a positive contrast. The largest date, 2 March 2015, supplies 143 rows. Removing it gives +3.6 percentage points against +1.8 pooled. Within-date support is a diagnostic. It does not change the original pooled weights.

## Gulf arrays

For pair 5, [T-2560](../../discoveries/pace-of-the-hour.md) supplies 3,308 candidate pairs. Date each by its first common reading in UTC, even for excluded pairs when possible. No pair fails the 300 s threshold, 735 fail the angle threshold and 39 more lack a common reading. The 46 undated pairs include seven already excluded by angle. Of 2,534 eligible pairs, 227 fail the repeats check and a further 55 fail the twin check. That leaves 2,252 pairs on 33 dates. As in the frozen code, a missing twin value does not exceed 0.25.

`all` and `screened` count pairs. For each version, `now` and `shift` count moments with absolute log-interval difference below 0.05 at zero and at the four pooled displacements. `diff` subtracts the shifted share below 0.005 from the simultaneous share. A zero denominator precludes that daily estimate. On 2 August 2018 one screened pair remains but has no shifted denominator. The other 32 contributing dates split 16 positive and 16 negative.

## Replay

Use Bash, GNU sha256sum and uv on Linux. Point `INPUTS` at existing copies in the [manifest layout](inputs.sha256), including both depth directories. From the repository root run

```sh
bash experiments/opposites/replay.sh "$INPUTS"
```

[The replay](replay.sh) checks the 52 local files, the original combined depth hash and the [eight Gulf tables](pace.sha256). It uses the versions in the [plan](plan.md#commands). It compares the numeric output from line 8 of [results.txt](results.txt), [after.txt](after.txt) and all three audit tables byte for byte. The synthetic clock example in the original self-test can warn about log zero when an entire risk set starts within one span. Expect the test to pass, then `Frozen scores and descriptive checks match`, `support matches`, `pressure matches` and `runs matches`. No source recordings or external notebooks are needed.
