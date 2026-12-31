# Agreement on three clicks can survive removal of the right answer

[Plan](prefix-plan.md) · [Code](prefix.py) · [Support](prefix-support.csv) · [Date counts](prefix.csv)

**Timing and pulse spacing agreed on 214 choices, 210 of them matching
the catalogue. After deleting the reference from every search the same
rule still issued 206 choices.** The latter total is over all 451 queries
and need not involve the same queries. Agreement alone is an unreliable
signal that the right answer is available.

The first three clicks of a coda gave two measurements. Timing compares
the relative arrival times of the three clicks. Pulse spacing compares
the intervals inside each click. We kept candidates whose relative
timing differences spanned at most 5 ms, ignoring absolute clocks and
length. All 642 references survived, with 191 singletons and 451
ambiguous searches across four dates. The fifth date had no rivals.
The [link catalogue](../../tools/coda-pairs.md) already used the full
timing sequence to choose its links. That favors timing and prevents
an independent test of event identity.

| Decisions on the original 451 ambiguous queries | Right | Wrong | Abstained | Calls after deletion |
|---|---:|---:|---:|---:|
| Timing | 422 | 29 | 0 | 450 |
| Pulse | 223 | 197 | 31 | 423 |
| Both agree | 210 | 4 | 237 | 206 |
| Timing with cutoff | 400 | 4 | 47 | 28 |
| Pulse with cutoff | 23 | 11 | 417 | 12 |
| Both agree and pass cutoffs | 23 | 0 | 428 | 2 |

Cutoffs used the lower tail of the best substitute distances on the
other dates. Agreement with both cutoffs retained only 5.1% correct
coverage, missing the 10% target. Timing with its cutoff accepted 18
substitutes in 99 deletions on 1 April 2015. The deletions simulate a
missing candidate. They do not measure how often this occurs in the field.

[Shuffling pulse scores within each roster](prechance.md) gives
206.74 expected agreements after deletion, close to the observed 206.
Of those, 110 were forced by a single remaining option. With two or
more options there were 96 agreements against 96.74 expected.

## Can pulses rescue a timing mistake?

Pulse spacing recovered 13 of the 29 timing misses, all on 31 March
2015, versus 6.09 expected across all dates under shuffling. It also lost 212 timing successes. On [206 disagreements](presuffix.md),
the rest of the coda matched in length and remaining gaps for 186 timing
choices and 73 pulse choices. Selection already used those gaps.
[Expanding the candidate pool](prepool.md) to all eligible openings
on the destination tag cost 25 correct agreements on the original
queries. Another 38 queries became ambiguous and added exactly 25
correct agreements, masking the loss in pooled counts.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the expansion
costs 26 correct agreements and adds 25, so the pooled count goes from
210 to 209.

After seeing these results we [planned](fusion-plan.md) a softer
combination. Divide both distances by their respective median for
linked training pairs and add. With a cutoff learned on the other
dates this retained 388 correct choices and four wrong, compared with
400 and four for timing alone. Substitute calls fell from 28 to 26.
Omit 31 March and both issue 18, failing the planned robustness test.
[Code](fusion.py) · [Counts and training scales](fusion.csv).

## Replay

Use the [same two pinned inputs](README.md#replay) and Python 3.11.
Assayag et al., [S19A](../../SOURCES.md#s19a-retagged-deployment),
Dominica Sperm Whale Project, with @lemonleks' time links and
@weals-theater's pulse quantization. No new data, caller labels or
behavioral inference. Only the cutoffs and distance scales use a
date split. All dates had been examined before this study.

```sh
for check in prefix preind prepool presuffix prechance fusion
do
  python3 -IB "experiments/ipi-trace/${check}.py" "$TABLE" || exit 1
done
git diff --exit-code -- experiments/ipi-trace
```

[Independent timing reconstruction](preind.md) reproduced the decisions.
A separate calculation using cross-multiplied distances verified the
combined choices on all four dates before and after the cutoff.
