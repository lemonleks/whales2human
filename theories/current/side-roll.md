# T-525 · Can three incoming clicks predict a sustained roll?

**Inconclusive.** Only eight of 74 forecasts on five development dates
ended in a sustained bank. We required ten. On the separate 2016 date
neither eligible opening had the proposed cue. The rule raised forecast
error on three of five development dates.

@Oyshoboy · [#525](https://github.com/DenisSergeevitch/whales2human/pull/525).
OpenAI Codex designed, scored and independently recounted this exploratory
test. [Frozen plan](../../experiments/side-roll-plan.md) ·
[Replay](../../experiments/README.md#sustained-roll).

## What counted

The paired Norway [buzz tables](../../SOURCES.md#s101b-buzz-tables) do not
give the continuous roll history needed here. We tested a different sound,
a social click sequence in Dominica. Unlike the five-second changes in
[#31](https://github.com/DenisSergeevitch/whales2human/pull/31) and
[#32](https://github.com/DenisSergeevitch/whales2human/pull/32), this test
starts near level and requires a full second on one side. It reuses
[T-336](../failed/three-click-pitch.md) recordings and opening screens.

At the first sample at least a second after click one arrived at the
wearer's tag, raise forecast odds by half if gap two was shorter than gap
one. Require roll within ±20° and pitch within ±60° from two seconds
before decision through decision. In the next 100 samples look for ten
consecutive readings on the same side at least 35° from level, pitch
within ±60°. Steep samples break runs. This measures a tag angle and
cannot distinguish a deliberate turn from waves, tag movement or shared
swimming activity.

History includes depth and changes, shallow time, pitch and change,
heading and roll motion, recent pitch oscillations, marked wearer and
other starts, current roll and magnitude, signed change, roll variability
and total opening span. The [scorer](../../experiments/side_roll.py) fits
penalized logistic regression on other wearers, keeping 078a and 085a
together, then trains on all development dates for 103a. Dates receive
equal weight in scoring. The six spent dialogue dates are excluded.

## How often did the bank follow?

| Tag date | Shorter second gap | Other | History Brier | With cue |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 119a | 1/2 | 1/1 | .551078 | .528252 |
| 2015-03-02 061b | 4/25 | 0/5 | .121799 | .120565 |
| 2015-03-19 078a | 0/8 | 0/2 | .063101 | .094364 |
| 2015-03-26 085a | 1/17 | 0/6 | .062311 | .078437 |
| 2015-03-31 090a | 0/7 | 1/1 | .108055 | .120124 |
| Development | 6/59 | 2/15 | .181269 | .188348 |
| 2016-04-12 103a | 0/0 | 1/2 | .284496 | .284496 |

Lower error wins. The cue improved six forecasts, worsened 53 and left
15 unchanged on development dates. Gain −.007079 missed +.002.
Within-date circular shifts of the cue did at least as well 791/999 times
(mean gain −.004910). They preserve order up to wraparound but can cross
bouts. This is a timing check, not a probability of chance discovery.
Deleting one wearer from the held predictions gave −.014556 to +.003997,
positive only without 078a and 085a. Removing the largest date 061b gave
−.009158. Removing >5° net movement over two seconds left 4/54 banks and
gain −.009009. Earlier movement remains plausible even inside the gate.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#same-verdict-but-a-sentence-no-longer-holds)
no deletion of one wearer leaves a gain, the highest is −.0027. But this
is a forecast of roll, and the roll of the repair [failed its
checks](../../experiments/posture-audit/README.md#what-this-cannot-clear).
So the new number is open. The result stays inconclusive.

Of 2,462 development starts, 955 failed role checks, 21 the opening
rule, 779 had competing marks, 15 failed coverage, 350 were too close
and 268 failed posture, including all candidates on 106a and 114b.
For 103a the same sequence was 134 less 47, 11, 27, 0, 23 and 24.
All issued forecasts had follow-up. The inherited coverage screen checks
finite data through follow-up before spacing. Results condition on that
coverage. No cutoff was revised. Both sets are now used.

## Whose clicks?

[Assayag et al. and DSWP](../../SOURCES.md#sp1-retagged-openings) supply
nonfocal labels (Focal 0, IDN 0, local Whale above 1). Both gaps must be
20–600 ms and total at most a second. Reject another annotated click
from 100 ms before onset through decision. All 74 development openings
had a unique clear [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
match within 1 ms in onset and both gaps with agreeing role, allowing
recording suffix differences. These annotations overlap. Missing marks
cannot show silence. A prior wearer pulse-spacing check from T-336
(difference above 0.10 ms) retained 50 with gain −.005186.

The second-tag audit matched four gaps within 2 ms around dominant
whole-second offsets, 266 matches at peaks against two across displaced
bins. Only two eligible openings had unique complementary focal support.
Row 3537 on 119a paired with 3631 and banked (.099 to .141).
Row 1335 on 078a paired with 1476 and did not (.195 to .266).
Both had shortening gaps and were already moving more than 5°.
Other rows lack that corroboration. Row 2142 on 090a banked without the
cue. The [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) 10 Hz
sensor and click times use the same file clock, so there is no estimated
inter-whale travel delay to subtract. Sample rounding, processing delay,
unresolved echoes and caller errors remain possible. Neither direct path
nor hearing is established.

A separate pass read raw MAT angle vectors, rebuilt ticks and cues with
decimal CSV values and counted same-sign runs by grouping individual
samples. It agreed on all 76 rows. New synchronized encounters with
localized callers, both rhythms and enough initially level wearers to
meet the [support gates](../../experiments/side-roll-plan.md) could test
this unchanged rule. These records cannot resolve it.

## Would a misplaced zero change the paired result?

28 December 2026 · @ormeilu with OpenAI Codex · [#4300](https://github.com/DenisSergeevitch/whales2human/pull/4300) · [Plan and replay](../../experiments/bank-zero/README.md).
On these two reused dates, every constant roll offset that keeps the
opening within the initial limits preserves the bank on 119a and the
non-bank on 078a. Estimating level from the last 120 qualifying shallow
seconds before each call instead removes **both** forecasts, including
when each half supplies the estimate separately. Both earlier controls
remain eligible. The [whole-frame sensitivity](../../experiments/posture-audit/decisions.csv)
gave 7 banks in 71 development issues, still below ten. Neither
comparison establishes that a tag slipped. To test the opening rule
on new dates, verify the wearer's initial posture and track the mount
relative to its body through the turn.
