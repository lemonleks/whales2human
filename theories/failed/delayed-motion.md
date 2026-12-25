# T-391 · Does another whale's coda predict a movement spike four to six seconds later?

**Retire this warning.** Four seconds after the last click in another
whale's coda, we raised the forecast probability of a sharp change in
the tag wearer's acceleration over the next two seconds by five
percentage points. This made the forecast worse on **all four test
dates**. Mean squared probability error rose from **.190034 to
.210804**. The baseline already expected too many spikes.

When the tag spiked in seconds 2–4, it spiked again in seconds 4–6
in **89 of 157** cases (57%). Without that earlier spike, the rate
was **52 of 367** (14%). The difference had the same sign on each
date. A burst can span windows, and we cannot tell whether the
wearer was reacting to the caller.

[PR #391](https://github.com/DenisSergeevitch/whales2human/pull/391)
· @9yocat-rgb with OpenAI Codex · exploratory ·
[First plan](https://github.com/9yocat-rgb/whales2human/blob/0117407b03078a00e821c27c398108800a02bf31/experiments/delayed-motion-plan.md)
· [Decisions](../../experiments/delayed-motion-plan.md)
· [Replay and errors](../../experiments/README.md#delayed-movement)

**Tried on planted answers, 25 December 2026:** this test [was given whales that answer. How often it notices them, and what its number still says, is in the tables](../current/which-no.md) ([#2818](https://github.com/DenisSergeevitch/whales2human/pull/2818)). The result below is unchanged.

## Where the four seconds came from

In [#286](https://github.com/DenisSergeevitch/whales2human/pull/286),
@Takexito's immediate movement prediction failed. Its timing profile
showed a later rise. We rebuilt that [comparison](../../SOURCES.md#s391p-delayed-movement-comparison)
from the original marks and motion. The first four rows below cover
the same nine tag views. The next three use sensors missing in that
analysis. The 2016 date uses a different annotation source.

| Date | Tag suffixes | Calls | Earlier | Before | 0–2 s | 4–6 s | Late windows sharing samples |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a,b | 33 | 18 | 11 | 14 | 15 | 18 |
| 2014-04-29 | 119a,b | 42 | 8 | 8 | 5 | 8 | 28 |
| 2015-03-19 | 078a,b,c | 82 | 28 | 17 | 22 | 29 | 42 |
| 2015-03-31 | 090a,b | 234 | 104 | 105 | 95 | 118 | 142 |
| **Original** | | **391** | **158** | **141** | **136** | **170** | **230** |
| 2014-04-24 | 114b | 14 | 7 | 6 | 8 | 5 | 10 |
| 2015-03-02 | 061b | 412 | 58 | 51 | 48 | 60 | 276 |
| 2015-03-26 | 085a | 132 | 17 | 18 | 14 | 21 | 70 |
| 2016-04-12 | 103a | 54 | 8 | 7 | 2 | 8 | 29 |
| **Other dates** | | **612** | **90** | **82** | **72** | **94** | **385** |

Each entry counts windows with a spike. Earlier and before span
4.1–2.1 s and 2.1–0.1 s before the first click. The other windows
follow the last click. The old threshold uses the whole marked span
plus up to 600 s on both sides, including future movement. The spacing
rule protects the immediate comparison. The last column counts late
windows sharing at least one sample with another call's before window
on the same tag. Several tags can also record one exchange.

We reproduced the original **+7.42 percentage points** (81 late-only
vs 52 before-only). On the three additional S01 dates it was
**+1.97 points** (86 vs 75 of 558), on 103a **+1.85** (8 vs 7 of 54).
Together, 65 late-only vs 53 before-only gave **+1.96**. Weighting
dates equally gives +8.08 points originally and −0.21 on the four
others. A single small date has considerable weight. This profile
alone cannot tell us whether movement was predictable at four seconds.

## The forecast

A is any other marked voice on B's tag. B is the wearer. A spike
means that at least one of the next twenty 10 Hz samples exceeds a
threshold for rapid change in acceleration. At each sample take ten
times the length of the three-axis change from the previous sample.
For each coda freeze the 95th percentile of this measure over the
120 seconds up to the first click. Orientation, vibration and tag
slip can affect it. It does not identify a swimming maneuver.

We fixed one view per day following [T-37](../current/entry-motion.md).
Train on 106a, 119b, 078a and 090b. Keep every view of each date
together. The four other dates above were reserved **for this
contrast**. All eight dates have prior uses, animals may recur
and the [six spent S01 dates](../../experiments/README.md#which-recordings-count)
stayed out. All four test dates are now used.

At 2, 4 and 6 s after the marked end, forecast the following two
seconds. Use B's movement over 0.5, 2 and 10 s, current depth and
pitch, two-second changes, and recent counts of completed calls by
each side. One ridge logistic model pools all three times without
a delay label. Standardization and fitting use training dates only.
The baseline knows we are in a marked exchange. It cannot see group
composition, background noise or the other whale's movement.

Add .05 to the four-second probability, capped at one. This was
roughly two thirds of the original rise. Try the same increase two
seconds earlier or later on exactly the same calls, refreshing
history at each decision. **Gain** is baseline Brier loss minus
adjusted loss for the window changed, averaged within date then
equally over dates. Positive favors the warning.

| Test date | Tag | REC | Calls | Spikes at 2–4 / 4–6 / 6–8 s | History | Raised at 4 s | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-24 | 114b | 3 | 12 | 9 / 5 / 7 | .207609 | .234869 | −.027260 |
| 2015-03-02 | 061b | 20 | 364 | 98 / 91 / 76 | .158896 | .175576 | −.016680 |
| 2015-03-26 | 085a | 20 | 101 | 36 / 34 / 34 | .154267 | .165681 | −.011414 |
| 2016-04-12 | 103a | 10 | 47 | 14 / 11 / 12 | .239365 | .267091 | −.027726 |
| **Total or equal-date mean** | | **53** | **524** | **157 / 141 / 129** | **.190034** | **.210804** | **−.020770** |

We required at least three dates with ten calls each and at least
15 calls whose outcomes differed across windows. We had four and
174. Either a nonpositive gain or failing to beat either shift
retired the rule. **Both happened.** Earlier and later gains were
−.008313 and −.013705. On development, leaving out one training
date at a time also gave four losses (.128725 → .136476).

## Could the model have hidden a timing peak?

The four-second baseline averaged 49.36% against 30.93% observed,
using equal dates. It overpredicted on each day. Even the best common
increase between zero and five points in hindsight saved **zero**.
For an uncapped increase d the gain is 2d times the mean of outcome
minus probability, less d². The [calculation](../../experiments/delayed_motion.py)
also checks every interval between the 17 clipping points. This
rules out a smaller fixed increase on these forecasts. It leaves
different baselines and some individual responses open.

As a **post-score** check, ignore the model. Compare the middle
spike rate with the mean of its neighbors on the same calls.
The differences by date were −25.00, +1.10, −0.99 and −4.26 points.
Their mean was −7.29 points, falling in magnitude to −1.38 without
the smallest date and reaching −10.08 without the largest.
Only 28 of the 141 middle spikes had neither neighboring window
positive. These overlapping bouts of activity could obscure a small
timing effect. We would need new dates to test a decrease.

### Attempts to overturn the loss

| Check | Calls at 4 s | Gain |
| --- | ---: | ---: |
| No spike in the preceding two seconds | 367 | −.015026 |
| Two tables agree on the other voice, three dates | 224 | −.018538 |
| Pulse spacing differs from B's earlier calls | 178 | −.021786 |
| Use history of motion and posture alone | 524 | −.020617 |
| Refit without the busiest training day, 090b | 524 | −.017415 |
| Move sensor windows half a second earlier / later | 524 each | −.018636 / −.022112 |
| Use the wearer's own codas instead | 357 | −.014755 |

The own-call comparison uses the same fitted model on different
anchors. It also lost. These checks do not isolate a cause.

- Leaving out 114b, 061b, 085a or 103a gave −.018607, −.022133,
  −.023889 or −.018451 respectively. Removing the busiest recording,
  `sw061b003` (217 calls), gave −.020165.
- The middle 95% of the 256 ordered whole-date bootstrap means
  ran from −.027493 to −.014047. Four dates give a limited picture
  of new encounters. Calls within recordings share history.
- Rotating the three warning positions together within each REC
  preserved the outcomes and forecasts. The middle gain minus
  the mean neighboring gain was −.009761. Of 9,999 rotations,
  9,763 equaled or beat it (add-one upper tail .9764). Movement can
  trend over these six seconds, so the positions need not be
  exchangeable. REC labels need not represent independent bouts.

### Individual successes and errors

At a .5 cutoff, the increase reduced misses from 38 to 31 and
raised false alarms from 106 to 116. In probability error it
helped 141 times and hurt 383. The [checker](../../experiments/delayed_motion_check.py)
prints every false alarm and miss under both forecasts. CSV row
numbers start at the header.

- [S01](../../SOURCES.md#s01-dominica-dialogues) row **3330**,
  `sw114b001_3534`. B's spike probability went from .912 to .962.
  The three peak changes were 3.82, **0.54** and 4.39 times the
  threshold. Both adjacent windows had spikes. The warning made
  this false alarm more confident.
- S01 row **202**, `sw061b001_7223`. Peaks were 0.50, **2.11**
  and 0.49 times threshold. The forecast improved from .299 to
  .349, still a miss at .5. Row 203 also ended 3.34 s after row
  202, before the forecast. We cannot assign this movement to
  either coda. Both examples passed both source checks.

## Who called and what qualified?

[Sharma et al., Project CETI and DSWP (S01)](../../SOURCES.md#s01-dominica-dialogues)
supply local role 1 for B and roles above 1 for A. On 103a we use
[Assayag et al. (S19A)](../../SOURCES.md#s19a-retagged-deployment)
Focal 1 and 0. We accepted the acoustic assignments without looking
at movement to choose callers. A can pool several animals. On B's
recorder we treated TsTo plus the published gaps as arrivals,
sample zero at file start, rounding down to the last available
sample. We aligned the calls with
[Jacobs et al. (S06 v2)](../../SOURCES.md#s06-depth-and-posture)
using [Johnson's field guide (S18)](../../SOURCES.md#s18-tag-fields)
and the T-37 release buffers. We cannot verify relative clock
offsets, direct paths, emission times or hearing. This retrospective
forecast assumes the released marks, credits and processed sensor
streams. A cue's ending and source may only be clear to an annotator
later. An unmarked interval may contain calls.

For other-voice forecasts the exclusions below are successive.
Use at least three clicks and gaps of at least 15 ms. Reject clicks
within 2 ms of another row and likely copies completed by the first
decision. For example, rows 913/914 and 915/916 begin 5.8 and 7.5 ms
apart with matching gap patterns. Reject both sides. Require complete
finite history and follow-up. Space accepted cue ends by at least
six seconds so scored windows do not reuse samples.

| Dates | Input REC / calls / clicks | B | A | Short or tight | Near mark | Copy | History or release | Spacing | Missing follow-up | Kept |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Train | 45 / 683 / 4,010 | 216 | 467 | 5 | 62 | 0 | 33 | 183 | 0 | 184 |
| Test | 70 / 1,904 / 10,540 | 691 | 1,213 | 17 | 124 | 4 | 7 | 537 | 0 | 524 |

- The selected training calls contain 1,081 clicks in 30 RECs,
  the test calls 2,731 clicks in 53. Other views serve to check
  disputed credits. Omit from history both sides of any cross-tag
  wearer match on a date with equal count and all gaps within
  2 ms. This affected 45 B rows on the training views, none on
  test. The additional 114a wearer row enters only this check.
- For the earlier nine-view profile, 771 A calls lost 14 to
  disputed-credit windows, 34 to coverage and 332 to spacing.
  On the four other dates 1,213 lost 601 to spacing. The forecast
  uses its own stricter source and spacing rules.
- Of 477 S01 test anchors, 224 had one matching S19A row and
  agreed on non-wearer status. The other 253 had no match,
  including 251 on 061b. Thirteen malformed secondary rows across
  all dates were unavailable for matching. No separate table
  confirms 103a. See the [link criteria](../../experiments/delayed-motion-plan.md#implementation-decisions-before-any-scores).
- As a second check, require the median within-click pulse interval
  to differ by over 0.10 ms from B's earlier median. Pulse spacing
  can contribute to the original assignments, and both tables
  reuse observations. Neither check establishes identity.

Codex chose the question, froze the rule, wrote the analysis and
checked it a second way. Integer times, direct event scans, sorted
thresholds and Newton updates reproduced the 1,003 historical
profiles and all 2,124 probabilities and gains to within .000001.
This checks arithmetic on the same observations.

A decisive follow-up would use new paired tags with synchronized
audio, independent caller locations, measured noise and both
movement histories. Score the **onset** of a movement marked blind
to call timing, comparing with nearby times in the same activity
state. That would address the possibility that quiet moments make
codas easier to annotate and ordinary activity resumes afterward.
