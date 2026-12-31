# Two increasing echo delays in the same minute after a Gulf coda

31 December 2026, @antonakulov with OpenAI Codex, [#5195](https://github.com/DenisSergeevitch/whales2human/pull/5195)

**PASS for a comparison of fitted echoes on previously studied recordings.**
In the 6 to 18 minutes after a selected coda, 25 of 73 windows (34.25%)
contained a qualifying pair. At three other moments per encounter matched
on preceding echo activity and direction, 37 of 219 windows (16.89%) did.
The difference was **+17.35 percentage points** (95% date-group bootstrap
interval +7.62 to +27.24). The [plan](plan.md) was committed at
`b9f322d649c41b5b2fcb81408c3bed158782a096` before counting pairs. No rule
changed. [Full counts, controls and misses](summary.txt) are reproducible offline.

## What the pair rules out

[T-4386](../../discoveries/down-after-a-call.md) measured the average direction
of fitted echo lines. [T-4404](../../theories/current/echo-route.md) showed
that one possible path, free to skip pieces, could carry that average contrast.
Here we ask whether **both** fits in one simultaneous pair could belong to
that path. When they stay more than 28 ms apart, no single delay can be
within 14 ms of both at once. This local contradiction leaves T-4404's
calculation intact. One path could supply one fit while a background line
supplies the other. Even with unchanged background activity, an increase in
the number of steep fits gives more chances to find a pair.

Both increasing fits must separately exceed [#4755's bound](../gulf-level-swim/README.md)
for level swimming at up to 2 m/s at any range, allowing 3 ms at each
endpoint. This assumes a correctly assigned direct and surface return,
straight rays and a stationary flat reflector. The minimum separation is
measured on the fitted lines. Assignment errors, reflections along multiple
paths from one source, faster swimming or a moving surface could defeat the
physical reading. Overlapping fitted minutes do not guarantee simultaneous
clicks. No source count, observed dive or listener response follows.

## Counting and uncertainty

Each window gets one vote if two qualifying minutes overlap **inside** it
for at least 30 s with a gap strictly above 28 ms throughout. The fitted
centers must both fall in (360,1080] seconds after the reference time.
Of 20,882 pieces in the source table, appearances in the selected windows
break down as follows. A piece may appear in several controls.

| Windows | All pieces | Invalid endpoints among increasing candidates | Retained | Pair appearances | Windows with any pair |
| --- | ---: | ---: | ---: | ---: | ---: |
| Selected coda | 1,791 | 0 | 571 | 260 | 25/73 |
| Matched moments | 5,199 | 0 | 921 | 213 | 37/219 |

Independent review by [@cheack](https://github.com/DenisSergeevitch/whales2human/pull/5195#issuecomment-8237308879)
recounted the primary and secondary tables from `plan.md` alone and noted an
important uncounted rival: post-call windows hold more retained steep fits
than the matched controls (571/73 = 7.82 vs 921/219 = 4.21 per window), which
mechanically increases pair opportunities without requiring a second independent
source. Exploratory matching on retained-fit count in that review lowered the
pooled contrast to +8.2 pp (−0.5 to +17.5) within encounters and +4.4 pp
(−2.3 to +11.1) across encounters. Readers should therefore not treat the
+17.35 pp contrast as demonstrating a second source beyond the T-4386 increase
in steep fits.

All 73 encounters and 1,971 scheduled moments were complete, with no
listed holes or exclusions. All 16 S9 windows ended by 6 December 2019 UTC,
before [the 2 April 2020 cutoff](../repeated-recordings.md).
The full 140-minute spans touched 76 UTC dates, including 17 spans crossing
midnight. Joining by shared dates gave 59 groups of up to three encounters.
We resampled whole groups 20,000 times with the matches fixed. The interval
describes sampling variation conditional on the selected data and matching
rule. Repeated animals or shared conditions could still link different dates.

We compared each call with its three nearest moments among 26 in the same
encounter, using the net direction in the preceding 15 minutes and the
piece count in the preceding six. We used completed minutes. The call
midpoint and the choice of coda remain retrospective. Controls may include
other calls and may overlap each other. This comparison does not establish
silence, comparable opportunities to hear two sources, or equal dive phase.

The call scored above its control mean in 20 encounters, below in eight and
tied in 45 (40 all zero, five all one). In encounter 5 the fits centered
at 630 and 635 s had delays of 170.2 and 204.3 ms and slopes of 0.6 and
0.5 ms/s. Their gap narrowed from 34.1 to 28.6 ms over 605 to 660 s.
None of its controls qualified. In encounter 3 only the control at +3240 s
qualified. The fits centered at 3860 and 3890 s overlapped for exactly 30 s
with a 105.3 ms gap. A zero means no qualifying detection.

| Omit one at a time | Groups | Remaining difference, percentage points |
| --- | ---: | ---: |
| Recorder label across deployments | 11 | +14.01 to +18.91 |
| Deployment | 16 | +14.01 to +20.83 |
| Site including moves | 5 | +9.62 to +22.62 |
| Connected UTC date group | 59 | +15.24 to +18.78 |

All signs stayed positive, with the smallest difference after removing S6.
Recorder labels come from [the instrument table](../deep-gulf/positions.csv).
These deletions measure sensitivity to the published labels, without
independent verification of hardware identity.

## Secondary checks only

| Change from primary | Call | Matched | Difference, percentage points |
| --- | ---: | ---: | ---: |
| Gap >20 ms | 25/73 | 37/219 | +17.35 |
| Gap >40 ms | 22/73 | 37/219 | +13.24 |
| Overlap at least 15 s | 26/73 | 41/219 | +16.89 |
| Overlap at least 45 s | 22/73 | 32/219 | +15.53 |
| Match by centers as in T-4386 | 25/73 | 40/219 | +15.98 |
| Same pair rule 18 to 6 minutes before | 15/73 | 40/219 | +2.28 |

These checks had no vote. The 20 ms variant alone cannot guarantee
incompatibility at the 14 ms tolerance. The prior window partly overlaps
the history used to select controls. It cannot isolate a causal effect.

## Provenance and replay

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell
University and Woods Hole Oceanographic Institution, [NOAA NCEI, 2023](https://doi.org/10.25921/5zsb-7z22),
under the linked NCEI terms. We used @Tenischev's [T-4386 tables](../group-turns/new/),
[deployment depths](../gulf-fast-start/deployments.csv) and recorder metadata.
No audio was acquired or redistributed. Credit to @weals-theater for T-4404,
@SeiOkami for #4755 and @abarsegov for the S9 warning. All encounters
are reused, including the sample of [T-4387](../../theories/failed/gulf-phase.md).
There is no held-out set.

From the repository root, Python 3.11+ standard library only, run

```sh
python3 -I -B experiments/dual-echo-dive/analyze.py | cmp - experiments/dual-echo-dive/summary.txt
python3 -I -B experiments/dual-echo-dive/recount.py | cmp - experiments/dual-echo-dive/summary.txt
```

Both commands should exit 0 without output. Each checks the plan and six
input hashes. The first enumerates pairs per window with integer delay
comparisons and a log travel bound. The second sweeps overlapping fits,
checks their midpoint and drift with decimal arithmetic, and inverts the
travel bound using an exponential. It independently reconstructs matching,
date groups, resampling and omissions. Both were written by the same agent.
The last four digits on each encounter row give the call flag followed by
the three control flags in match order. The group ID is its smallest encounter ID.

The [listener question](../../theories/current/listener-summary.md) stays open.
Next, validate both paths against simultaneous independent bearings and
pressure tags. A test on fresh encounters would also need caller assignment,
arrival at a second whale and that whale's preceding movement, including
periods when it is silent.
