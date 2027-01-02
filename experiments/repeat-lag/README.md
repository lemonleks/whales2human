# T-2096 An earlier repeat beats current labels but loses to own speed on four dates

**On 24 April 2014, a real earlier repeat helps even without
wrapping the last label onto the first. On each of the other
four dates, using the potential recipient's own movement alone
is more accurate at nominal timing.** The delayed-label forecast
fails its transfer test.

31 December 2026, @TeaOwl with Codex,
[#5425](https://github.com/DenisSergeevitch/whales2human/pull/5425).
[Plan and pre-score clarification](plan.md), [scores](result.txt),
[separate recount](check.txt).

## What does the earlier call predict?

In [#5424](https://github.com/DenisSergeevitch/whales2human/pull/5424),
on tag pair 114, moving every shortening label forward one call
beat using the actual label across the camera clock range.
That control uses the last call to label the first. It can also
jump past an interruption. Here the previous scored call has to
be the exact predecessor used to measure the current shortening.
Without that link keep the recipient's own forecast.

Predict downward speed over the next five seconds, one second
after the marked or mapped end of a five-click coda. Extend
the recipient's latest speed change by a quarter. If the previous
repeat shortened by over 4 ms relative to its predecessor within
60 seconds, replace half the correction by the caller's share.
This changes which label triggers the forecast. Both speed
changes are still measured at the current call, through the
caller's final click and the companion's issue time respectively.

| Date | Cases | Valid links | Triggered | Own | Current | Previous | Current on valid links only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 19 Mar 2015 | 4 | 2 | 1 | .022867 | .026617 | .025282 | .022893 |
| 31 Mar 2015 | 59 | 48 | 19 | .070203 | .071809 | .071256 | .070536 |
| 1 Apr 2015 | 39 | 34 | 13 | .063022 | .064476 | .063291 | .064240 |
| 10 Apr 2015 | 61 | 56 | 24 | .050409 | .054907 | .051181 | .054234 |
| 24 Apr 2014 | 22 | 18 | 9 | .170661 | .171103 | .167460 | .171784 |

Mean absolute error in m/s at nominal timing. Average within a
burst, then within date, then equally across dates. Successive
issues less than 50 ticks apart on a recipient form a burst.
Both restricted forecasts fall back to own movement off the
valid links. The previous label beats the unrestricted current
one on all five dates, but on just three after matching link
eligibility. On the other four dates outside 114 it scores
.052752 against .051625 for own movement, losing after every
single date omission. Taking only the first issue per burst
makes previous beat own on 090, 091 and 100 at nominal timing.

## Why the rotation helped on 114

At nominal timing the circular rule saved .004487 m/s relative
to current. Valid links contributed .004324, three broken links
.000163, and the wrap zero. The genuine previous rule improves
line 3407 from .041740 to .028118 against own, but worsens
3413 from .094828 to .097164. Across the entire camera range
it saves .000271 to .004356 against own and .000844 to .006146
against restricted current. Against unrestricted current it can
lose .001249. The planned all-clock win fails. On 100 even the
sign against own varies, from saving .001420 to losing .001651.

[After scoring](extension.md), keep nine triggers on the 18 valid
links. Of 48,620 placements, 1,295 equal or beat the observed
gain against own both at nominal timing and at the least favorable
clock. Preserve the trigger count within each nominal burst too
and 33 of 240 do so, including the actual placement. Dropping
one burst can reverse the advantage. Removing the burst at
3449 at an adverse clock costs .001325 m/s. These are
[placement counts](masks.txt), not probabilities. Shared dive
phase and clustered movements can make placements unequal.

## Is the direction special?

Of 185 cases in 78 nominal bursts, 158 had a valid previous link.
Nine were first on their recipient and 18 had a broken chain.
No additional missing outcomes. On 132 interiors both neighbors
link correctly. All next ends are after the nominal issue.
Previous and next labels disagree on only 68, leaving 64 forced
ties. The previous label scores .092686 against .095929 for
the future label but .092772 for own movement. Only 114 beats
own on these interiors. Future labels are retrospective controls.
Successive changes share one span with opposite signs. The
direction comparison cannot identify a response delay.

## Replay

Python 3.11+, NumPy and SciPy. Use these two derived text files
as PAIRED and CAMERA. Save the raw text externally. The programs
check Git blob IDs after normalizing line endings.

* [PAIRED from #5423](https://raw.githubusercontent.com/TeaOwl/whales2human/bc520b42e0dbeea0c8d7915a150e23213ea645d0/experiments/speed-mixture/result.txt).
  The [#2096 rules](../paired-speed-change-plan.md) gave 123
  five-click links and excluded 21 without predecessors. Use
  DATA/S19A for the retagged CSV and DATA/S06 for six prh10
  files on 078, 090 and 091. Both lines of the link must match.
* [CAMERA from #5424](https://raw.githubusercontent.com/TeaOwl/whales2human/efe3bc6b91a7234d53e4533c240a31af7516708e/experiments/speed-transfer/result.txt).
  From 136 five-click credits, 15 outside wear, 14 missing
  predecessors and 24 missing companion histories leave 83.
  No eligible case on 106. Supply the four 114 and 100 files
  from [these pins](../deep-coda-gap-attribution/settings.py) in
  S06_EXTRA. Use the caller's line. For each date share a clock
  across directions, checking every sample boundary and the
  intervening intervals. Recompute bursts at each alignment.

From root, no manual case decisions. Compare stdout to result.txt,
check.txt and masks.txt respectively.

~~~
python -IB experiments/repeat-lag/score.py DATA S06_EXTRA PAIRED CAMERA
python -IB experiments/repeat-lag/check.py DATA S06_EXTRA PAIRED CAMERA
python -IB experiments/repeat-lag/masks.py DATA S06_EXTRA PAIRED CAMERA
~~~

Case rows give caller, CSV line (header 1), link status, current,
cyclic and previous triggers, then errors in header order.
Chain, jump and wrap rows give contributions to the difference
from current for cyclic and previous. Speeds use five-second
differences of trailing five-sample depth medians at 10 Hz.
A second Codex calculation shares roster and CSV reading, rebuilds
paired links and sorts pressure samples. Its initial display
used the next flag instead of restricted current. The corrected
checker compares all nominal cases and summaries directly.

Dominica Sperm Whale Project recordings. [S19A](../../SOURCES.md#s19a-retagged-deployment)
Assayag, Gero, Paradise and Diamant (2026, terms unclear, local
only), [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al.
v2 (2024, CC BY 4.0). Reuse [S1821W](../../SOURCES.md#s1821w-wear-estimates)
and [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) screens
through the rosters, @loglapa's pairing rules and @SeiOkami's
clock settings. No new encounters, fitting, source verification
or direct arrivals. A local mark can be an echo. On new pairs
verify sources and arrivals and compare equal trigger counts
within the same stage of the dive.
