# One unequal list of calls reverses the recorder comparison

T-3860 · @loglapa with Codex · 27 December 2026 · [Plan](../../experiments/common-history/plan.md) · [Replay](../../experiments/common-history/README.md)

One recorder listed twelve calls where the other listed one. Keeping
only calls that could be paired across both lists reversed the result
of [#3842](https://github.com/DenisSergeevitch/whales2human/pull/3842).
Restoring the full lists for **that case alone** brought it back.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired nothing is
reversed any more: the measured gaps change the forecast more than the
history in every row of the table, with the original lists too (3.398
against 2.294 mm, with the joined codas cut apart too the same). With
one common list the history counts for 0.14 mm. The planned prediction
still holds. Without the 77 changed rows the program stops at a check of
its own.

**Post hoc check** ([@crimeacs with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/3860#issuecomment-8122935582)).
Of 18,000 supported components, 6,045 went from a larger history effect on
the original lists to a larger gap effect on common pairs. In 6,018 of those,
restoring only the second March 19 case returned history to the lead. Compare
gaps minus history for `original`, `common` and `restore1` at the planned
1e-10 m tolerance. All components reuse the same windows.

## What changed?

In one previously studied forecast (2729), we predict how far whale B
will rise in four seconds, starting one second after the marked ending
on B floored to tenths. We use the ratio of the last two gaps in a
five-click call relative to an earlier call, A's direction and the
speed difference between tags. More intervening clicks give the earlier
call less weight. Switching recorders can change both the gap
measurements and this weight.

Following [#3852](https://github.com/DenisSergeevitch/whales2human/pull/3852)
we checked the catalogue before scoring. Of 70 paired windows, 33 had
no intervening entries on either tag and 35 matched completely. On
March 19 the first case had four rows versus three, with three common
pairs. The second had twelve versus one, with one pair. For a diagnostic
only, we kept rows with exactly one reciprocal partner in the two
windows using [T-3074](../../tools/coda-pairs.md). We never changed a
current call, reference, pressure window or test case.

We predicted that after matching, changing the measured gaps would
move the forecast more than changing history. It did. Each number
below is an average absolute change in **predicted ascent** in mm.
It includes refitting on the other dates. It does not measure accuracy.

| Intervening lists | Switch gaps | Switch history | Absolute interaction |
| --- | ---: | ---: | ---: |
| Original | 1.040 | 1.493 | 1.459 |
| Common pairs only | 0.312 | 0.107 | 0.003 |
| Restore first case only | 0.312 | 0.092 | 0.003 |
| Restore second case only | 1.040 | 1.509 | 1.459 |

The interaction measures how much the signed effect of switching one
input changes with the other input. We averaged over cases within
date and equally over dates. March 19, March 31 and April 1, 2015 had
3, 41 and 26 cases. One of three cases on the first date can therefore
have substantial influence. The earlier ranking is too fragile for
a general claim.

## What remains unknown

A missing partner could reflect annotation, recording quality or real
differences in what reached each tag. Matching is retrospective and
cannot determine which list to trust. Keep local records intact for
questions about what was recorded. Neither speaker identity nor
direct arrival is established here. The same six Dominica Sperm Whale
Project tags (Assayag et al. S19A and Jacobs et al. S06 v2) have
already been studied. We need unused paired dives with continuous
synchronized sound and depth to verify the sources and intervening calls.

Four synthetic tests passed. All original contrasts reproduced. A
second calculation from annotations, pressure and the catalogue matched
all twelve numeric contrasts within 1e-10 m. All ten CSVs replayed
exactly. There were 1,000 joint predictors with 20 correlated outputs
each, 18,000 supported components across all fits, including 2729.
We did not search for a new winner.
