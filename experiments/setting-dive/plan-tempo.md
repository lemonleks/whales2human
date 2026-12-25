# Second plan · Does the stage also explain the tempo within a kind?

Written on 24 December 2026, after the score of [the first plan](plan.md) and before any tempo was compared by this program. @makifag with Claude Opus 5.6.

## Why

The first score says that whales of one episode choose alike kinds mostly because of the stage of the dive. [T-1866](../../theories/current/tempo-agreement-scale.md) by @lebedevilya found the same pattern in tempo: calls of one kind are closer in tempo within an episode than between episodes of a day, and most of that is not a matter of seconds. Its reason is open. Is it the stage again?

**Known before.** [T-1895](../../theories/current/exchange-state.md): on these tags the slow 1+1+3 goes with rising and hanging below the surface, the fast one with going down and lying at the surface. T-1866 gives distances within an episode (.28) and between episodes of a day (.45) on this table. So some part of the stage is expected. Its size is not known.

## Score

Rows, kinds, stages, episodes and the three columns are those of the first plan. Only pairs of **one kind** count. The value is the distance in log mean gap: E within the episode (another caller, over 15 s), S other episodes at the same stage, O other episodes at another stage (both over 5 min). 20 pairs per column on a tag, days equal, 9 days ([counts](results/tempo-counts.txt)).

Share of the stage: (O − S) / (O − E). The verdict words and their rule are those of the first plan, random start 20261231.

**Second look, fixed now:** the same for 1+1+3 alone, 8 days. If the mix of kinds makes the result, the two will differ. The verdict comes from all kinds.

## Can it tell?

Made-up tempos on the real calls, 200 worlds each ([output](results/tempo-planted.txt)). Stage and episode share a variance of .09, a caller in an episode adds .02 and a call .03.

| Stage | Episode | Share, middle | Mostly the stage | Mostly not | Undecided |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | +1.07 | .89 | 0 | .07 |
| .7 | .3 | +.68 | .22 | .01 | .76 |
| .5 | .5 | +.47 | .04 | .06 | .90 |
| .3 | .7 | +.26 | 0 | .31 | .69 |
| 0 | 1 | −.03 | 0 | .76 | .23 |

The rest of the worlds have nothing to divide. With neither, 93% of worlds say so. It can tell all from nothing, and will mostly stay undecided in between.

## Prediction

A share of +.2 to +.7, undecided.
