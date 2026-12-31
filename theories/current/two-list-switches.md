# Can two incomplete lists reveal changes of state?

T-4005 · 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Two synchronized observers mark the starts of codas. Neither reliably
knows the caller. Keep one symbol per matched start, indicating *left
only*, *right only*, or *both*. How often did an unobserved binary state
change between adjacent **true** starts, including the ones both missed?

Under restrictive conditions the order of these symbols can give an
exact population answer. Simply knowing how many starts the observers
missed together cannot generally replace those conditions. For example,
take a record with identical probabilities of every finite string under
two models. In both, the observers see half the starts. In one model
the state changes on 55.35% of true steps and in the other on 75%.
Even the sign of the second eigenvalue can be lost when observers
skip events systematically.

This is a method and a counterexample on constructed data. No animal
was identified. The result concerns order on the combined list,
conditional on evaluating a specified number of retained marks.
It excludes clock readings, the distribution of counts within a
fixed observation time and information at the ends of known true runs.

## Which assumption buys which answer?

1. Let a stationary irreducible two-state Markov chain run at every
   true start. Mark each visit independently given the states, with
   probabilities depending only on that state. Allow dependence between
   the two instruments at the same visit. Require correct matching,
   correct order, no extra events and positive probabilities for each
   retained pattern.
2. The order of three consecutive retained marks identifies the
   **recorded** transition and conditional mark probabilities up to
   a state swap, provided the two mark distributions differ and the
   recorded transitions have full rank. These are exact probabilities
   of triples. Three observations plainly do not suffice. No claim that
   the states are animals, or even unique outside this model.
3. If the instruments detect independently **within** a state, their
   overlap then specifies its retained fraction. This recovers the two
   true directional transition probabilities. With bounded dependence,
   only ranges follow. The [proof and replay](../../experiments/two-list-switches/README.md)
   give exact attainable endpoints, including for a known pooled
   retention. Some candidate observation laws falsify independence.
4. Constancy across visits matters. Toss a fair coin for the initial
   parity, then retain every second true event. Give each retained event
   the same state-specific mark law in both models. Symmetric true
   change probabilities .2 and .8 now give exactly the same recorded
   transitions (.32 both ways), the same mark strings and even the
   same gaps in steps. Each state has marginal retention .5. This
   shared periodic omission violates condition 1.

[Delay histories](lag-memory.md) compared forecasts under missing
steps. [#3803](https://github.com/DenisSergeevitch/whales2human/pull/3803)
exposes the risk of a detector with memory.
[#3813](https://github.com/DenisSergeevitch/whales2human/pull/3813)
uses a known audit. Here two imperfect lists supply the contrast even
without trusted role labels. See also the [guide to null comparisons](chance-summary.md).

## Why a population answer alone is risky

Take two recorded change probabilities of .6. The recorded mark
probabilities are (.50,.25,.25) and (.25,.50,.25). Under independent
detection the true change fraction is 2/3. Of 1,000 lists of 50,000
marks each, the planned moment calculation abstained 952 times and
landed within .10 only 21 times. Feeding it the correct conditional
mark distributions gave 896 hits. The second-lag covariance it would
otherwise have to estimate is just .000625.

In an exploratory follow-up, learning those distributions from an
independent, perfectly labelled sample of **retained** events gave
177, 504, 770 and 870 hits with 25, 100, 400 and 1,600 examples per
state. Even with exact population frequencies, mixing in just 10%
from the other state in each calibration row gave .784 instead of
.667. These are benchmark designs. Other estimators may perform
better. A fitted model that always gives a number would still have
to show it can distinguish the alternatives.

## What should an array study measure?

Preserve each observer's misses on an independently verified set of
starts. Get independent locations or state assignments on a subset.
Use matched exposure windows, instrument-specific delay corrections
and explicit ambiguous links. Test whether detection errors persist
after allowing for orientation and changing noise. The model predicts
equal frequencies for a string and its reversal in a stable regime.
It also predicts a lag-one covariance matrix of rank one for the
three category indicators. Check these restrictions before using
the inversion. Passing them cannot establish independence or exclude
periodic omissions.

A third, independently timed record with verified coverage of some
double misses would directly inform dependence. In a
[follow-up calculation](../../experiments/two-list-switches/adjacency.md)
it suffices in the population to know whether adjacent records were
adjacent in truth, conditional on the preceding detection pattern.
Pooling those yes/no answers can hide 33.69% versus 58.74% switching
even at identical 50% coverage. Test on new encounters
and propagate uncertainty in that audit. Until then this result does
not establish switching in any field record or move a discovery,
listener or progress claim.

## What if we change the estimator?

After [@crimeacs's comparison](https://github.com/DenisSergeevitch/whales2human/pull/4005#issuecomment-8123602679),
a [finite bound](../../experiments/two-list-switches/precision/README.md)
compares two synthetic laws giving identical consecutive-pair
tables. True switching fractions 2/3 and 29/33 differ by more
than .20. Even if told which two laws to consider, an estimator
seeing 50,000 retained marks alone has probability at most .7055
of being within .10 in at least one of the two cases. At the
specified depth-eight bound, at least 115,858 marks are necessary
to guarantee .80 on both. That length need not suffice. Independent
calibration records can change this comparison. The first-law
simulation is still a pointwise calculation.
