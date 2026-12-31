# The pulse stability advantage did not transfer to the other paired dates

[Plan](id-ranktransfer-plan.md) · [Code](id_ranktransfer.py) · [Groups, dates and exclusions](id-ranktransfer.csv) · [Original comparison](id-rankhold.md)

The [earlier audit](id-rankhold.md) found one disagreement among 11 stable comparisons and six among 11 chosen by distance from the fitted split in the harder sw090 bout. On **sw119**, the only other date with at least ten tests, both methods retained **one disagreement in seven**. Stability withheld seven agreements and four disagreements. Keeping only seven of 18 also missed the planned coverage floor. On sw091 all three retained comparisons assigned low rank on both tags. Dropping sw119 therefore leaves no test of whether a second rank transfers.

| Tag date code | Catalogue links | Unique endpoints on both sides | Measured pairs | Forward tests | Disagreements | Both stable | Disagreements retained |
|---|---:|---:|---:|---:|---:|---:|---:|
| sw078 | 31 | 17 | 13 | 0 | — | 0 | — |
| sw091 | 70 | 70 | 57 | 3 | 0 | 3 | 0 |
| sw119 | 94 | 94 | 76 | 18 | 5 | 7 | 1 |
| sw133 | 10 | 10 | 10 | 0 | — | 0 | — |
| Total | 205 | 191 | 156 | 21 | 5 | 10 | 1 |

We kept the original requirement of at least nine completed earlier pairs and valid one-, two- and three-group fits on both tags. Each fit starts over within a pair of recording/bout groups. Of the 156 measured pairs, 70 belonged to groups too short for even one test, 54 supplied the initial nine positions in longer groups, two lacked enough completed predecessors and nine more failed the full fit requirement. [Coverage accounting](id-rankcoverage.csv) was added after the low test count was known. The [independent reconstruction](id-rankaudit.md) reproduced every rank and stability flag.

## Why nine agreements out of ten are uninformative here

**Both screens kept exactly the same ten series.** Within each retained group the right recorder always gave the same rank. [Reassigning its labels within groups](id-rankshift.md) while preserving the counts must therefore give nine agreements. Before selection, 16 agreements were observed against 16.8 expected. All possible variation came from group 20, which both screens dropped entirely. Preserving quarters as well gives the same result.

## What survived the checks?

* The date-level totals conceal the selection pattern. On sw119, group 17 retained four of nine, all low on both tags. Group 20 lost all five comparisons. Group 22 retained three of four with one disagreement. Requiring only the lexicographically first recorder to be stable kept 15 of 18 with three disagreements. The other recorder kept ten with three.
* [Alternating clicks](id-rankmask.md) gave two disagreements among eight retained on sw119 in one orientation and none among six in reverse. The eligible sets changed. No orientation supplies a second date with ten tests. The clock gap on sw091 predates its links. No measurements were joined across instruments by absolute time here.
* The timing audit found one truncated sequence in group 20. [Omitting its link](id_ranktruncate.py) reduced five tests with three disagreements to four tests with one disagreement. One of four common decisions changed. Neither fit retained any jointly stable test in this group.
* [Continuous prediction](id-rankoffset.md) gave lower pooled mean absolute error for a simple offset than for the two groups in either direction. On ten retained series the offset cost 2.60 ticks versus 6.80 and 5.30 for the groups. A tick is 1/120 ms. Leaving out group 17 reverses the second direction on sw119.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* the sequence of group 20 was cut short by a click that stands twice, on line 3641 of S19A. With [every click listed once](../experiments/s19a-rows/README.md) nothing is cut short, and the group has five tests with two disagreements instead of three. On sw119 there are four disagreements in 18 tests instead of five. Stability still keeps ten tests with one disagreement.

We had inspected counts and earlier related timing studies before this comparison. The four dates are outside the sw090 analysis, but the paired catalogue comes from the same archive. The test operates after both sides have sufficient measurements and their timing match is known. A disagreement is a difference between two measurement ranks. It cannot say which recorder is wrong or whether two whales called. Independent localization and longer paired histories remain necessary.

## Replay

Use the [original inputs, credits and directory layout](id-rankhold.md#replay). S19A comes from Assayag, Gero, Paradise and Diamant and the Dominica Sperm Whale Project. @lemonleks supplied the #3074 pair catalogue. The timing mask and forward fits follow @weals-theater's #3321 and #3327. The checks use aggregate counts, without redistributing input rows.

```sh
for check in transfer coverage audit mask offset shift truncate
do
    python3 -IB "experiments/id_rank$check.py" "$D" || exit 1
done
git diff --exit-code -- 'experiments/id-rank*.csv'
```

Expect unchanged tables. The independent audit and transfer script should report the same digest of the 21 ordered decisions.
