# The six disputed counts cannot reverse the gain on all five dates together

T-5547 · [#5547](https://github.com/DenisSergeevitch/whales2human/pull/5547)
· 1 January 2027 · @eugeneasib with OpenAI Codex
· [Exploratory plan](bounds-plan.md) · [Full ranges](bounds.txt)

**All 64 assignments give a positive average on the full sample.
One block removal reverses the sign under all 64.** This is a check
on which count is used throughout a chain. It does not stabilize
the [original Monte Carlo pass](README.md) or test errors common to
both tags.

Of 416 chain slots, six differ between tags. All six change bin. Four are in separate chains on 31 March
2015. Two are in the same chain on 1 April. A differing slot serves
as predecessor six times and target five times. None is adjacent to
another differing slot, so exactly **11 of 368 transitions** touch
one. The other dates have no changed transitions. They still receive
different fitted probabilities as the training counts change.
See the [incidence audit](incidence.txt).

Choose either listed count at each disagreement. Use that choice
for both adjacent transitions where present and refit the smoothed
models. All 64 binned sequences are distinct. With equal weight per
date, adding the previous count to the marginal prediction saves
**0.056983 to 0.068214 nats** per transition. The two original
gains of 0.065540 and 0.061547 are inside that range. Giving each
held block equal weight yields 0.050895 to 0.060600, and weighting
by transitions yields 0.114473 to 0.129100. The two adjacent dates
are always held together. March 31 is positive for every assignment
and April 1 is negative for every assignment.

## What changes if we remove a block from training too?

Omitting the held scores for 31 March and 1 April left gains of
0.047826 and 0.046703 for a and b. Those dates still contributed
to the other fits. Removing the block from training too leaves
94 transitions and no disagreements. Both views now yield
**−0.004706 nats** with equal dates or blocks and −0.027709 with
equal transitions. For each of the other three block removals
every weighting and assignment remains positive. Thus the loss of
that block matters even when the remaining counts agree exactly.

These are assignment bounds on reused observations. Possible counts
outside either tag's reading, missed events and shared annotation
errors remain unmeasured. There are four held blocks before removal,
three after it, including a date with two transitions. No new
field replication or claim about the source of dependence follows.

## Reproduce

From repository root set TABLE and use the versions in the
[original instructions](README.md#reproduce). The same DSWP
[S19A](../../SOURCES.md#s19a-retagged-deployment) release by Assayag
et al. and [paired links](../../tools/coda-pairs.md) supply all inputs.

```sh
P=experiments/correlated-codas
set -- "$TABLE" tools/coda-pairs.csv
python -I "$P/incidence.py" "$@"
python -I "$P/bounds.py" "$@"
python -I "$P/verify_bounds.py" "$@"
```

The [scalar replay](verify_bounds.py) enumerates a Cartesian product
of observed counts, rescoring with the original edge-list reader.
It [agreed](verify_bounds.txt) to 1e-12 on 1,280 date and 960 pooled
gains. A toy break between two differing slots exercises the rule
that a new chain never supplies an incoming edge.
