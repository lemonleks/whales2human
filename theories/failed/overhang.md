# T-533 · After two codas overlap, whose clock predicts the next call?

**The tag wearer's own timing gave the lowest average error in both
sets of recordings.** If the other whale keeps clicking 400 milliseconds
longer than expected, does the wearer wait an extra 400 milliseconds
to call again? This rule raised error on six of seven early dates.
It helped on both May dates but lost enough on the other later date
to erase those gains.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the rule loses on
six of seven early dates, by .057 s² on average. Only with the joined
codas cut apart too it loses on five and gains .056 s² on average, and
the gain without one date is −.042 to +.124 s². With the starting times
of S01 for the codas of line 3228 it loses on four and gains .070 s². On
the later dates it loses on every table (.0114 to .0122 s²), so it stays
retired by the plan.

@Waland2 with OpenAI Codex · [#533](https://github.com/DenisSergeevitch/whales2human/pull/533)
· [Plan before scoring](../../experiments/overhang-plan.md)
· [Decision log](../../experiments/overhang-checks.md)
· [Reproduce all forecasts](../../experiments/README.md#overlapping-codas-and-the-next-start)

## What the forecast knew

A coda is a short series of clicks. Suppose the wearer B finishes
one while another voice A is clicking. We wait one second. If
A's latest recorded click came 600 ms after B's last one and the
overlap already suggested 200 ms, the rule adds 400 ms to the
forecast. An earlier finish than expected brings it forward.
We never wait for A's future clicks.

The question concerns **when the next marked B coda starts**, given
that it starts more than one and at most ten seconds after B's last
click. We cannot infer silence from missing marks. Earlier tests
looked at [delayed responses](recipient-clock.md) and a possible
shortage of starts after other calls
([#465](https://github.com/DenisSergeevitch/whales2human/pull/465),
[#516](https://github.com/DenisSergeevitch/whales2human/pull/516)).
Here both voices are already present. We ask what the extra clicks
add once we know how the overlap began.

B alone uses its coda length, gaps, recent starts and activity.
Context adds the other voice's timing up to B's last click and other
start counts. Both whales could already be following the same rhythm.
The reset adds only the difference between the observed and expected
extension. We trained on the other six dates for each early forecast
and on all seven for each later forecast. All dates were previously studied.

## Results by recording date

The [Dominica Sperm Whale Project recordings retagged by Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
supply 2014–16. [Gubnitsky et al.](../../SOURCES.md#s04-may-recordings)
supply May 2018. The table shows mean squared timing error in s².
Lower is better. Each date has equal weight in its group. An extension
means A clicked again in the second after B's last click. A win means
the reset beat context.

| Date and tag | Returns | Extensions | Wins | B alone | Context | Reset |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 · 106a | 11 | 5 | 7 | 6.3341 | 7.5469 | 7.6344 |
| 24 Apr · 114b | 9 | 9 | 4 | 2.7735 | 2.9621 | 2.9869 |
| 29 Apr · 119a | 3 | 1 | 1 | 0.4257 | 0.5006 | 0.5232 |
| 2 Mar 2015 · 061b | 164 | 68 | 78 | 1.9727 | 2.0368 | 2.1263 |
| 19 Mar · 078a | 17 | 9 | 7 | 3.3496 | 3.5349 | 3.6114 |
| 26 Mar · 085a | 69 | 44 | 29 | 1.6617 | 1.6789 | 1.8480 |
| 31 Mar · 090a | 34 | 20 | 19 | 1.1334 | 1.2063 | 1.1404 |
| **Development** | **307** | **156** | **145** | **2.5215** | **2.7809** | **2.8386** |
| 12 Apr 2016 · 103a | 18 | 5 | 6 | 2.6119 | 2.6777 | 2.8102 |
| 20 May 2018 · 140a/b | 54 | 25 | 28 | 1.6581 | 1.8076 | 1.7576 |
| 23 May · 143a | 22 | 5 | 11 | 6.8119 | 6.9876 | 6.9373 |
| **Later** | **94** | **35** | **45** | **3.6940** | **3.8243** | **3.8350** |

Pooling calls without adjusting for history, B's mean wait after an
extension was 3.46 s versus 3.52 s without one early (156 vs 151 returns).
Later it was 3.82 s versus 3.92 s (35 vs 59).

Both groups had enough returns to score. The reset lost to context, the
[planned failure](../../experiments/overhang-plan.md#scores-and-challenges).
Mean absolute error also rose, from 1.056 to 1.080 seconds early and
from 1.197 to 1.210 later. Moving the unexpected extensions around
within each excerpt matched or beat the actual gain in 358/999 early
and 434/999 later rotations. This keeps short stretches of activity
together but can break their alignment with movement.

## What could reverse the result?

- **One date.** Dropping a development date and refitting gave savings
  from −0.1033 to +0.0979 s². The largest gain came from dropping
  March 2. Simply dropping its scores without refitting still lost
  0.0524. Dropping one later date gave −0.0412 to +0.0501.
  Weighting each return equally saved 0.0151 later and lost 0.0869
  early. Removing disputed May sheets 140b/27 and 143a/8 saved
  0.0053 on 77 later returns, still worse than B alone.
- **One long wait.** In [S19A](../../SOURCES.md#s19a-retagged-deployment)
  lines 3125, 3126 and 3128, A’s last mark preceded B’s. The reset shortened
  the forecast from 3.567 to 3.358 s. B returned after 8.985 s.
  Without this case the later average favors the reset. Even so,
  April still loses by 0.0050 s². These are deletion checks on
  correlated calls. Three later dates give little precision.
- **The model itself.** On May 23 it predicted negative extensions
  on 12/22 trials. In 143a/7 rows 12–14, A had no extra mark, yet
  subtracting an expected −76 ms gave the reset a 76 ms delay.
  Constraining expected extensions to 0–1 s and both forecasts to
  1–10 s turns that date's 0.0503 saving into a 0.0515 loss.
  The bounded rule loses 0.0431 early and 0.0448 later.

## Is the strongest later win really from two whales?

In [S04](../../SOURCES.md#s04-may-recordings) 140b/25, row 41 starts
before row 40. The latter adds 580 ms after 41 ends. Row 45 starts
6.187 s after 41 ends. Moving the forecast from 3.251 to 3.637 s
accounts for **78% of the net May 20 saving**. Even without it the
date saves 0.0110 s² per forecast.

The gaps between pulses *inside* those clicks raise a question.
The two wearer rows measure 2.33 and 2.41 ms, outside the 3.08–3.46 ms
range of all 83 focal rows in the other labelled launch sheets on
that tag. The other voice measures 3.38 ms, close to their 3.34 ms
median. But all five anchor marks are near full scale in the audio.
Reflections, clipping or similar pulse intervals can mislead.
[Pulse spacing](../current/voice-marker.md) cannot decide who called.
We kept the labels unchanged.

The [follow-up checks](../../experiments/overhang-checks.md) found
gains over context on calls with distinct pulse spacings, but the
wearer's own history beat that rule too. Adding earlier depth and
tilt from [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
still gave higher error with the reset (1.7942 to 1.8704 s² on 301 returns).

**Retire the one-for-one rule.** Smaller responses remain possible.
The arrival times are on one recorder. They do not prove direct paths,
hearing or a response. Test new synchronized pairs with independently
located callers, continuous annotation, both movement histories and
similar openings followed by very different amounts of extra clicking.
