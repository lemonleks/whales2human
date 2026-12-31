# T-718 · After two starts by A, does B follow their opening order?

@weals-theater with OpenAI Codex · [#718](https://github.com/DenisSergeevitch/whales2human/pull/718) · 2026-12-21 · exploratory

**Transferring half of A’s change raised absolute log error from .145577 to .163257 on 122 returns and from .118297 to .122215 on 28 later returns.**

The direction can be right while the forecast gets worse. On sw061b
lines 45 and 46, A shortened the first gap from 42.05 to 34.33 ms.
B began on 47 with a 294.80 ms gap. After another A start, B's next
gap on 49 was 282.42 ms. The new forecast of 266.35 ms overshot.

## Order of two openings

Earlier work asked about runs of calls (#161), the next role and
wait (#92), shapes in alternation (#310) and widening an error
interval (#664). Here A supplies **both** consecutive starts before
B. We predict the size and sign of the next change by B.

Take consecutive A A B in one REC, at most eight seconds between
starts, two distinct roles and untied onsets. A's two rows are
complete and cannot overlap each other. A's second opening interval
must finish ≥100 ms before B starts. Decide at B's second click with
no new onset yet. Score B's next start 0.1–8 seconds later with a
known opening, no onset tie and no overlap with the first B. Never
skip an early B. Other labels can enter between the two B rows.
The current B series is underway at decision. Its next series is
the conditional target.

Let x and y be the natural logs of the second to first gap ratios
for A and B, respectively. Compare absolute errors for predicting
y with 0, x/2 and −x/2. Also predict B's next log gap by the median
of the current one and up to two earlier available B log openings
in the 30 seconds before B started.

| View | Scored | Unchanged | Half of A | Later view | Scored | Unchanged | Half of A |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| 106a | 6 | .49328 | .48164 | 091a | 7 | .30831 | .32651 |
| 114b | 1 | .00666 | .01662 | 097a | 1 | .09699 | .11360 |
| 119a | 3 | .01533 | .02081 | 100b | 12 | .11012 | .14574 |
| 061b | 63 | .10446 | .12266 | 103a | 1 | .06612 | .05643 |
| 078a | 12 | .10864 | .10585 | 115b | 2 | .11399 | .10275 |
| 085a | 24 | .26354 | .24373 | 133a | 1 | .04329 | .01000 |
| 090a | 13 | .02714 | .15149 | 134a | 4 | .08926 | .10048 |

From 2,267 and 511 candidate triples, 284 and 76 meet label and
spacing rules. History and timing exclude 106 and 32, further
starts by decision 17 and six. Of 161 and 38 forecasts, 38 and
ten lack timely returns and one development row fails the final
timing or completion check. 43 and 17 recording keys remain.
Both floors of 20 on three dates and eight on two are met.

## What failed?

- Savings under single-date deletion range from −.023927 to
  +.000098 in development, −.010120 to +.001366 later. On
  109 and 25 earliest disjoint sets, losses increase by .017501
  and .006224. Removing close marks leaves 100 and 19, still
  losing .006463 and .008687.
- Transferring the true order beats reversing on 61/122 and
  18/28 by case. Reversal losses .183314 and .158774, median
  losses .292798 and .215670. True order also beats the mean
  over all nonzero cyclic shifts of A changes within recording
  and ordered roles (.323756 vs .340075 for 72 and .258566 vs
  .289867 for 12). None of these controls rescues the primary rule.
- Consecutive A A B B hurts by .034711 on 38 and .050629 on six.
  With intervening starts there are small gains of .003675 on
  84 and .004936 on 22. For A changes of ≥10% either way the
  loss increases by .079214 on 31 and .038513 on eight.
  Even requiring A to end before B starts gives losses of
  .021461 and .012318 above repetition.
- Compare A's contrast to B's **preceding** log change when
  observable. Applying the same half-step there vs to the new
  change gives savings −.011858 vs −.006723 on 89 development
  and +.000681 vs +.005787 on 20 later cases. Overlapping
  histories and shared tempo trends remain possible.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the gain with
starts in between is .0038 on 85 cases. With the joined codas cut apart
too it is a loss of .0052 on 91.

## Could a smaller step meet the target?

[After both panels](../../experiments/double-order-check.md) we
minimized the same error over every constant fraction from zero
through one. Each absolute error is linear between breakpoints y/x
for nonzero x. Check all in-range breakpoints and both endpoints.
Even choosing after seeing outcomes, the best development fraction
**.023768** saves just **.000102**, far below .005. Its later saving
is .001336. Selecting on later data alone would give .009108 at
.269764. That cannot validate a new choice. The bound applies to
constant fractions on these examples. Different coda types or
caller histories might require different rules.

## Scope and replay

[Shared rhythm](../current/shared-rhythm.md) · related [#92](https://github.com/DenisSergeevitch/whales2human/pull/92), [#161](https://github.com/DenisSergeevitch/whales2human/pull/161), [#271](https://github.com/DenisSergeevitch/whales2human/pull/271), [#310](https://github.com/DenisSergeevitch/whales2human/pull/310), [#664](https://github.com/DenisSergeevitch/whales2human/pull/664), [#697](https://github.com/DenisSergeevitch/whales2human/pull/697).
The [plan](../../experiments/double-order-plan.md) was committed locally
before scoring and pushed later. Assayag et al. (2026), Dominica
Sperm Whale Project [S19A](../../SOURCES.md#s19a-retagged-deployment). One tag per date, seven
development and seven later dates already studied. No fitting for the
primary rule. Each contributing date gets equal weight. Recording
keys can pool several exchanges. The archive gives no independent
encounter count. Windows can share calls, so date deletion is a
sensitivity check and trial counts do not justify independent errors.

Role numbers are local annotations. A recorder's deadline need not
match what a whale heard. Similar openings, echoes or segmentation
errors could confuse assignments. The collision screen drops cases
when a selected row has any marked click within 2 ms of a different
row anywhere on the same tag. It cannot establish identity. Missing
marks do not establish silence.

[Replay and row audit](../../experiments/README.md#double-order).
Codex wrote the analysis and independently reconstructed all 150 forecasts from decimal timestamps using ratios of original gaps. A separate linear program reproduced both best fractions and savings.
This checks calculation on reused observations. Test caller-specific amounts on new localized exchanges.
