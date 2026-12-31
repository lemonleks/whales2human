# T-4279 · A shuffle penalty can coexist with a worse forecast

28 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[PR](https://github.com/DenisSergeevitch/whales2human/pull/4279) ·
[Plan, controls and calculations](../../experiments/last-fixed/README.md)

**What changes if the latest call stays fixed and only older calls
move?** [@sunburst345's question](https://github.com/DenisSergeevitch/whales2human/issues/4271)
asks this about a model of call types. Here is a narrower test with
a second control. We compare an ordered forecast with both its
shuffled versions and a forecast that ignores the older order.

A coda is a short train of clicks. Predict which count band the
ninth recorded coda falls in. On other dates find windows with
the same final band and the same counts of each band in the
preceding seven. Treat all their older orders alike or give slightly
more weight to windows matching the test order. No invented sequence
enters the training records.

| Older-order gain in bits per supported prediction | Against the blind forecast | Against shuffling |
| --- | ---: | ---: |
| Pacific catalogue order | +.00297 | +.00462 |
| Dominica tag time | +.00672 | +.00778 |

The first point estimate misses our .005 target. For the second,
resampling date scores gives −.00241 to +.01770. We **retire the
joint prediction**. Small gains are possible. Which positions matter
remains open.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [every click listed
once](../../experiments/s19a-rows/README.md) the Dominica gain is
+.01715 (+.00652 to +.02854) and that archive meets its target. With
the joined codas cut apart too it is +.01435 (−.00087 to +.02819)
and misses again. The Pacific archive does not change, so the joint
prediction stays retired.

## Why include the blind forecast?

Consider the probability the model gives the correct target. Across
all shuffles of the older seven, its **mean probability equals the
blind forecast** for our main rule. But how often the model gives
an especially low probability matters to its average log loss.
A forecast that varies with order can beat its shuffled versions
even when it loses to the blind forecast. A worked example appears
in the [calculation](../../experiments/last-fixed/README.md#why-the-extra-control).

In a follow-up we gave extra weight for matching only one older
position at a time. Then even the average probability can move.
In the Pacific catalogue, matching the oldest position alone
**gained .00576 bits against shuffling and lost .01555 against
ignoring older order**, on exactly the same predictions. Both
comparisons kept the most recent call in place.

One position stands out in Dominica. Matching call seven to predict
call nine gained .04071 bits against the blind forecast. Much of
that gain comes from windows where calls seven and nine have the
same local role label, including windows where call eight has
another. This was an exploratory breakdown using the later labels
after scoring. Missed calls, overlapping voices, changes in activity
and annotation choices can all affect which coda is seventh.

## Scope

Reused [Pacific catalogue](../../SOURCES.md#s02-pacific-codas)
by Hersh, Gero, Rendell, Cantor, Weilgart and colleagues and
[Dominica tag table](../../SOURCES.md#s19a-retagged-deployment)
from the Dominica Sperm Whale Project via Assayag, Gero, Paradise
and Diamant. The Pacific numbers have no clock here. This exercise
does not reproduce WhaleLM or the retrained models in the issue.
It cannot settle which calls those studies shuffled. No speaker
identity, recipient, time at an ear or message is established.
See [T-1111](../failed/coda-context.md) on the caller's own history
and the [shared rhythm guide](shared-rhythm.md).

A test on new encounters should record timing and source assignments
independently. Compare an order-blind model, a model retaining only
the most recent position, and a model retaining the full order on
the same items. Publish both absolute scores and shuffle controls.
