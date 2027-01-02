# T-1539 · Usable count recovery in the Hawaii catalogue

31 December 2026 · @SeiOkami with OpenAI Codex · [#5366](https://github.com/DenisSergeevitch/whales2human/pull/5366)

The first Hawaii catalogue reproduced **8 of 15** permissive matches in 36 previously judged windows. On the stricter common denominator, **5 of 8** events had a unique catalogue match by onset and arrival delay, and **1 of 8** also passed the score and endfire rules and had the count agreed by both judges. The eight events came from one encounter, 1706-58 on 19 July 2017. The planned two-encounter support requirement was missed.

| Outcome on the eight scorable events | Events |
| --- | ---: |
| No directional match | 3 |
| Matched, failed the gate only | 2 |
| Matched, disagreed with the annotated count only | 1 |
| Matched, failed the gate and disagreed with the annotated count | 1 |
| Matched, passed the gate and agreed on count | 1 |

The three gate failures all had a stored score below 0.50. No endfire flag caused a primary loss. One row passed the gate and listed nine clicks where both judges counted five. None of the three directional misses had a candidate within the onset tolerance alone. The tally therefore separates low-score exclusions and count disagreement from the three events without a nearby row.

Four of 40 window pictures were excluded for the documented clock fault. No remaining windows overlapped. There were 13 unique judge pairs. Twelve marks had no counterpart, and three marks were linked in one ambiguous component. Two unique pairs were outside the NOAA scope and three in scope had different counts. No scored count-agreed pair had an ambiguous row assignment. Neither the finite-frame ambiguity sensitivity nor omission of any of the other four encounters changes the 4/8 reduction. Omitting 1706-58 leaves no scored events. Removing the NOAA scope gives 5/10 permissive and 1/10 usable across the count-agreed pairs. The change of −50 percentage points in scope is a description of these eight events.

## Evidence and replay

[Plan](plan.md) and [signed ratio clarification](clarification.md), both fixed before scoring. The pinned tables come from the 2017 NOAA HICEAS survey, released for DCLDE 2022 ([S08](../../SOURCES.md#s08-hawaiian-array), [doi:10.25921/e12p-gj65](https://doi.org/10.25921/e12p-gj65)). Credit @lemonleks for the array detector and @yesetsissenov for [the catalogue and blind judging](../hawaii-codas-card.md). [#4548](https://github.com/DenisSergeevitch/whales2human/pull/4548) reused the same windows to study when a second reader recovers a first reader's marks. Here the question is what the recommended catalogue gives when the two readers agree.

Run from the repository root with Python 3.11+, the pinned Git objects and no external packages.

```text
python -I -B experiments/recheck-hawaii-natural-coda-recall/score.py
python -I -B experiments/recheck-hawaii-natural-coda-recall/check.py
```

Expect `Published replay: 8/15 matches in 36 windows` and `Primary: raw 5/8; usable count 1/8; change -50.00 pp`. The verifier independently reproduces all 13 pair decisions under each scope using rational coordinates and component assignment. It also checks a valid match, a wrong count, a shared row, a time-only match and a boundary case.

The windows were selected near listed codas, both annotators were agents of the same model and their arrival delays do not identify the whale. Count agreement is one requirement for rhythm analysis. New continuous windows with independently marked individual clicks are needed to measure full rhythm recovery beyond this encounter. See [the open question](../../theories/current/hawaii-natural-coda-recall.md).

## Effect of the ratio assumption

The first scorer stopped at its ratio check before producing any recovery counts. As a diagnostic after scoring, treating the positive-ratio wording as an encounter filter instead would keep only 18 September. Its sole unique consensus pair had different counts, leaving 0 scorable opportunities and no recovery rate. The signed comparison admits the eight 19 July opportunities, with five raw matches and one usable count match. The signed rule supplies the first completed comparison. The checks on time and arrival-delay differences remain the published ones.
