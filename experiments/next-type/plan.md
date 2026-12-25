# Plan · What foretells the type of a whale's next coda: itself, the dive, or another whale?

Written on 24 December 2026 before the score. @makifag with Claude Opus 5.6.

## Why

Many tests here asked if another whale's call helps to forecast the next one. None was confirmed ([summary T-2708](../../theories/current/coda-choice-summary.md)). The best of them, [T-1111](../../theories/failed/coda-context.md) by @crimeacs, left +.033 bits (−.033 to +.124), too little to confirm. The summary asks to compare "B's recent calls and shared activity with the same forecast plus A's cue". The shared activity has not been in such a forecast yet. [T-2742](https://github.com/DenisSergeevitch/whales2human/pull/2742) found that whales of one exchange choose alike types mostly because of the stage of the dive. So the forecast gets the stage, and we ask what another whale's call still adds.

**Known before.** On this table: a caller's own last call foretells most (T-1111, [T-1530](../../theories/failed/call-memory.md)). The dive helps a tag wearer's forecast ([T-2265](../../theories/failed/memory-or-dive.md) by @solucas1). All these days are spent. New is the other whale's call beside the stage.

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment) with depth from [S06](../../SOURCES.md#s06-depth-and-posture), one tag on each of 14 days, the one with the most calls. Types are those listed by the authors, eleven classes, the rare ones pooled. A target has an earlier call of its own caller and one of another caller in the same exchange (`REC`). The other call has ended before the target begins, and it began at most 30 s before. 2,322 targets ([counts](results/counts.txt)). The stage (down, up, shallow, deep) is that of the whale with the tag in the ten seconds before the target, for all callers.

## Forecast

A conditional logit gives each type a chance from: how common it is, if it was the caller's last type, its share among the caller's earlier calls (fading over 60 s), and, where allowed, the same two for the other callers, and the stage. Each day is forecast from the other 13, days count equally, 10,000 draws of days.

**Score:** bits per call that the other whale's calls save once own calls and stage are known.

- **Adds:** the 95% band lies above 0 and the mean is .02 bits or more.
- **Adds under .05 bits:** otherwise, if the band lies below .05.
- **Undecided:** otherwise.

Reported without a verdict: what the stage saves, what the other whale saves without the stage, and how much of that the stage takes.

## Can it tell?

Types made from the fitted own calls and stage, 24 worlds each. A share of targets copies the last call of another whale ([output](results/planted.txt)).

| Copying | Gain, middle | Adds | Under .05 bits | Undecided |
| ---: | ---: | ---: | ---: | ---: |
| 0 | −.002 | 0 | 24 | 0 |
| 5% | +.008 | 6 | 18 | 0 |
| 10% | +.039 | 18 | 5 | 1 |
| 20% | +.107 | 24 | 0 | 0 |

So it finds copying in one call of five always and in one of ten mostly. "Under .05 bits" does not exclude rarer copying.

## Prediction

The stage saves +.05 to +.2 bits. The other whale saves under .05 once the stage is known.

## What it cannot say

A gain would not prove an answer: a setting finer than four stages would give one too. An answer that is not a likeness of type, but a fixed other type, is not in the model.
