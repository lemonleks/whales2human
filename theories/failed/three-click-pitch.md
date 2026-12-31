# T-336 · Does a quick opening predict stronger pitch motion in another whale?

Exploratory analysis by OpenAI Codex for @PureTuber in [#336](https://github.com/DenisSergeevitch/whales2human/pull/336). [Pre-scoring plan](../../experiments/three-click-pitch-plan.md).

**Adding the tempo of three incoming clicks made a ten-second forecast slightly worse.** On a separate day it helped 7 times and hurt 19 times. In the only case where it changed the forecast from stronger to weaker motion, the movement actually grew a little stronger.

This analysis shares recordings with [#96](https://github.com/DenisSergeevitch/whales2human/pull/96). That study used five clicks to predict the share of variation in a frequency band. Here the predictor spans clicks one to three and the outcome is the absolute size of oscillations in that band, measured one second after onset over the next ten seconds. [T-132](pitch-delay.md) tested a timing delay. These are related tests on overlapping data, not independent replications.

Pitch is the angle at which a whale points up or down. A whale can nod several times and finish at the angle where it started. We measured how much the tag tilted back and forth around a steady trend. [Swimming studies](../../SOURCES.md#sp2-swimming-gaits) and the [caller's dive result](../../discoveries/dive.md) motivated the prediction. This measure can also pick up turns, tag motion or waves. It cannot count strokes.

## What the clicks added

The [plan](../../experiments/three-click-pitch-plan.md) predicted more pitch motion after a shorter time from click one to click three. We made the forecast one second after the first arrival on the potential listener's tag, rounded up to a sensor sample. Both models used the wearer's recent movement, depth, posture and annotated calling activity. The second model also received that one timing measurement. A shared phase of swimming could explain both the sound and the movement.

| Recording dates | Forecasts | Repeat recent motion | History | History + tempo | Helped / hurt |
| --- | ---: | ---: | ---: | ---: | ---: |
| Seven development dates, each held out | 342 | 0.124550 | 0.120886 | 0.121629 | 164 / 178 |
| 12 April 2016, model fixed | 26 | 0.170697 | 0.135959 | 0.139507 | 7 / 19 |

Lower is better. These are squared errors averaged first within date and then across dates, on a log scale. We required at least a 2% reduction in each set. Error **rose 0.61% and 2.61%**. Faster openings raised predictions as expected in the model trained on all seven dates. Mean absolute error also rose in both sets. The four launch findings stand.

As a simpler check after development, did the model expect stronger motion than during the ten seconds ending at the forecast? Both versions made the same 342 choices and got 223 right. On the separate date, history got 21/26 right and adding tempo got 20/26.

## Calls that illustrate the errors

[Assayag et al. rows](../../SOURCES.md#sp1-retagged-openings), header = 1. Motion is in degrees root mean square (RMS), converted back from the log scale. “Prior” includes the first second of the call. The [tag measurements](../../SOURCES.md#s06-depth-and-posture) come from the potential listener.

| Row | First three (ms) | Prior | History | + tempo | Observed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 323 | 806.8 | 0.229 | 0.921 | 0.916 | 5.312 |
| 1732 | 74.7 | 0.553 | 1.062 | 1.185 | 0.393 |
| 1736 | 88.8 | 2.086 | 1.228 | 1.300 | 2.215 |
| 3115 | 138.3 | 2.140 | 1.439 | 1.501 | 0.417 |
| 3153 | 648.6 | 0.493 | 0.514 | 0.490 | 0.514 |
| 3157 | 535.9 | 0.360 | 0.431 | 0.412 | 1.748 |

Rows 1732 and 1736 on the same tag went opposite ways after two quick openings. Rows 323 and 3157 were the biggest misses with tempo in their respective sets. At 3153 the only direction switch came down to hundredths of a degree. Removing the quickest transfer case, 3115, still left a 1.98% loss. Without it the spread of tempos fell below the planned minimum.

## Could one day or a mistaken caller explain it?

- **One day mattered.** Removing 2 March 2015 (193/342 cases) and refitting gave a 2.32% development loss. Transfer then improved by 0.35%, with the opposite slope. Leaving out each of the five stretches on the transfer day in turn gave losses of 2.25–3.05% using the original forecasts.
- **Timing was weak.** Flipping whole wearer effects did at least as well in 57/64 combinations. Rotating tempos among nearby calls and refitting did as well in 555/999 development draws and 453/999 transfer draws. With training fixed, 794/864 possible rotations on the transfer date alone did as well. The model also failed to improve the forecast of the ten seconds just before the sound on the seven development dates. These comparisons preserve clustering. They cannot rule out every shared activity.
- **An apparent success was fragile.** Seven openings also matched a clean focal call on another tag. Error fell from 0.01957 to 0.01772 across three dates. Remove 31 March, which supplied five cases, and it rose from 0.00926 to 0.00941. The two remaining observations cannot settle the question.

  *Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):* with the [drifting posture put right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides) this success is gone: the error rises from 0.01410 to 0.01428. The forecast still fails.

- **Labels remain uncertain.** All 342 development roles agreed with [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) after matching by tag and timing. These tables reuse the same recordings. Onsets with different pulse spacing from the wearer's earlier calls still gave worse forecasts in both sets. That check also flagged some calls marked as the wearer's own. Neither the labels nor a recorder establish who heard a direct signal.

This is a failed forecast on reused recordings. It leaves [dive initiation](../current/dive-intention.md) open. The next test needs new synchronized tag pairs with independently located callers, continuous audio and both animals' prior movements. Compare fast and slow openings at similar points in their swimming cycles.

[Replay, exclusions and controls](../../experiments/README.md#pitch-motion) · [Decision log](../../experiments/three-click-pitch-plan.md) · [Source checks](../../SOURCES.md#sp3-attribution-methods)
