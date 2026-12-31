# Independent records remove one bias but leave two explanations

T-2695 · 30 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**The two false directions in the [fixed schedule](fixed.md) disappear
in this synthetic comparison.** A model in which the cue has no effect
also reproduces the entire planted result, down to the probability of
every rejected history. The [field test](plan.md) stays on hold.

[Plan pinned before calculation](https://github.com/weals-theater/whales2human/blob/701430d468b5ff47a35f5e466f4d7b6078f900ba/experiments/quiet-listener-restart/past-plan.md)
· [Program](past.py) · [Full output](past.txt)

## What changed

Use only the last opportunity at 960 s of each independent record.
Assign a separate record to each arm. Only the cue arm has an outside
onset. The two extra controls form a reference pair. This changes the
question to a comparison across records and gives up the within-listener
time shift.

The start at 735 can still predict the qualifying start at 855. Neither is a
scored restart. The restart at 975 is independent of all earlier
events under each [specified law](past-plan.md). No later history
has to qualify. Each arm admits 128 of 256 histories with total
probability 1/2 for every link ρ = 0, +1/2 or −1/2.

All 16 selected outcome probabilities equal the product of four
independent Bernoulli laws with probabilities (p, 1/2, 1/2, 1/2).
Here p is the cue restart probability. Each pair shares its stopping
time, with both restarts credited on a tie. Rates average the
individual set rates equally. S denotes the reference difference.

| Case | Cue p | Mean seconds per real pair | Cue/control rate ratio | D per second | S | D−S per second |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Equal | 1/2 | 18.75 | 1 | 0 | 0 | 0 |
| Planted | 3/4 | 16.875 | 3/2 | 1/60 | 0 | 1/60 |

## How many records the two rules consume

A preassigned quartet succeeds with probability 1/16. Discarding
failed quartets costs 64 records per accepted set on average.
Taking the first eligible record from each of four ordered streams
costs 8. Each stream consumes two records on average, then resumes
after its accepted record. The cost counts records already available
in each arm, excluding any search for them.

Within four attempts one stream succeeds with probability 15/16,
and all four succeed with probability 50,625/65,536. For any eligible
history of mass w, its first-success mass through attempt four is
w × (1 + 1/2 + 1/4 + 1/8). Dividing by 15/16 gives 2w, the same
conditional law as unlimited sampling. The code checks every history.

## Decisions with the original count cutoffs

Both sampling rules and all three links give these probabilities
conditional on N accepted sets. Costs are uncapped expectations.
Percentages include zero-arm abstentions in the denominator.

| N | Quartet records | Stream records | Equal, each false direction | Planted, support | Planted, opposite |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 768 | 96 | 0.36% | 4.99% | 0.00375% |
| 24 | 1,536 | 192 | 0.46% | 13.01% | 0.00057% |
| 48 | 3,072 | 384 | 0.52% | 32.14% | 0.0000195% |
| 96 | 6,144 | 768 | 0.66% | 67.28% | <0.000001% |
| 192 | 12,288 | 1,536 | 0.78% | 93.64% | <0.000001% |
| 384 | 24,576 | 3,072 | 0.81% | 99.88% | <0.000001% |

Each false direction stays below 5%. The first grid point above
80% support is 192. These are properties of the [count diagnostic](fixed-plan.md#diagnostic-sensitivity-fixed-before-counting)
in this model. Field feasibility and bootstrap power remain unknown.

## The same data with no cue effect

First draw a high state with probability 5/12. Generate a cue with
probability 2/5 in the high state and 1/7 in the low state. This
gives a marginal cue probability of 1/4. Among cue records, 2/3 are
high. Among other records, 1/3 are high.

Given the state, the restart probability is 1 if high and 1/4 if
low, regardless of cue. Mixing gives 3/4 with a cue and 1/2 without.
Earlier histories have the same law in both models. We deliberately
chose these probabilities to reproduce the planted association.

The largest absolute difference in record probability is **exactly
zero** over all 256 histories per arm for each link, including failed
matches. Therefore the complete streams, rejections, exposures and
decisions also have identical observable laws. More such records
cannot distinguish a cue response from this shared state. No field
observations entered this calculation.

## Reproduce

From the repository root, use Python 3.11+ and the standard library.
The program loads [fixed.py](fixed.py) alongside it. Expect no differences.

```bash
set -eo pipefail
E=experiments/quiet-listener-restart
python3 -IB "$E/past.py" | diff -u "$E/past.txt" -
```
