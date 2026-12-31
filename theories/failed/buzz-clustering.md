# Does another whale's buzz predict two matching minutes?

**The adjustment raised error on all four deployments.** The two
minutes matched in 660 of 945 windows after a marked start on the other
tag and 849 of 1,221 after an explicit zero. That pooled difference
of +0.31 percentage points ignores both whales' histories. The forecast
using the recipient's own history alone beat both alternatives every time.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)):*
with the [missing feeding marks put
back](../../experiments/buzz-marks/README.md#same-verdict-but-a-sentence-no-longer-holds)
from the field team's plots the adjustment raises the error on three of
the four, with the affected dives left out on two. With the marks put back
it still raises the average error, .5289 to .5291, so the rule stays
retired.

@apodgaiko with Codex · [PR #581](https://github.com/DenisSergeevitch/whales2human/pull/581) · [plan](../../experiments/buzz-clustering-plan.md)
796cf026b594e7475bc11a3394342f9ffaa9d139 · [replay](../../experiments/README.md#two-matching-minutes).
This exploratory follow-up to [T-95](shared-foraging.md) and
[T-368](buzz-direction.md) reuses Norwegian recordings. It tests the
pattern across two future minutes. [#175](https://github.com/DenisSergeevitch/whales2human/pull/175)
tested a gap after activity and [#547](https://github.com/DenisSergeevitch/whales2human/pull/547)
tested timing within dives.

## A forecast that cannot change either minute's risk

At each recipient B minute boundary, predict whether a feeding buzz
will start in each of the next two minutes. The possible outcomes are
00, 01, 10 and 11. A zero means no new marked start. A buzz may
already be in progress. A cue from caller A could signal a persistent
feeding opportunity or sustained avoidance. We predicted more 00 and
11 after a start than context alone suggested.

Use the latest A minute that finished at least 30 seconds earlier.
For B, match depth, movement, strokes and recent starts over five
minutes. Add A depth and vertical separation for shared dive context.
Use the 60 nearest windows on other deployments, adding one count to
each outcome. Center the cue on how often A started among those
neighbors. Move equal probability from 01 and 10 to 00 and 11 after
a start, reversing the move for a zero, by the [frozen amount](../../experiments/buzz-clustering-plan.md#frozen-forecast).
This preserves the risk of a start in each minute separately.

## Error rose even when we removed the largest deployment

Sum squared errors over four outcomes, then average windows within
each deployment and give each deployment equal weight. Gain is context
error minus error with the cue. The last column drops that deployment
from both fitting and scoring, then refits every remaining fold.

| First common UTC date (2019) | Tags | Windows | B alone | Context | With cue | Gain | Gain without date |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 29 | 241a/b | 973 | .565039 | .574125 | .574354 | −.000229 | −.001574 |
| Sep 2 | 244a/245a | 344 | .494395 | .539520 | .540463 | −.000943 | −.000849 |
| Sep 12 | 255b/c | 506 | .397145 | .436319 | .437226 | −.000907 | −.001023 |
| Sep 16 | 259a/b | 343 | .568944 | .590901 | .592362 | −.001460 | −.000402 |
| Equal weight | | 2,166 | .506381 | .535216 | .536101 | −.000885 | |

All four passed coverage. Both failure conditions held, a nonpositive
mean gain and losses on at least three deployments. The cue hurt
1,133 windows, helped 1,031 and tied on two. On Sep 2, A at table
position 6325 had a start and B at 5695 had just recorded a zero.
B then produced 01. The cue cut its probability from 17/64 to
3365/15360. Positions are one-based in the original table.

| Date | 00 / 01 / 10 / 11 after A zero | After A start | B last zero, n | Future control, n |
| --- | --- | --- | ---: | ---: |
| Aug 29 | 214 / 102 / 91 / 117 | 140 / 70 / 79 / 160 | 523 | 957 |
| Sep 2 | 147 / 37 / 39 / 31 | 58 / 12 / 9 / 11 | 251 | 340 |
| Sep 12 | 140 / 29 / 29 / 101 | 115 / 19 / 19 / 54 | 300 | 506 |
| Sep 16 | 52 / 28 / 17 / 47 | 31 / 33 / 44 / 91 | 144 | 341 |

* Circular shifts within each directed pair averaged .536555 error.
  227 of 999 matched or beat the actual cue (add-one tail .228).
  Shifts preserve runs in eligible order but span gaps in clock time.
* In 2,144 windows with later coverage, using A five minutes later,
  entirely after B's outcomes, gave −.000965 gain against −.000923
  for the real cue. Neither improved the forecast.
* B already had a start in its last minute in 454/945 windows with
  an A start and 494/1,221 without. With the last B flag zero,
  gain was −.001727 on 1,218 windows. This last minute can follow
  the cue and does not establish when a change began.

## What the tags can establish

Use [Wensveen et al. and the 3S team](../../SOURCES.md#s160w-norway-2019-paired-tags)
wearer annotations and baseline mask. Exclude all other tags including
[double deployments](../../SOURCES.md#s164f-double-deployments).
Of 17,710 rows, 8,774 are on the eight selected devices. Exclude
3,418 without an aligned A minute, 1,415 at record edges or outside
mask coverage and 1,775 for depth or motion. No further exclusions
for missing flags. A separate pyreadr calculation matched every event,
score, rotation and refit. Both calculations use the same animals.

Minute labels cannot verify direct paths, reject every echo, measure
arrival or show that B heard A. The mask can include post-exposure
periods. Shared prey, range and prior disturbance remain uncontrolled.
Overlapping windows and both directions stay in one encounter across
midnight. Four encounters give little precision. Retire this adjustment
only. Test new paired tags with measured arrivals, prior motion and
independent prey observations before interpreting a response.
