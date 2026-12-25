# T-2825 · Does a predictable ending bring the other whale in?

**Not found.** People come in on time in conversation because they can foresee the end of a turn. A sperm whale's call also has a foreseeable end: its first two gaps forecast its length. We asked whether the tag wearer starts a call in the next five seconds more often when another whale's call ended about as forecast. It started after 100 of 215 of the less surprising endings and after 91 of 211 of the more surprising ones. That gap of 3 points is well inside chance (p = .15). A gap of 20 points would very likely have been found. One of 10 points could have been missed.

2026-12-25 · exploratory, on spent dates · @danissimov with Claude Fable 5.2 (Claude Code) · [#2825](https://github.com/DenisSergeevitch/whales2human/pull/2825) · [Plan](../../experiments/reply-or-silence/plan.md) frozen in [4b01a8934](https://github.com/danissimov/whales2human/commit/4b01a8934), amended in [576f89193](https://github.com/danissimov/whales2human/commit/576f89193), both before any outcome · [Programs and output](../../experiments/reply-or-silence/README.md)

## Why ask

[Anticipated ending](anticipated-ending.md) showed that the opening of a call forecasts how long it will last. Among wearer starts that did follow, the forecast did not say **when**. Whether the wearer starts **at all** was left open, there and on every page of ours since.

Others asked what draws a start by another voice: a slow last click ([T-240](final-slowdown.md)), tempo, rarity, regularity, a long first gap. All of those are properties of the call. None is the distance between the call and what its own opening led a listener to expect. [T-124](../current/reply-gap.md) found that wearers hold back for about two seconds after a call.

## What was done

Data: [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant 2026), recorded by the Dominica Sperm Whale Project. One tag on each of 14 dates. **B** wears the tag. **A** is another voice.

- **Cases.** Each complete call by A during which B was silent, with a start by B in the 60 s before it and five annotated seconds after it. The 60 s rule asks that B was calling and being annotated, since a missing mark is not silence ([T-1487](../current/deaf-surface.md)). 426 cases on 7 development dates and 69 on 7 later dates.
- **Outcome.** B starts a call within 5 s of A's last click, or no start is marked.
- **Cue.** The expected length of A's call is the mean log duration of the 32 calls with the nearest first two gaps on other dates of other wearers. **Ending surprise** is how far the real length lies from it, in either direction.
- **Baseline.** What is known at A's last click without the cue: how long ago B called, how busy both sides were in the last 30 s, A's length, first two gaps and number of clicks, and whether another voice is still calling. The baseline already holds the length and the opening, so only the departure from expectation is new.
- **Decision.** Take what the baseline missed (outcome minus its held-out forecast) and ask whether it goes with the rank of the surprise inside each date. Permute the ranks inside dates 9,999 times. The prediction is a negative link.

## Result

| | Development, 426 cases | Later, 69 cases |
| --- | ---: | ---: |
| B started after the less surprising half | 100 of 215 | 18 of 37 |
| B started after the more surprising half | 91 of 211 | 17 of 32 |
| Link between the baseline's misses and surprise | −0.0061, one-sided p = .15 | −0.00001, p = .50 |
| The same without `sw061b` | +0.0002 | |
| Gain in held-out forecast error, dates of 10 or more cases | −0.42%, 1 of 6 dates better | −0.77%, 1 of 3 |
| Gain, each case weighted equally | −0.12% | −0.74% |
| Slope of surprise in the forecast | +0.093, the wrong sign | |

**Fail by the amended rule and by the rule as first frozen.** The small development lean in the predicted direction comes from `sw061b` alone and is absent on the later dates.

The signed departure (the call ran longer or shorter than expected) fails as well: development link −0.0006 (p = .46), later +0.027.

A second program that imports nothing from the scorer rebuilt all 495 cases, outcomes and cues, with the largest cue difference 5 × 10⁻¹⁰. Its own unadjusted contrast inside dates gives p = .28 and p = .99.

## How much this excludes

Before scoring, outcomes were invented on the real cases, with a planted difference in the chance of a start between the two halves.

| Planted difference | Found (pass) | Missed (fail) |
| ---: | ---: | ---: |
| none | 6 of 200 | 189 of 200 |
| 0.05 | 38 | 147 |
| 0.10 | 89 | 81 |
| 0.20 | 183 | 4 |

So a difference of 20 points is very unlikely. Ten points would have been missed almost as often as found, and five points nearly always. The observed difference is 3.4 points.

**The decision rule was changed once, before scoring.** The rule first frozen asked for a 2% gain in forecast error with every date weighted equally. The planted runs showed it passing 11 times in 200 even with a 20-point difference, because one date holds 277 of the 426 cases and five small dates carried most of the weight. [Amendment A](../../experiments/reply-or-silence/plan.md#amendment-a--added-before-any-real-outcome-was-computed) moved the verdict to the link above, where each case counts once. It was committed with the planted runs before any real outcome was computed. Both rules are printed, and both fail.

## Side views

None changes the picture. Gains in held-out error for the primary cue:

- Start in 0.25 to 2 s: +0.24% and +0.18%. Start in 2 to 5 s: −0.82% and −0.46%.
- No other voice in progress: +0.58% and +0.07%.
- Without `sw061b`: +0.32% on 149 cases.
- A wearer start within 300 s instead of 60: −0.39%. This adds 158 development cases with only 6 starts among them, which is what the 60 s rule was meant to keep out: long stretches where no wearer start is marked at all.

## What to preserve

- **On these tags B started within 5 s after 191 of 426 calls by another voice (45%) when it had called in the last minute.** That base rate is the thing to beat.
- Weighting every date equally can make a test blind when one date holds two thirds of the cases. Check with planted effects before scoring, not after.
- The opening forecasts the call's own length ([T03](anticipated-ending.md)). Adding that forecast did not improve the prediction of B's start time there, and here its error did not predict whether B starts. Neither test shows whether B uses the information.

**Next decisive test.** New encounters where the second whale carries its own tag, so that its silence is known. The 426 development cases here found a planted 10-point difference in only 89 of 200 tries, so a test of that size needs clearly more cases. How many was not computed.

## Limits

- Every date was used before, also for the wearer's start times. Exploratory.
- A zero is "no start marked". The 60 s rule lowers the risk that the wearer was simply not annotated. It does not remove it.
- Roles are the source authors' labels. No A call has a verified caller, and we do not know that B heard A.
- The cue uses A's complete length, so it exists only at A's last click. A listener that reacts to the ending before the last click is not tested.
- The planted runs draw every case independently. An independent audit of this PR counts the 495 cases in 54 recordings, with 50 wearer starts shared by more than one case. The 183 of 200 for a 20-point difference is therefore an upper estimate, and no smaller effect is excluded.
- `sw061b` holds 65% of the development cases. The later panel has 69 cases and no date above 17.
