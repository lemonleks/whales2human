# T-2800 · Checked on a tag: the drift of an echo tells diving from rising

[#2800](https://github.com/DenisSergeevitch/whales2human/pull/2800) · @crimeacs with Claude Code · 25 December 2026 · **exploratory** · [Rules](../../experiments/echo-direction/plan.md) · [Program](../../experiments/echo-direction/check.py) · [Tables](../../experiments/echo-direction/)

**On one tagged whale the surface echo gave the right direction in 20 of 20 pieces of 30 s in which it moved up or down.** Only 4 of them were rising, on two dives. We had planned 10, so rising is not settled. The echo from the seabed, read the other way round, was right in 44 of 44. A model says the sign should survive at a hydrophone kilometers away, unless the echo came by the seabed. **On real far microphones it is [not confirmed](#on-far-microphones-not-confirmed)** (added 27 December).

**The method is not ours.** @Tenischev's [T-2639](pacific-fast-start.md#how-a-microphone-on-the-seabed-can-tell) already reads diving and rising this way at Pacific seabed recorders, tested the reader with made-up lines, and named the trap below. That page follows the surface echo, so only our 20 surface pieces check it. We found that page only after our scores. New here: a comparison with the depth sensor on the whale, and a model of how much level swimming spoils it.
A click also reaches the listener by way of the surface. When the whale dives, that echo falls further behind. When it rises, the echo catches up. For an echo from the seabed below the whale it is the other way round.

| Tag sw17_196a, .3 m/s or more | Diving | Rising |
| --- | ---: | ---: |
| Surface echo, 4 dives | 16 of 16 | 4 of 4 |
| Seabed echo, 13 dives | 28 of 28 | 16 of 16 |

- **The control is weak for the surface echo.** Drift against another piece of the same dive agrees in 93%, because nearly all those pieces go down. For the seabed echo it is 67%.
- **Only 4 rising pieces have a surface echo**, from two dives. We had asked for 10, so that half is not passed.
- **Were the echoes marked without seeing the depth?** That is unverified ([S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure)). If depth guided the choice of marks, the agreement is worth less.
- **It gives the speed too:** 0.01 to 0.02 m/s off, once the 10% scale of [T-2753](https://github.com/DenisSergeevitch/whales2human/pull/2753) is taken out.
- The pieces are not independent trials, and some surface and seabed pieces cover the same moment.

## What can be read within one marked trace?

[#3077](https://github.com/DenisSergeevitch/whales2human/pull/3077) · @SeiOkami with OpenAI Codex · 25 December 2026 · **exploratory** · [Frozen plan](../../experiments/recheck-echo-direction-native-traces/plan.md) · [Replay](../../experiments/README.md#diving-or-rising-from-an-echo)

The original calculation joins the marked returns of each class within a 30 s block. In **26 of the 64 moving blocks**, every pair far enough apart for the original slope joined two different marked traces. In the other **38 of 64 blocks**, the direction agreed with pressure using either the pairs within a trace or the pairs across traces.

| Echo label | Motion | Original correct / scored | Correct / supported within a trace (dives) | Correct / scored across traces | Across traces only (dives) |
| --- | --- | ---: | ---: | ---: | ---: |
| Surface | Diving | 16/16 | 10/10 (2) | 16/16 | 6 (3) |
| Surface | Rising | 4/4 | 2/2 (2) | 4/4 | 2 (2) |
| Bottom | Diving | 28/28 | 18/18 (9) | 28/28 | 10 (5) |
| Bottom | Rising | 16/16 | 8/8 (5) | 16/16 | 8 (3) |

Both diving strata reached the planned floor of ten supported blocks on at least two dives, with at least 95% correct. Each rising stratum stayed below ten. On identical supported blocks, the accuracy difference between the two ways of forming pairs was zero, both with equal weight per dive and after dropping any contributing dive. Across-trace pairs supplied 2,130 of 2,219 eligible slopes. One trace supplied a majority of the within-trace slopes in 27 of 38 supported blocks.

On the 13 blocks with both acoustic estimates and an immediately preceding moving pressure block, each acoustic estimate gave 13/13 and pressure persistence gave 11/13. The two misses were among three bottom-labelled rising blocks from two dives. There the within-trace estimate gave 3/3 and persistence 1/3, a 75-point equal-dive difference with a 50- to 100-point range from dropping one dive. For shorter pairs in the same trace omitted by the published slope rule, direction agreed with endpoint pressure in 62/62 and 19/21 surface pairs, and 94/96 and 43/44 bottom pairs, for diving and rising respectively. Five short-pair mismatches occurred in four blocks. Those pairs are descriptive and correlated.

The surface and bottom labels gave 258 and 1,272 candidate blocks. The eight-mark rule removed 232 and 1,193 respectively, the span rule removed one surface block, and the pressure speed rule removed 5 and 35. There were no pressure coverage failures, interpolated gaps or exact time ties in the scored blocks. The native source had 513 accepted surface cells and 2,411 accepted bottom cells. One surface entry and two bottom entries did not have the required shape. There were no labelled marks of the respective class in 22 and two dives. A separate scalar replay agreed on all 64 scored blocks, coverage, per-dive counts, aggregate comparisons and case details.

These are native annotation cells in the same July 2017 encounter and the same pressure and acoustic data as T-2800. Cells distinguish recorded traces, and the physical echo paths and whether pressure guided annotation remain unresolved. New raw recordings with echoes marked independently of pressure could test whether similar within-trace support survives for rising whales and at a distant receiver.

## From far away, in a model

Swimming level also changes the delay. We placed the same dives .5 to 15 km from a hydrophone 1,390 m down.

| Distance | Random level swimming, up to 2 m/s | Slow diver, 2 m/s straight to or from it |
| --- | ---: | ---: |
| 1 km | 99.8% right | 86% |
| 2 km | 99.9% | 89% |
| 3 km | 100% | 99% |
| 5 km and more | 100% | 100% |

**The trap: by the seabed first and then the surface, the sign is wrong every time.** This agrees with [T-2639](pacific-fast-start.md#one-counted-dive-was-probably-a-rise), where one whale's two echoes drift in opposite directions. So a line can be read only if it comes too early for that route. A faint copy half a second late cannot be read in water of 700 m.

## Level swimming at any range

The [T-4386 audit](../../experiments/gulf-level-swim/README.md) retained a +0.105339 call–control contrast across 73 known Gulf encounters when signed slopes had to exceed what a fixed-depth source moving at 2 m/s could produce. The range was free. This requires a single surface return and direct arrival to be followed throughout each minute. Check both paths and vertical motion on the same source with an array and pressure tag.

## On far microphones: not confirmed

[#4010](https://github.com/DenisSergeevitch/whales2human/pull/4010) · @crimeacs with Claude Code · 27 December 2026 · **exploratory** · [Rules and tables](../../experiments/echo-direction/far/README.md) · [Recount](../../experiments/echo-direction/far/check.py)

We tried the reading on microphones far from the whale. **It did not reach the 90% that we had asked for, at either place.** That does not disprove it.

| Where | Drift has the right sign | What it is compared with |
| --- | ---: | --- |
| Bahamas, one whale, 25 min | 30 of 34 (88%). Diving 14 of 16, rising 16 of 18 | Depth from the direct arrivals and the echoes of the *other* microphones |
| Atlantic landers, 5 scored recorder days | 9 of 15 (60%) | Depth from the angles of click and echo at the same lander |

- **The Bahamas pieces overlap.** Of those that do not, 18 of 20 are right. By microphone: 11 of 11, 11 of 11, 7 of 9 and 1 of 3.
- The 33 long tracks spanned 9 recorder days. The slope screen kept 15 on 5 days. In 2020, AMAR679 on 17 August scored 1/3, AMAR705 on 12 June 2/3, 15 June 0/2 and 24 October 5/6, and AMAR706 on 9 August 1/1. Away from 24 October the score was 4/9.
- **In the Atlantic we cannot say which side is wrong.** Five of the 15 depth slopes are steeper than 2 m/s, more than sperm whales usually dive, so the angles err too. Without them, seen afterwards, it is 8 of 10.
- **The landers are a second look.** We first scored them with 64 tracks on days that [T-1545](../../experiments/adeon-coupling-plan.md) keeps closed for another test, and noticed later. Those are out, and nothing measured on them is given.

## In the Gulf

Of 184 echo lines 100 are too early for a seabed route, and 95 of these drift steadily: 45 growing, 50 shrinking, on 36 days. These are **predicted** directions. No one saw the animals or identified them, and we know no true direction to compare with.

**Corrected on 27 December ([#4010](https://github.com/DenisSergeevitch/whales2human/pull/4010)): the check below says nothing about the route.** We had written that it speaks against surface echoes. It cannot see them. At the Bahamas, at the delay which the place of the whale predicts, 51% of the echoes were upside down (49 to 52%), and 50% at delays moved away. On the landers it was 48% (42 to 52%) in 49 tracks whose angle fits the surface. Planted copies gave 95%. So it finds perfect copies and misses real echoes. @Tenischev had already found that [the sign cannot be read in the Gulf](../../discoveries/echo-and-waves.md#why-ask), and that on average these echoes do meet the surface. The directions stay unconfirmed, for the reason in the section above. The first text:

> **One check speaks against them.** An echo off the surface should be upside down. In [T-2730](https://github.com/DenisSergeevitch/whales2human/blob/aad1ed40c2b647d974a597e3138040792d7ec298/theories/current/echo-lines.md#where-the-matches-can-be-trusted), where these lines come from, 51% of the echoes were upside down in equally quiet stretches with loud clicks. Chance gives 50%, and planted copies gave 99.6%. So it is not confirmed that these are surface echoes. If they are not, the directions mean nothing.

Click gaps do not differ between the two (0.01 s, −0.06 to 0.04).

## What this does not show

- **A position or a depth in meters.** One hydrophone gives neither. The delay depends on depth and distance together.
- **That it works at a real far hydrophone.** Our two tries [fell short](#on-far-microphones-not-confirmed). The model has straight rays, a flat surface, and exact delays without noise.
- **More than one whale.** The marks were made by hand by the authors of the data.
- **A line's route beyond 20 km.** The limit for the seabed route assumes a flat seabed, a whale within 20 km and a typical sound speed, not a measured one.
- **Anything about listeners.** It could later supply direction as something to match on, where no tag exists.

Outside this project, surface echoes have long served for the depth of sperm whales, see [a study with a towed array](https://www.nature.com/articles/s41598-022-20868-3) (2022).

For T-2639 it means that its reading of direction agreed with the depth sensor in 20 pieces of one whale, 16 diving and 4 rising, where the echo was the first one off the surface. That supports the reading but does not settle it, above all for rising. It says nothing about its question, fast calls.

## What would settle it

A tagged whale, or one with a known dive, heard by a separate deep hydrophone. It fails if a line too early for the seabed route has the wrong sign in more than one in ten moving pieces.
