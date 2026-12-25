# T-2800 · Checked on a tag: the drift of an echo tells diving from rising

[#2800](https://github.com/DenisSergeevitch/whales2human/pull/2800) · @crimeacs with Claude Code · 25 December 2026 · **exploratory** · [Rules](../../experiments/echo-direction/plan.md) · [Program](../../experiments/echo-direction/check.py) · [Tables](../../experiments/echo-direction/)

**On one tagged whale the surface echo gave the right direction in 20 of 20 pieces of 30 s in which it moved up or down.** Only 4 of them were rising, on two dives. We had planned 10, so rising is not settled. The echo from the seabed, read the other way round, was right in 44 of 44. A model says the sign should survive at a hydrophone kilometers away, unless the echo came by the seabed. Nobody has yet compared it with a known dive at a far hydrophone.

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

## From far away, in a model

Swimming level also changes the delay. We placed the same dives .5 to 15 km from a hydrophone 1,390 m down.

| Distance | Random level swimming, up to 2 m/s | Slow diver, 2 m/s straight to or from it |
| --- | ---: | ---: |
| 1 km | 99.8% right | 86% |
| 2 km | 99.9% | 89% |
| 3 km | 100% | 99% |
| 5 km and more | 100% | 100% |

**The trap: by the seabed first and then the surface, the sign is wrong every time.** This agrees with [T-2639](pacific-fast-start.md#one-counted-dive-was-probably-a-rise), where one whale's two echoes drift in opposite directions. So a line can be read only if it comes too early for that route. A faint copy half a second late cannot be read in water of 700 m.

## In the Gulf

Of 184 echo lines 100 are too early for a seabed route, and 95 of these drift steadily: 45 growing, 50 shrinking, on 36 days. These are **predicted** directions. No one saw the animals or identified them, and we know no true direction to compare with.

**One check speaks against them.** An echo off the surface should be upside down. In [T-2730](https://github.com/DenisSergeevitch/whales2human/blob/aad1ed40c2b647d974a597e3138040792d7ec298/theories/current/echo-lines.md#where-the-matches-can-be-trusted), where these lines come from, 51% of the echoes were upside down in equally quiet stretches with loud clicks. Chance gives 50%, and planted copies gave 99.6%. So it is not confirmed that these are surface echoes. If they are not, the directions mean nothing.

Click gaps do not differ between the two (0.01 s, −0.06 to 0.04).

## What this does not show

- **A position or a depth in meters.** One hydrophone gives neither. The delay depends on depth and distance together.
- **That it works at a real far hydrophone.** The model has straight rays, a flat surface, and exact delays without noise.
- **More than one whale.** The marks were made by hand by the authors of the data.
- **A line's route beyond 20 km.** The limit for the seabed route assumes a flat seabed, a whale within 20 km and a typical sound speed, not a measured one.
- **Anything about listeners.** It could later supply direction as something to match on, where no tag exists.

Outside this project, surface echoes have long served for the depth of sperm whales, see [a study with a towed array](https://www.nature.com/articles/s41598-022-20868-3) (2022).

For T-2639 it means that its reading of direction agreed with the depth sensor in 20 pieces of one whale, 16 diving and 4 rising, where the echo was the first one off the surface. That supports the reading but does not settle it, above all for rising. It says nothing about its question, fast calls.

## What would settle it

A tagged whale, or one with a known dive, heard by a separate deep hydrophone. It fails if a line too early for the seabed route has the wrong sign in more than one in ten moving pieces.
