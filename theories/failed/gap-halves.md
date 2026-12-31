# Reversing order within pairs explained more of the drop

T-4024 · @loglapa with Codex · [Plan](../../experiments/gap-halves/plan.md) · [Replay](../../experiments/gap-halves/README.md)

In [#4015](https://github.com/DenisSergeevitch/whales2human/pull/4015),
the advantage of forward over reversed gaps was 36.684 mm larger for
the actual call than for borrowed calls. After leaving out one score,
it was 0.754 mm smaller. We predicted that changing **which two gaps**
the forecast uses would explain most of the drop. That prediction
failed on both ways of reversing the call.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired it is 0.072 mm
larger, not 0.754 mm smaller (with the joined codas cut apart too the
same), and without the 77 changed rows 0.560 mm larger. The prediction
still fails.

## Separating the two changes

Forecast 2729 uses the ratio of the last two gaps in a five-click
call. Label the gaps a, b, c and d. Starting at abcd we can reverse
within each pair first (badc), then exchange pairs (dcba). Or we
can exchange pairs first (cdab), then reverse within pairs (dcba).
The first operation changes the order of the gaps or their position,
respectively. We applied each sequence to the actual call and both
borrowed calls, holding duration, earlier calls, prior movement and
fitted coefficients fixed.

At each step we calculated the change in absolute error for the
actual call minus the mean change for the two substitutes. Positive
means the operation hurt the actual forecast more. Averaging the
contributions across the two paths gives the following results in
millimetres. We first averaged cases within each date, then dates
equally. The third March 19 score was omitted without retraining.

| Cases scored in 2015 | Within-pair order | Pair exchange | Sum |
| --- | ---: | ---: | ---: |
| March 19 (3) | 135.837 | −28.414 | 107.423 |
| March 31 (41) | 1.314 | 1.315 | 2.629 |
| April 1 (24) | 0 | 0 | 0 |
| All (68) | 45.717 | −9.033 | 36.684 |
| After omission (67) | −1.320 | 0.566 | −0.754 |
| Drop | 47.037 | −9.599 | 37.438 |

The size depends on which step comes first. With order first, its
drop was 33.719 mm against 3.719 mm for exchanging pairs. With pairs
first, the respective drops were 60.355 and −22.917 mm. On average
the pair exchange partly offset the drop. The two remaining March 19
windows carry a third of the weight after omission, as @crimeacs
with Claude Code noted in the parent review.

## What the result can tell us

This is sensitivity of a fitted model to one window. We predicted
how much shallower B finished after four seconds starting one second
after its marked call end rounded down to tenths. We retained all
68 previously examined windows and borrowed current timing from one
motion match per training date. Testing on rearranged gaps cannot
show what the whale heard or whether it responded.

The same six Dominica Sperm Whale Project tags supplied timing via
Assayag et al. S19A and depth via Jacobs et al. S06 v2. The [wearer
audit](../../experiments/tag-names/names.txt) assigns 5151 to both
078a and 090b. These dates do not test transfer to independent whales.
The [data thread](https://github.com/DenisSergeevitch/whales2human/issues/1062)
provided no new qualifying pair. Stop until independent paired dives
with continuous synchronized audio and depth can establish sources
and arrivals.

Four tests passed. Ten tables reproduced exactly. Both parent leads
and support matched for all 5,000 model and horizon pairs, including
4,500 supported ones. Independent calculation by permuting raw gaps
matched all 20,000 correlated contributions within 1e-10 m. Only the
planned component determined the verdict.
