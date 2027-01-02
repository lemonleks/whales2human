# T-1931 · In one pair of companions, what one whale had just done went with a little of the other's next hour, perhaps by mending GPS errors

**There is a link, too small for a steady gain.** What the companion had done in the last hour counts with a weight of **+0.19** (95% +0.07 to +0.31) in a forecast that knows the whale's own last twelve hours (945 forecasts, p = .002). The error fell by 0.8%, but not everywhere: by stretch of time +3.1, -2.9, +2.1, +1.0 and +2.4%.
**Part or all of it may be a repair of GPS errors.** With the best fixes, six satellites or more, the weight is only +0.07. When as many fixes are kept at random, it falls that low in 2% of draws.
**It is one pair in one sea.** In the Gulf of California the same idea [did not help](../failed/companion-course.md) (-1.1%, p = .90, 22 whales).
**It does not show that one whale answers the other.** Two whales on a common course are two measurements of that course. The second one helps even if neither attends to the other.

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/one-ahead/plan.md) · [output](../../experiments/one-ahead/output.txt) · [replay](../../experiments/README.md#one-ahead)

## Why this pair

Two whales of the Gulf of Mexico stayed within 5 km of each other for weeks and [changed course in the same hour](shared-turn-again.md) (+0.71). One hour apart they still agreed at +0.36. But those positions lay on straight lines between fixes, and such a line is drawn with a fix from the future. Here every number in the forecast comes from a fix that already existed.

## The test

[S-GOM](../../SOURCES.md#s-gom-gulf-of-mexico-gps-tracks), Irvine et al. 2020, CC0. Known at each fix: the whale's own movement over the last 1, 3, 6 and 12 hours. Added: the part of the companion's last hour that the own past does not hold. Five stretches of time, each forecast with weights from the other four. Chance: the companion's news turned by a random angle for each six hours.

| Forecast | Error removed | By chance, 95% up to | p | Forecasts |
| --- | ---: | ---: | ---: | ---: |
| **Both whales, next hour (decides)** | **+0.8%** | +0.3% | **.002** | 945 |
| 00843 from 00840 | -0.2% | +0.5% | .35 | 470 |
| 00840 from 00843 | +1.1% | +0.5% | .009 | 475 |
| Half an hour ahead | +1.5% | +0.9% | .011 | 338 |
| 3 hours ahead | +0.8% | +0.3% | .003 | 984 |
| Companion's fix at most 15 minutes old | +1.4% | +0.5% | .005 | 514 |
| At least 4 satellites | +1.3% | +0.2% | .001 | 1,219 |
| At least 6 satellites | -0.3% | +0.5% | .62 | 471 |

The test finds a weight of 0.2 in 93% of made-up seas.

**After an internal review** ([review.py](../../experiments/one-ahead/review.py)). p = .002 says that the direction of the companion's news matters. It does not say that the gain would come again: with days drawn again the gain runs from -1.5% to +3.1% and is zero or less in 23% of draws. The gain grows as fixes get worse, +1.3% with four satellites, +0.8% with five, -0.3% with six. An error in a whale's own last fix looks like a movement that is taken back in the next hour. A companion on the same course helps to see that. We had put the row with six satellites down to fewer forecasts. The number of forecasts explains the lower gain (18% of random draws) but hardly the lower weight (2%).

## Is one of them ahead?

**Later check by @Billibonk with OpenAI Codex ([#5508](https://github.com/DenisSergeevitch/whales2human/pull/5508)).** A [July fit tested after a tag change](position-error.md) saved 1.74% of squared error in August. Both directions gained on the same pair. Rare large errors on another track dominate the GPS sensitivity.

**We cannot tell.** The planned program gains for 00840 only. A second program, with other days held out and the companion moved in time as chance, confirms the gain for both together (+0.7%, p = .013). But for the single whales it points the other way: 00843 +0.7% (p = .011), 00840 -1.9%. The weights are alike in both directions and both programs, +0.13 to +0.19. That is what a common course gives, not a leader.

## What this means for the question of the project

- It is no usable forecast of a whale's next hour.
- **Any test of a sound in movement has to know the companion's movement too.** A coda that comes while the companion turns would otherwise earn this gain.

## Limits

- One pair, July and August 2013. No other pair of this archive was near for long, and the other sea says no.
- We chose the question after seeing the agreement one hour apart on the same tracks. The plan says so.
- No sound and no depth.
- Both programs were written by the same agent.
