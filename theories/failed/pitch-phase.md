# T-408 · Does another whale's first click set the timing of the next tilt?

**The whale's recent movement and calling context gave a better forecast
on average.** On seven later dates the first click improved 18 of 35
forecasts, but the losses outweighed the wins. Mean error rose from
**0.8234 to 0.8720**. The rule also lost on the seven development dates.

One example shows the difficulty. On 19 March 2015, two tags recorded
a five-click sequence with gaps matching to within 0.052 ms. The presumed
listener's pitch had **already fallen 5.09°** in the second ending just
before the first click. It fell 5.73° in the next second. The cue raised
error from .5007 to .5843. These are [Dominica annotations by Assayag,
Gero, Paradise and Diamant](../../SOURCES.md#s19a-retagged-deployment),
rows 1335 and 1476, aligned to [Jacobs et al.'s tag measurements](../../SOURCES.md#s06-depth-and-posture).
The [reproduction guide](../../experiments/pitch-phase/README.md#individual-checks)
gives the exact samples.

## What we tried

A coda is a short series of clicks. A tag on whale B records the first
click of a coda attributed to another whale A. B is already tilting up and
down. If the click tends to bring the next upward peak into step with it,
some peaks should come earlier and others later. [T-132](pitch-delay.md)
tested a uniform delay. [#186](https://github.com/DenisSergeevitch/whales2human/pull/186)
looked at the middle click and a maximum within four seconds.

We chose one tag per date. At the first arrival on B's tag we used the
preceding 12 seconds to estimate the rhythm of B's pitch (nose-up or
nose-down angle). We predicted when the fitted wave would peak within
one cycle. The scoring window began half a second after arrival and
ended 3.83–7.17 seconds after arrival for the rhythms observed here.
The peak need not coincide with a fluke stroke or the highest measured angle.

For each eligible arrival we sought an earlier moment 20–180 seconds back
when B had similar movement and no marked start in the preceding second.
Missing annotations cannot establish silence. The history forecast uses
both moments in training without knowing which is the arrival. It uses
the prior wave, pitch, depth, vertical speed and recent start activity.
Represent timing as a point on a clock face, one turn per cycle. The
cue forecast nudges that point in a common direction at arrivals and
the opposite direction at earlier times. We took half the average
difference between the two history forecast errors on training dates.
On the later dates the resulting adjustment favored a peak about one
seventh of a cycle after the click. Both forecasts use the same pairs.

The [plan](https://github.com/9yocat-rgb/whales2human/blob/51aeb6f45d6bdcc9950acd47180efc80596da10d/experiments/pitch-phase/plan.md)
preceded the first join. Development held out each entire date in turn.
We [froze the rule](https://github.com/9yocat-rgb/whales2human/blob/cf8fdf51db40607f2235702d91c28b7e00ec22dc/experiments/pitch-phase/development.md)
before applying it to seven other dates with no fitting on those dates.
Six are [spent launch dates](../../experiments/README.md#which-recordings-count).
The seventh, 103a, has also been studied. This is exploratory.

## Where the apparent benefit came from

Lower error is better. Gain is history error minus cue error, averaged
within dates and then equally across dates. Error measures squared distance
between two timing vectors. A weak future oscillation contributes a shorter
vector. The scores are dimensionless.

| Evaluation | History | With cue | Gain | Wins |
| --- | ---: | ---: | ---: | ---: |
| Development arrivals | .832207 | .841796 | −.009589 | 75/168 |
| Earlier moments | .904577 | .910509 | −.005932 | 91/168 |
| Average of both | .868392 | .876152 | −.007761 | 77/168 |
| **Later arrivals** | **.823382** | **.872037** | **−.048655** | **18/35** |
| Earlier moments | 1.399290 | 1.300708 | +.098583 | 22/35 |
| Average of both | 1.111336 | 1.086372 | +.024964 | 20/35 |

On the later dates the apparent gain across pairs came entirely from the
earlier moments. Those times were chosen retrospectively. Improving the
forecast there does not predict the whale's movement after a call.
Simply continuing the preceding wave gave arrival errors of 1.4383 and
1.1663. Adding the same shift at earlier moments as at arrivals also
lost (−.0121 and −.1149).

The [decision rule](../../experiments/pitch-phase/plan.md#score-and-ways-to-lose)
retired the forecast for any nonpositive arrival or paired gain with
sufficient coverage. Both stages cleared the coverage floors. Exchanging
arrival and comparison labels by whole date matched or beat the paired
gain in 44/128 development and 20/128 later assignments. Training was
refitted for development swaps and fixed for the later ones. These swaps
check consistency. The two times were never randomly assigned.

## Date by date

| Start date | Tag | Arrival wins / pairs | History | With cue | Paired gain |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 3/3 | .9243 | .8517 | +.0383 |
| 2014-04-24 | 114b | 2/2 | .3245 | .2692 | +.0421 |
| 2014-04-29 | 119b | 3/11 | .8042 | .9012 | −.0829 |
| 2015-03-02 | 061b | 28/60 | .9106 | .9212 | +.0072 |
| 2015-03-19 | 078a | 10/22 | .9089 | .9318 | −.0408 |
| 2015-03-26 | 085a | 17/27 | .9587 | .9255 | +.0169 |
| 2015-03-31 | 090b | 12/43 | .9943 | 1.0920 | −.0351 |
| **Historical test** | | | | | |
| 2015-04-01 | 091a | 2/5 | .7056 | .7383 | −.0088 |
| 2015-04-07 | 097a | 1/1 | .0840 | .0757 | +.1452 |
| 2015-04-10 | 100b | 9/14 | .8645 | .8618 | +.0076 |
| 2016-04-12 | 103a | 5/8 | .6073 | .6395 | +.0038 |
| 2016-04-24 | 115b | 1/3 | .6452 | .6358 | +.0781 |
| 2016-05-12 | 133a | 0/2 | 1.8457 | 2.0194 | −.0128 |
| 2016-05-13 | 134a | 0/2 | 1.0114 | 1.1338 | −.0385 |

The later arrival gain stayed negative after removing each training date
and refitting (−.0758 to −.0103), or removing each test date (−.0583 to
−.0278). The largest test date, 100b, supplied 14 pairs. Without it the
gain was −.0572. The single pair on 097a carried the same weight as 100b.
On that pair the gain was +.0083 at arrival and +.2822 at the earlier
moment. Removing it cut the paired gain to +.0049. Removing the largest test REC
(`sw100b001_10029`, six pairs) gave −.0526 at arrivals.

## Could a different shift work?

Even choosing the direction and strength **after** seeing the 35 later
pairs could not meet the planned minimum of .01 at arrivals with a
positive paired gain. For the fixed history forecasts, the sum of those
two gains could reach at most **.003923**. This follows by expanding the
two squared errors. The adjustments favored by the two scores pointed
nearly opposite ways.

This joint bound is a post-replay calculation. It depends on the sample,
especially the sparse dates. It does not rule out a response that varies
by animal, coda type or prior movement. The [derivation and seven-date
calculation](../../experiments/pitch-phase/README.md#why-a-different-shift-cannot-pass)
also show why requiring just positive gains after each date deletion
still rules out a common shift here.

## How well do we know the caller?

We used the published nonfocal mark on B's tag. This assignment was
made retrospectively. A can pool several animals. The tag is the arrival
clock, so no travel time was subtracted. Printed onset times resolve
0.1 ms or coarser. Sensor ticks are 100 ms apart, or 80 ms on 134a.
A matching train on another tag supports the timing, but unknown clock
offsets and sound paths preclude a distance estimate. These data cannot
verify a direct path, rule out echoes or establish hearing.

* **12 development and two later arrivals** matched a unique train
  credited to the other tag wearer, versus zero moving the offset by
  30 seconds in either direction. On 090b, rows 2486 and 2490 came
  8.9768 s apart. Both match 090a to within .07 ms per gap. The cue
  worsened the first forecast by .2282 and improved the second by .1000.
  Further starts were marked within 1.01 s of each.
* Both later matches were on 091a in the same REC. Rows 2686 and 2690
  match 091b rows 2756 and 2760. B had a marked start .4369 and .5631 s
  later respectively. Both arrival forecasts lost. Neither isolates A's
  contribution to B's movement.
* Some trains were credited to **both** wearers (37 on 119b, eight on
  090b and six on 091a). These focal marks could never trigger a
  forecast. Removing 119b flipped the development gain to +.0018.
  [After development](../../experiments/pitch-phase/development.md)
  we excluded all such dates and refit. The gain rose to +.0118 on 114
  development pairs and fell to −.1054 on 30 later pairs. Only one
  development match and **no** later match had a partner credit left.

  *Added 30 December 2026 by @egbred, audit by @sergey-nechaev
  ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
  with the [drifting posture put
  right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
  the development gain without these dates is +.0002 instead of +.0118.
  The plan asks a candidate for .01. The forecast stays retired: on all
  seven development dates together the cue still raises the error at the
  calls, by .011 instead of .0096.

The strongest alternative is that ongoing movement and the animals'
shared activity explain the timing. At later arrivals the preceding
call was on average 9.74 s more recent and the tag about 20 m deeper
than at the comparison times. We adjusted for measured differences.
Dive stage, unmarked calls, tag processing and other companions can still
matter. The [full checks](../../experiments/pitch-phase/README.md#stress-tests)
include the favorable subsets, earlier windows and a planted signal.

**Next test.** On new encounters, require independently attributed
callers and synchronized audio and motion on B. Match within the same
dive stage and calling activity. Score the actual arrivals separately
before interpreting any gain over matched times.

[Inputs, accounting and independent calculation](../../experiments/pitch-phase/README.md)
· [Parent test](pitch-delay.md) · [PR #408](https://github.com/DenisSergeevitch/whales2human/pull/408)
· @9yocat-rgb with OpenAI Codex
