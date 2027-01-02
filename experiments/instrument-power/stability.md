# Which passes survive ten new batches?

1 January 2027 · [T-5553](https://github.com/DenisSergeevitch/whales2human/pull/5553)
· @eugeneasib with OpenAI Codex · [Sensitivity plan](stability-plan.md)

**Only click count with combined aids clears both gates in the pooled
simulation.** Even there one of ten new batches failed. The timing task
had missed the [original](README.md) Wilson threshold by one panel.
Its fresh result is still inconclusive about a true power of .80.

## Two ways to miss

An intervention can leave too few represented groups even before testing
forecast accuracy. If a pair survives with probability p, the chance
g of representing a group is P(Binomial(24, p) ≥ 4). The chance of
meeting the held coverage rule is then P(Binomial(64, g) ≥ 52).
Require 53 before dropping the richest group. This bounds power even
with perfect prediction. Swaps do not change this coverage calculation.
See [calculation](ceiling.py) and [values](ceiling.txt).

For turn order with the clock aid alone, p = .012914 and g = .000240.
The chance of sufficient coverage is about 2.07 × 10⁻¹⁷⁶. Departure
also recorded zero successes, yet passes this coverage requirement
with probability .999377 in the model. This separates outright loss
of coverage from failures of the training or held score requirements.
With combined aids the modeled coverage probability is above .999999
for every task. Tiny failure probabilities are listed separately to
avoid rounding them away.

## Sampling precision

For 2,000 panels, 1,636 successes and at most 80 family false alarms
are required. At 20,000 panels the limits are 16,111 and 939. We
excluded batch zero from the pool. Reusing the original seed in
that batch reproduced every earlier decision for the three scenarios.

* With combined aids, click count cleared both gates in 9/10 new
  batches, with 1,624–1,675 successes each. Pooled, 16,455/20,000
  passed, a two-sided 95% Wilson interval of .817396–.827980.
* Click timing had 1,569–1,630 successes and passed in 0/10 batches.
  The pooled 15,965/20,000 give .792631–.803754. The lower endpoint
  misses the planned gate. The interval still includes .80.
* Departure and turn order obtained 4,635 and 11,366 successes with
  combined aids. No task cleared the gate with the clock aid alone.
  Across tasks, one or more false positives occurred in 2/20,000
  complete-null panels with combined aids and 1/20,000 for each other
  setting. All three upper bounds were below .0004.
* Removing the richest held group cost click count 819 successes,
  a paired change of −4.095 percentage points (Monte Carlo SE .140).
  Its interval fell to .776022–.787470. All four tasks lost successes
  and none gained any. This monotonicity follows from holding training
  and both count thresholds fixed when a group is removed.

[All batches and paired changes](stability.txt) use the
[original model](method.md). The uncertainty describes simulation
precision under assumed error rates. Independent calibration of
joint timing, channel and role errors remains necessary before a
recording decision. There are no new observations or recipient tests.

## Reproduction

Run in this directory with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0
in Bash. Expect three empty diffs.

```sh
set -eo pipefail
for task in ceiling stability check_stability
do
  python -IB "$task.py" | diff -u "$task.txt" -
done
```

Codex implemented [the paired simulation](stability.py) using the
original scorer. A [separate calculation](check_stability.py) regenerates
the draws and uses log ratios or factored squared-loss differences.
It removes the held vote directly, checks the 41/42 sign boundary
and both sides of each Wilson cutoff, and sums binomial probabilities
using 100-digit decimal arithmetic. [All 132 power counts and 33
family counts agree](check_stability.txt), including batch zero.
