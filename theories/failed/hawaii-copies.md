# T-3800 · Can two Hawaiian directions carry a large copy of the same clicks?

Performed by: @weals-theater with OpenAI Codex · [#3800](https://github.com/DenisSergeevitch/whales2human/pull/3800) · 27 December 2026

**No timing copy at the half-count quota in 459 pairs of already
selected, published peaks.** The straight-lag forecast failed on the
first part of every pair. In a retrospective check we let the lag
bend by up to **12 ms each second**. Even with both windows visible,
no fit reaches half the smaller count and at least seven hits in
each, within 5 ms. This cannot establish separate sources. We do
not know how often both paths survive peak picking and tracking.

[First plan](../../experiments/hawaii-copies/plan.md) ·
[Additional control](../../experiments/hawaii-copies/controls.md) ·
[Follow-up after the first result](../../experiments/hawaii-copies/curved-plan.md) ·
[Programs and replay](../../experiments/hawaii-copies/README.md)

## Why two bearings can be misleading

[Alternating-path follow-up](../current/hawaii-exclusive-path.md) asks whether one search-click sequence can supply complementary subsets to both lines, even when few clicks appear twice. The distinction remains open.

One emitted click may reach a towed array along two paths. Both the
direction and the delay can differ, and the lag may change as the
whale and recorder move. A test at a fixed delay could miss a copy.
Searching more delays can also make unrelated clicks line up.

[Who clicks](../../discoveries/who-clicks.md) by @gulldan includes a
fixed-delay check in Norway. [T-2497](wilkinson-pairs.md) by @Shalimov04
found that trying eight slopes removed eleven independent pairs along
with two more planted copies elsewhere. [T-3719](https://github.com/DenisSergeevitch/whales2human/pull/3719)
by @ormeilu shows how a planted growing delay can pass a newcomer test.
Here we ask whether **any** lag within a stated speed bound could
carry enough repeated marks in the Hawaiian lines. We use the original
direction assignments without judging the whales' identities.

## What the sample permits

[T-2848](../current/head-and-direction.md) by @crimeacs supplied
92,149 peak times on 1,718 lines that passed a direction and pulse
spacing screen. These are derived measurements on the NOAA Pacific
Islands Fisheries Science Center [HICEAS 2017 array](../../SOURCES.md#s08-hawaiian-array)
for DCLDE 2022. They are anonymous and already studied. No new audio
or independent encounters enter this analysis.

The [detector](../../experiments/head-and-direction/dirs.py) took
at most the 1,500 strongest eligible peaks per minute by local
energy ratio on phone 5, at least 12 ms apart, then required
confirmation at the front of the array. Only lines passing the
[pulse-spacing screen](../../experiments/head-and-direction/rule.md)
enter the peak table. A smeared return could vanish at any step.
The parent study reports possible surface bounces at 14–19 ms with
about 3 ms difference between array ends. That observation does
not calibrate our peak tolerance or drift limit for real echoes.

We compared two lines in the same minute if their median direction
cosines differed by at least 0.025 and each contained at least eight
marks in both [0,27) and [33,60) seconds. The parent screen and our
support rules see the whole minute. The held segment tests a timing
prediction conditional on selection. A real-time classifier would
need to establish membership without those later data.

Both times are peaks on the same phone. The detector suppresses
peaks within 12 ms of each other. We allow one signed lag with magnitude
12 ms to 5.9 s, absolute timing error up to 5 ms per match, and
both possible orders. The upper limit leaves the six-second gap wider
than any delay tested. All marks in each window count, including
those near its edge. A late copy across an edge may therefore be missed.

[Some front phones were faulty in July](../current/hawaii-center.md#found-after-the-result-faulty-front-phones).
We set aside all 165 eligible pairs in 43 July minutes. We cannot
verify the other phones' health or peak selection from these tables.

## The first test could miss a curved path

Fit a straight line to the lag in the first 27 seconds. Require
at least half the smaller count and at least seven hits in each
window. Lock the first fit and forecast the last 27 seconds.

* **0 of 459** reached the first threshold even at the optimal fit.
  The fixed-lag comparison also found zero. With no qualifying fit
  the phase controls, pulse comparison and path ordering check
  could not distinguish the explanations. No held timing successes
  were possible. Allowing both windows to determine one straight line
  still produced zero.
* We replaced one line in each of 137 minutes with a delayed copy.
  Both the near and far placements gave 137/137 forecast successes.
  With 20% random loss and up to 0.7 ms jitter, each gave 136/136
  among eligible placements, losing one to the count screen. Fixed
  lags recovered none of these 546 eligible cases.
* A gently curved copy then broke the test. All 137 met the first
  quota and **none** predicted successfully. Even with both windows
  open a straight lag fit only 46. This motivated the second plan.

[Full first score](../../experiments/hawaii-copies/result.txt) ·
[Independent recount](../../experiments/hawaii-copies/audit.txt).
These implants start with detected times. They say nothing about
which clicks the acoustic detector missed.

**Sensitivity found during review.** On all 274 clean straight
copies, the smallest absolute slope among tied fits leaves a training
hit exactly 5 ms from prediction. If we freeze that edge solution
immediately, **0/274** clear the later quota. The planned least-squares
refit on those same training matches gives **274/274**. This tests
the timing algorithm on strong planted copies. It cannot establish
sensitivity to multipath in the sound. The original survey has no
training passes for a refit to rescue.

## What changes when the lag can bend?

Start with all lag values in one permitted signed range. After each
elapsed second, any possible lag can move up or down by up to 12 ms.
At each click, the lag values scoring a hit are small intervals around
the observed differences. Keep track of every reachable interval for
each hit count. Work inward from both ends. If the two sets of possible
delays at 30 seconds overlap, some admissible path meets both quotas.
Linear interpolation realizes the path. [Two exact algorithms](../../experiments/hawaii-copies/README.md#why-the-bound-is-exact)
agree and now recover **all 137** curved controls.

| Minimum in each window | Straight, 459 pairs | Any curve, 459 | Any curve, 134 different-time pairs | Any curve, double speed, 459 |
| --- | ---: | ---: | ---: | ---: |
| 50% and 7 | 0 | **0** | 0 | 1 |
| 30% and 5 | 0 | 13 | 3 | 136 |
| 15% and 4 | 18 | 328 | 112 | 393 |

The different-time controls replace one line with a recording at
least 90 seconds away on the same date, matching mark count and
removing peaks in the detector's 12 ms exclusion. Three of 137 lost
eligibility. Some donor minutes recur. A common emission at our lags
is impossible there, even if the same whales remain. These comparisons
show accidental compatibility. They do not estimate a population false
alarm rate. See also the [guide on controls and sensitivity](../current/chance-summary.md).

### Compare like with like

[@siriusfreak's independent review](https://github.com/DenisSergeevitch/whales2human/pull/3800#pullrequestreview-6521001029)
prompted this [post-score recount](../../experiments/hawaii-copies/README.md#checks-after-review).
Each control used the first eligible pair by numeric line IDs in
its original minute. Compare those pairs directly at 12 ms/s.

| Minimum | First pairs, 137 | Same 134 minutes with a control | Different-time, 134 | Original only / control only |
| --- | ---: | ---: | ---: | ---: |
| 50% and 7 | 0 | 0 | 0 | 0 / 0 |
| 30% and 5 | 3 | 3 | 3 | 2 / 2 |
| 15% and 4 | 114 | 112 | 112 | 6 / 6 |

The two looser quotas show no excess on this comparison. Equal totals
hide different matches. At 15%, 106 minutes fit in both versions.
Allowing bends raised the full survey count from 18 to 328, so a
loose fit is particularly hard to interpret. Only the stated
half-count exclusion is our main conclusion. At 24 ms/s the single
large survey exception falls outside the first pairs. There is also
one large different-time fit.

| 2017 date | Minutes | Pairs | Large at 12 ms/s | 30% and 5 at 12 ms/s | Large at 24 ms/s |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 Aug | 7 | 13 | 0 | 2 | 1 |
| 18 Sep | 47 | 185 | 0 | 3 | 0 |
| 28 Oct | 83 | 261 | 0 | 8 | 0 |
| July, set aside | 43 | 165 | 0 | 7 | 1 |

The zero persists after removing each date. At 30%, omitting one
date leaves 11/446, 10/274 or 5/198 pairs compatible at the nominal
speed, in table order.
Shared lines, minutes and encounters preclude treating 459 pairs as
independent trials. There are only three main dates. No precise rate
for other encounters follows from these counts.

A post-score clock check found 15 pairs of file starts less than
60 seconds apart across all 443 files, four among the 137 main
minutes. Of those four, three differ by 59.999 s and one by 58.714 s.
Removing both files of each possible overlap removes seven files
in total. In the remaining 441 pairs the three nominal curved counts
are 0, 13 and 320. Actual audio overlap is unknown. Among all 180
eligible minutes including July, 108 same-date pairs start less than
90 seconds apart (79 in the main sample). Contiguous minutes can
share the same encounter even without overlapping samples.

## The one large exception at double speed

[After scoring](../../experiments/hawaii-copies/curved.txt) we
checked both signs every 1 ms/s from 12 through 24 on the exceptions.
In `1706_20170801_010310_693`, lines 6 and 10 need 18 hits among
36 and 43 marks, then seven among 48 and 12. Allowing 21 ms/s admits
line 10 first. At 23 ms/s **either order fits**. For a horizontal
array and a flat stationary mirror, the longer path has a smaller
absolute direction cosine. The median values −0.9786 and −0.8288
would favour line 6 first. Their strongest slow-group pulse spacings,
3.750 and 4.125 ms, differ by more than 0.2 ms. These checks were
exploratory since the timing forecast had no successes. Tilt, motion,
peak choice and differing paths could change the comparison.

A different-time control also admits a large copy at 22 ms/s.
A fit at these speeds cannot settle order or count animals.

## When to use the bound

To test whether an apparent pair might share a substantial fraction
of detected emissions, choose clock, drift, tolerance and required
coverage **before** matching. Infeasibility rules out that precise
mechanism on these timestamps. Keep other explanations open. At
1,500 m/s the nominal limit corresponds to an 18 m/s change in path
difference under a simple travel-time model. It is an assumption.
We did not constrain acceleration, estimate sea-floor geometry or
measure the true delay.

If two paths take turns, there may be few common peaks at all, as in
[T-3742](https://github.com/DenisSergeevitch/whales2human/pull/3742).
A single source, missing clicks and tracker splits remain possible.
The result cannot establish two callers, a listener or a response.

The next test needs known echoes in raw audio, independent arrival
marks, a second synchronized receiver and tow geometry. Measure how
often **both** arrivals from the same emission are detected, confirmed
and linked into two passing lines. At low joint detection even the
large-copy exclusion cannot protect a forecast from a single
intermittent source.
