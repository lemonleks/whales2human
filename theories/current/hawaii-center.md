# T02 · One Hawaiian minute can give two different answers about the same sensors

**Inconclusive across dates.** In two July 16 minutes, the matching
peak on channel 3 was nearly simultaneous with channel 2 in 142 of
389 tests. The nominal spacing predicted 58 matches. Channel 5
followed the spacing prediction in **389 of 389**. On July 15
the 18 available tests all favored the listed spacing on channel 3.
Only one date met the 25-test minimum. In a second sample excluding
July 16, all 12 qualifying pulses on 24 further minutes fit the
nominal spacing. Neither a channel swap nor a device fault follows
from these counts.

**Found after the result:** in our three July 16 minutes phone 3 worked
only now and then. It mostly missed the pulse and carried a faint copy
of phone 2, which explains nearly all near-zero answers. @sergey-nechaev found
this in an [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/433#issuecomment-8025924475),
and [our own check](#found-after-the-result-faulty-front-phones) agrees.
The planned verdict stays inconclusive.

[Plan, detector and file list before testing](https://github.com/GusevV1987/whales2human/blob/9e50d23851acde01a1f35ea3c80ab15d27733fbe/experiments/hawaii-center-plan.md)
· [Replay](../../experiments/README.md#hawaii-arrival-check)
· [NOAA PIFSC and DCLDE, S08](../../SOURCES.md#s08-hawaiian-array)

## Why a timing forecast should care

The [Hawaii pace test](hawaii-pace.md) had no eligible July pairs
after its geometry checks. We asked whether the nominal arrangement
predicts where a matched impulse will arrive on two withheld sensors.
A near-zero peak could reflect a shared contaminant, a reflection,
overlapping transients or a different part of one pulse. It cannot
by itself confirm an extra direction. This check neither rescores
that earlier forecast nor attributes its exclusions to one cause.

Two clusters of three hydrophones were towed behind a ship. In the
first cluster a locally plane wave on a straight array should take
about as long to cross the second metre as the first. In the other
cluster we can predict arrival on the middle phone by interpolation.

[Our scorer](../../experiments/hawaii_center.py) used only phones
1, 2, 4 and 6 to pick qualifying transients and choose one per
quarter-second bin. It then looked for the strongest absolute
normalized match in a ±1.8 ms search on each withheld channel.
On 3 the near-zero and spacing windows are disjoint, both ±80 µs.
Nonmatches remain in the denominator. The average of each five
samples and the 3–20 kHz filter define a pressure feature. We
cannot assume it is the first arrival.

## The transfer

We used two pilot files to choose the rule, including an unsuccessful
order-swap guess described in the [first plan](../../experiments/hawaii-center-plan.md).
The other 20 files came to this test after the public draft.
Several reuse encounters from [earlier searches](pacific-arrival.md),
including the very same two July 16 minutes from the pace test.
Archive species labels describe encounters. No pulse here has a
verified caller, and the early and return groups require no whale label.

| Group and UTC date in 2017 | Files | Tests | 3 near zero | 3 spacing | 3 other | 3 unknown | 5 spacing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| July 14 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| July 15 | 3 | 18 | 0 | 18 | 0 | 0 | 18 |
| July 16 | 2 | 389 | 142 | 58 | 6 | 183 | 389 |
| Later, July 18 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| Later, July 19 | 1 | 62 | 0 | 57 | 0 | 5 | 60 |
| Later, July 23 | 1 | 5 | 0 | 5 | 0 | 0 | 5 |
| September 17–18 | 2 | 223 | 0 | 222 | 0 | 1 | 219 |
| October 25 and 28 | 2 | 219 | 0 | 219 | 0 | 0 | 218 |
| Early, July 11–13 | 3 | 2 | 0 | 2 | 0 | 0 | 1 |
| Return, August 27–28 | 2 | 12 | 1 | 0 | 0 | 11 | 12 |

Of 8,877 first-phone peaks in the primary July group, 7,942
lacked the other required matches, 67 failed geometry and 461
were additional candidates in occupied bins. On July 16 every
selected 1→2 delay had the same sign. The difference was
84/389 or **21.6 points**, short of the 30-point target even on
that date. The two minutes separately gave 85 vs 16 of 200 and
57 vs 42 of 189. The largest displaced-channel count there was
6/389. Deleting July 16 leaves no qualifying date. The later
arrangement also has just one qualifying date. Neither comparison
supports transfer. We do not count neighboring pulses as independent.

## What happened on the two dates outside the pilot?

The first scoring run ended at 01:36:32 UTC, before
[the review](https://github.com/DenisSergeevitch/whales2human/pull/433#pullrequestreview-6433894748)
at 01:48:48 on 21 December 2026. We preserved it and registered a
[second plan](https://github.com/GusevV1987/whales2human/blob/6808251d3c0781685b2590b32cfb0e41156d70e8/experiments/hawaii-center-next.md)
before acquiring **24 additional minutes**. July 16 cannot qualify.
The new comparison needs 25 anchors on **each** of July 14 and 15.
No other day or earlier minute can add support.

| Date | Files | Peaks | Unmatched | Geometry exclusions | Extra peaks in bins | Tests | 3 near zero | 3 spacing | 5 spacing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| July 14 | 12 | 2,697 | 2,692 | 4 | 0 | 1 | 0 | 1 | 1 |
| July 15 | 12 | 7,094 | 7,078 | 2 | 3 | 11 | 0 | 11 | 10 |

Both days fall short. None of the shifted channels matched either
window. We do not infer a change in the equipment from the 12 cases.

### Could the two channels share a signal even without a selected pulse?

We compared aligned samples from quiet 10 ms cells over 100 ms
from selected peaks with two 50 ms shifts and the other triplet.
The [control](../../experiments/hawaii_quiet.py) chooses quiet cells
on 1, 2, 4 and 6 in the 3–20 kHz band and uses the same cells on
both bands. These are lower-energy intervals, not certified silence.

All 24 files met quiet coverage. At 3–20 kHz the zero-lag warning
fired on **0/12** files on July 14 and **4/12** on July 15, short
of half on either date. The four flagged minutes had no qualifying
short-pulse anchors. At 22–45 kHz the counts were 0 and 3. We
cannot use a quiet-window result to clear the louder transients.

A second implementation matched all 12 pulse times, every file's
exclusions and the absolute correlations in all 24 files
to within 0.000001, including all warnings. Its first pass chose
quiet cells by raw pressure and found three primary warnings on
July 15. The registered rule selects cells in the first filtered
band. Using it recovered all four. The date-level call stayed
the same.

As a **retrospective** check on the original July 16 files, the
aligned 2–3 correlations at 3–20 kHz were .141 in the pilot,
then **.246 and .394**. The other triplet and the two shifts
were all below .01 in absolute value in those last two files.
Both would raise a file warning. We therefore withhold any claim
that simultaneous 2–3 peaks independently confirm an arrival.
Common pickup or crosstalk remains plausible, not established.
(A [later check](#found-after-the-result-faulty-front-phones) supports it.)
The July 16 files do not enter the second test.

<details>
<summary>All 24 additional files and both quiet checks</summary>

The file times are UTC in the [additional manifest](../../experiments/hawaii-center-next.tsv).
Cells are 10 ms each. Within each band we show absolute 2–3
correlation at zero lag followed by the largest absolute
control correlation. **Bold** marks the warning, based
on unrounded scores. See the replay for every individual control.

| July day and UTC start | Pulse tests | Quiet cells | 3–20 kHz | 22–45 kHz |
| --- | ---: | ---: | ---: | ---: |
| 14 · 16:37:09 | 0 | 1,585 | 0.001 / 0.003 | 0.003 / 0.002 |
| 14 · 16:42:09 | 0 | 1,766 | 0.005 / 0.005 | 0.003 / 0.001 |
| 14 · 16:47:09 | 0 | 1,453 | 0.003 / 0.002 | 0.003 / 0.002 |
| 14 · 16:53:09 | 0 | 1,807 | 0.003 / 0.002 | 0.004 / 0.006 |
| 14 · 16:58:09 | 0 | 1,782 | 0.000 / 0.003 | 0.002 / 0.008 |
| 14 · 17:04:09 | 0 | 1,672 | 0.001 / 0.003 | 0.001 / 0.003 |
| 14 · 17:11:09 | 0 | 1,858 | 0.005 / 0.002 | 0.003 / 0.012 |
| 14 · 17:17:09 | 1 | 1,708 | 0.007 / 0.002 | 0.002 / 0.006 |
| 14 · 17:22:09 | 0 | 1,993 | 0.009 / 0.003 | 0.001 / 0.000 |
| 14 · 17:28:09 | 0 | 1,705 | 0.003 / 0.008 | 0.006 / 0.008 |
| 14 · 17:33:09 | 0 | 1,483 | 0.000 / 0.003 | 0.001 / 0.000 |
| 14 · 17:38:09 | 0 | 1,584 | 0.005 / 0.004 | 0.009 / 0.004 |
| 15 · 02:25:39 | 8 | 2,016 | 0.021 / 0.006 | 0.005 / 0.004 |
| 15 · 02:36:39 | 1 | 1,772 | 0.020 / 0.008 | 0.001 / 0.003 |
| 15 · 02:48:39 | 0 | 1,212 | 0.018 / 0.011 | 0.005 / 0.006 |
| 15 · 02:59:39 | 0 | 1,540 | 0.017 / 0.003 | 0.004 / 0.005 |
| 15 · 15:44:45 | 2 | 2,063 | 0.002 / 0.002 | 0.000 / 0.006 |
| 15 · 15:54:45 | 0 | 1,602 | 0.006 / 0.004 | 0.003 / 0.011 |
| 15 · 16:08:45 | 0 | 1,796 | 0.005 / 0.010 | 0.003 / 0.002 |
| 15 · 18:44:22 | 0 | 1,342 | **0.266 / 0.009** | **0.269 / 0.109** |
| 15 · 22:11:50 | 0 | 1,179 | **0.761 / 0.007** | **0.771 / 0.002** |
| 15 · 22:21:50 | 0 | 1,271 | **0.397 / 0.025** | 0.101 / 0.003 |
| 15 · 22:34:50 | 0 | 1,045 | **0.349 / 0.007** | **0.291 / 0.006** |
| 15 · 22:45:50 | 0 | 2,267 | 0.010 / 0.008 | 0.002 / 0.001 |

</details>

### Scoring code correction

Before release, review found that the summary function would have
tested for the **opposite** direction on the additional sample
if both dates had supplied 25 anchors. It used the later-array
comparison for any group other than the first July group.
Coverage stopped the actual comparison before that branch.
We corrected it, tested both directions on synthetic dates with
enough anchors, and added native-rate window bounds. No score,
support count or decision changed. The two plans and original
detector are unchanged.

## Found after the result: faulty front phones

This section changes no plan, score or verdict. @sergey-nechaev
[recounted this page](https://github.com/DenisSergeevitch/whales2human/pull/433#issuecomment-8025924475)
from all 46 recordings ([S08](../../SOURCES.md#s08-hawaiian-array))
with their own program. Every number they repeated agrees, and they
traced the near-zero answer to faulty phones. We measured the recordings
again with [our own program](../../experiments/hawaii_phones.py). The
explanation holds for nearly all of these answers. One number needs a
more careful reading. A "phone" here is its channel in the file: the
fault may sit anywhere from the hydrophone to the recorder. Levels are
at 3–20 kHz in raw 16-bit counts, as the median over the 10 ms cells of a
file.

- **Phone 1 was nearly silent for part of July 15.** In six of the 12
  added minutes (15:44, 15:54, 16:08, 22:11, 22:21 and 22:34) its level
  was 2 to 13, against 53 to 71 on phones 4 to 6. At 22:11 and 22:21
  phones 2 and 3 were far too loud as well (352 and 359, 5,316 and
  4,154). Phones 1 and 2 pick our candidates, and these six minutes gave
  two tests. That hardly changed the verdict. The other six gave nine,
  so twelve good minutes would give about 18, still under 25.
- **Phone 3 mostly missed the pulse on July 16.** We used three minutes
  in a row, 03:50 to 03:53, pilot included. At the expected time the
  pulse on phone 3 has under 20% of its size on phone 2 in **444 of 578**
  tests, and in 236 of the 240 near-zero matches. On phone 1 the median is
  83%. The fault came and went: 65 tests match the spacing, and there the
  median size is 95%, with eight under 20%. In the first
  4 s of a file at 05:26 we found no leak and no weak phone.
- **It carried a copy of phone 2.** In the 240 near-zero matches the
  median size at exactly zero delay is .17, .16 and .17 of phone 2 in the
  three minutes (single tests: −.09 to .26). At 500 kHz phone 3 follows
  phone 2 there by a median of about 4.5 µs (90% within 2 to 6 µs), where
  the spacing asks for 560 to 640 µs. A sound
  in the water would have to come exactly from the side, each time
  together with a pulse that runs along the line. The copy is also there in the 208 tests in which phone 3
  misses the pulse but gave another answer: medians .14, .14 and .12.
- **The leak runs both ways.** Phone 3 has loud bursts. In the 10 ms
  cells where it is over ten times its median level, phone 2 carries
  a median of .17, .17 and .16 of it, and phone 1 .17, .17 and .14. A leak in either
  direction can set off the quiet-stretch warning above.
- **Without the copy the near-zero answer goes away.** As in the recount,
  we took 15% of phone 2 off phone 3 and ran the frozen match again.
  **Ten of the 240** near-zero matches are left, and 15 tests that had
  another answer become near zero. The subtraction makes these 15: there
  phone 3 had no upright copy above .06 (−.18 to .06), so an upside-down
  one is left, and the match ignores the sign. Together they are most likely the 25 in
  the recount, which says that they were left of the 240. Taking the same
  15% off 50 ms too late leaves 204 of 240. Matches on the spacing do not
  rise (65 before, 61 after), because the pulse itself is mostly missing
  on phone 3.
- **Four near-zero matches do not fit.** There the pulse on phone 3 is at
  21% to 510% of phone 2 ([lines 174, 262, 373 and 421](../../experiments/hawaii-phones-tests.tsv)).
  Two of them have no upright copy (.01 and −.09) and stay near zero
  after the subtraction. We cannot explain these four.

The other near-zero peaks of July 16 give no evidence of a second whale,
a second path or a channel swap, and four single tests are too few to
show one. The cause of the fault is unknown. Where
the front phones work, the listed spacing holds: in September and
October outside the pilot phone 3 follows it in **441 of 442** tests.

A leak alone does not make the near-zero answer. On July 19 at 00:40
phones 2 and 3 share more noise in the typical quiet cell than in any
other file (correlation .51, pooled .43), yet 57 of 62 tests follow the
spacing. The shared noise of July 19 likely explains the whole seconds
near zero in [the last section](#seconds-and-short-pulses-can-disagree).

**When to be careful.** Check the levels of phones 1, 2 and 3 before
timing sounds between them from July 15 to August 1 and from August 23
to 28.

- @sergey-nechaev [looked at the first three seconds of 78 more minutes](https://github.com/DenisSergeevitch/whales2human/pull/433#issuecomment-8027560077).
  One front phone leaked into another in 36 of 43 from July 15 to
  August 1 and in none of 35 from August 11 to 24. In four of these,
  from August 23, 21:58 on, phone 1 was weak.
- We took a different sample: on every date with recordings of the same
  [S08](../../SOURCES.md#s08-hawaiian-array) cruise from July 14 to
  August 31 the files nearest 06:00 and 18:00 UTC, 33 in all. None is
  among our 46. We do not know how many are among the 78. In the typical
  quiet cell the leak is there in 11 of 12 files from July 15, 18:00 to
  August 1, in none of the 3 before and in none of the 18 from August 11
  on. With the quiet cells pooled the counts are 11, 0 and 1: August 21 at
  06:00 reaches .13.
- Two files of this page lie between those samples. August 27 at 21:30
  has weak phones 1 and 3. August 28 at 02:04 has a weak phone 3 and a
  leak of .53 between phones 1 and 3.
- Phones 4 to 6 did not leak in the 78 minutes, nor in our 46 files
  (quiet cells pooled). In our sample of 33 they did once: on July 24 at
  05:58 phone 6 shares a signal with phones 1 and 3 at zero delay
  (correlation .25 and .24).

We did not check the notes in that comment about other studies.
[Levels of all 46 files](../../experiments/hawaii-phones.tsv) ·
[every test, with sizes](../../experiments/hawaii-phones-tests.tsv) ·
[33 sampled files](../../experiments/hawaii-phones-dates.tsv), with the
[SHA-256 of the part we read](../../experiments/hawaii-phones-dates.sha256) ·
[SHA-256 of the 46 recordings](../../experiments/hawaii-center.sha256),
listed by @sergey-nechaev and equal to our own.

<details>
<summary>How we measured this, and what differs from the plan of this check</summary>

We [wrote a plan for this check](../../experiments/hawaii-phones-plan.md)
after we had read the recount and before we opened a recording. It is
not the plan of the main test. Six points differ from it. The first four
were **chosen after looking**:

| Planned | What came out | What the page uses |
| --- | --- | --- |
| Compare levels with the recount by the plain RMS of the first 4 s | 59 of 84 values agree (within 10% or 1 count), because loud bursts pull the RMS up | The median of 10 ms cells in the same 4 s: 81 of 84 agree |
| Leak: typical quiet cell or all pooled was left open | 33 files: pooled, 1 of the 18 later files passes, because a few strong cells can decide it. Our 46 files: 12 pass pooled and 11 by the typical cell. Only pooled: July 15 at 15:54 (.89, phones 2 and 3) and August 27 at 21:30 (.70, phones 1 and 2). Only typical: July 15 at 18:44 (.39, phones 2 and 3) | The typical cell, so 0 of the 18. The table of the 33 files has both |
| A copy shows a nearly constant size | It does: the middle half spans 19 to 25% of the median. But a real arrival can be as constant | Also the delay at 500 kHz and the 208 other tests |
| Leak from phone 3 to 2 in the quiet cells | .15, .17 and .16, but in the first minute that does not show a direction | The bursts of phone 3 |
| First 3 s of the 33 files | Same counts as with 4 s, typical and pooled | The first 4 s |
| Quiet cells chosen by phones 4 to 6 | From August 28, 17:50 on files have three channels, and a first try stopped there | In those files, quiet cells by all three |

- **Filter.** 3–20 kHz, third-order Butterworth, forward only, at the
  original 500 kHz. Pulses are measured on the 100 kHz signal of the
  frozen scorer.
- **Level.** RMS in 10 ms cells, then the median over seconds 1 to 59.
  We call a phone weak when its level is under a third of the median of
  phones 4 to 6. That alone marks no fault: on August 11 and 12 all
  three front phones are weak without a leak.
- **Expected delay.** From phone 2 to phone 3 it is the measured delay
  from 1 to 2 times 1.00/.98, the listed spacing, rounded to 10 µs. From
  phone 2 back to phone 1 it is the negative of the measured delay.
- **Size of a pulse.** Window of 80 samples at 100 kHz, from 25 before
  the pulse on phone 2 to 55 after it, as in the scorer. The size is the
  sum of products of the two windows over the sum of squares on phone 2.
  We take the value that is largest without its sign within ±80 µs of
  the expected delay, or the value at exactly zero. "Under 20%" and the
  medians also ignore the sign. The table keeps it. The plan had a second
  size, the RMS on phone 3 over the RMS on phone 2 with the noise
  included: by that one 386 of 578 are under 20%.
- **Sign.** On phone 1 the pulse is upside down against phone 2 in all
  578 tests of July 16. This follows the array in use: upside down in all
  tests with the array of July 11 to 16 and August 28, upright in all
  tests with the three others (July 19 and 23, September, October). That
  is the equipment, not the whale.
- **Delay at 500 kHz.** The 240 pulses again on the 500 kHz signal, with
  a window of 400 samples, within ±120 µs of zero, and a parabola through
  the best three values.
- **Leak.** Correlation of two phones at zero delay in 10 ms cells,
  median over the cells at or under the file's median level on phones
  4, 5 and 6. We call it a leak when the value, rounded to three decimals
  and without its sign, is .1 or more.
- **Share in the bursts.** For each cell the sum of products with phone 3
  over the sum of squares of phone 3, then the median over the burst
  cells of a minute. All burst cells added up, phone 2 carries .17, .14
  and .21.
- **Taking the copy off.** Before the filter of the scorer. The noise
  floor of phone 3 is then computed again. The limit of 20% and the 15%
  are those of the recount. With 10, 12.5, 16, 17 and 20% taken off 61, 19,
  6, 9 and 30 of the 240 are left. In the October pilot 15% changes nothing
  (219 of 222 on the spacing before and after).
- **Sampled files.** The first 4 s of each file, without the first 10 ms.
  Files of over 100 MB only. One file counts once when it is the nearest
  to both times.

</details>

## Could a fixed offset repair the match?

This is a **post-score** check. In
`1706_20170716_035121_568.flac`, two selected channel-1 times
only 114.24 ms apart produced the following delays in microseconds.

| Time (s) | 1→2 | 1→4 | 4→6 | 4→5 | 2→3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 23.67048 | 620 | 24,520 | 1,260 | 620 | 660 |
| 23.78472 | 620 | 24,530 | 1,260 | 620 | 0 |

The 2→3 correlations were .787 and .916. For constant timing offsets
the line prediction is still 1.00/0.98 times the measured 1→2 lag
plus one constant. Both inputs above are 620 µs. No one constant
fits both outputs within 80 µs. For all 206 measurable July 16
cases, slide a 160 µs window across observed minus predicted lag.
Even the best placement leaves **63 outside**, or 18 and 45
when fitting each minute separately. Doubling tolerance still
leaves 63. Even granting every unresolved pulse a match does not
remove those misses. The corresponding minimum for 5 is zero.

Remeasuring at 500 kHz in the original band retained 142/142 near
zero and 58/58 spacing matches. Shifting the template by ±100 µs
and requiring all three centers retained 137 and 40. In a different
band (22–45 kHz) the counts at the original center fell to 21 and 13.
On unfiltered pressure only two and six survived. The native check
keeps the anchors and tests waveform match and margin without a new
level screen. It limits the conclusion to a particular measurement.

## Seconds and short pulses can disagree

[An independent check by @vezmenov](https://github.com/DenisSergeevitch/whales2human/pull/433#issuecomment-7898787395)
compared whole seconds and short peaks, without the four-channel
selection. We [reproduced the comparison](../../experiments/hawaii_windows.py).
On July 19, detection 60, 44 of 60 seconds had their strongest
positive 2→3 match within 10 µs of zero. Yet 125 of 133 separately
selected short pulses agreed with nominal spacing, including **94
in 40 of those near-zero seconds**. At 3.971426 s the lags from
1 to 2 and 3 were −160 and −304 native samples. The one-second
match was at zero. A single remapping based on the whole window
would ignore this difference.

An independent implementation of the frozen detector reproduced
all 1,341 anchors across the 22 files, including the 411 pilot
anchors. The forecast comparison stays open. A decisive check needs
a source with independently known direction and timing at several
angles on the same equipment, with the wiring, device response and
actual tow shape verified. Do not rewrite the channel order or
count an additional whale on the strength of these matches.
