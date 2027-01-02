# Can misplaced click counts explain predictability between neighboring codas?

1 January 2027 · @eugeneasib with OpenAI Codex · [#5547](https://github.com/DenisSergeevitch/whales2human/pull/5547)
· [Original plan](https://github.com/eugeneasib/whales2human/blob/f4b6a90f8ff1f52627510f7188b22a52866a249f/experiments/correlated-codas/plan.md)
· [Decisions before scoring](method.md) · [Results](results.txt)
· [Monte Carlo check](check.txt)

**The planned simulation narrowly passed, but its decision is unstable.**
With observed disagreements at their recorded positions, 51 of 1,000
independent simulations reached the observed gain. The minimum was 50.
A further 20,000 simulations gave 977 hits (4.885%). Draws with **no**
count errors reached the target more often in both runs. These results
do not establish that the six visible discrepancies generated the pattern.

[Exact bounds on the observed sequence](bounds.md) give a positive
equal-date gain of 0.056983 to 0.068214 nats under every choice of
the six disputed counts. Removing 31 March and 1 April 2015 from
training as well as testing reverses it to −0.004706.

## What the two tags actually disagree on

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) with
the [paired-row list](../../tools/coda-pairs.md) gives 435 a/b links
on five previously examined dates. Twenty-one disagree on count if all
links including repeats and parts are counted. After the one-to-one
and quality filters 7/420 disagree, all by one click, five on March 31
and two on April 1. Four of 145 overlapping rows on a disagree, compared
with three of 275 without overlap. Neither tag is ground truth.

Strict adjacency leaves 416 positions in 48 chains, 368 transitions.
The six disagreements in chains never sit next to each other. In
contrast to [missing rows](../../theories/current/missing-neighbour.md),
the same events are present throughout this comparison. We assess
listed counts as released. Shared clicks, split or joined rows, echoes
and shared omissions can survive the filter. No missing calls are
imputed. No animal identities are used.

For each date the first model predicts the next binned count from its
training frequencies. The second also knows the previous bin. Models
exclude the scored date, holding the two adjacent 2015 dates out together.
Gain is the reduction in mean natural log loss. The two columns are
different views of the same observations.

| Date | Transitions | Gain on a | Gain on b |
| --- | ---: | ---: | ---: |
| 2014-04-29 | 84 | 0.04573 | 0.04263 |
| 2015-03-19 | 2 | 0.04848 | 0.04835 |
| 2015-03-31 | 213 | 0.19989 | 0.20005 |
| 2015-04-01 | 61 | −0.01567 | −0.03242 |
| 2016-05-12 | 8 | 0.04927 | 0.04913 |
| Equal-date mean | | 0.06554 | 0.06155 |

Dropping one block of held scores at a time, keeping training fixed, gives 0.04783–0.07049 on a. The
two-transition date gets the same weight as the 213-transition date.
The inventory and grouping use complete recordings retrospectively.

## How informative was the pass?

In the planned 1,000 trials the independent clean median gain was
0.03681, below 0.07679 when the previous simulated count was copied
with probability 0.25. Independent draws retain each recording's
empirical repertoire. Their clean hit count was 63. With visible
edits the hit counts were **51 placed and 51 relocated**. The median
paired advantage of observed placement over random relocation was
+0.000218 nats, just positive as required. Its 5th and 95th percentiles
were −0.01241 and +0.01514. The other gates passed, including support
in four held blocks. Compared with clean sequences the median effect
of placed edits was −0.00198.

After seeing how close the result was, we repeated the primary
independent scenario with seeds 190000 through 209999. The 20,000
additional trials gave 1,227 clean hits, 977 placed and 896 relocated.
The placed rate's Monte Carlo standard error was 0.152 percentage
points, larger than its distance from 5%. The median placement
advantage remained positive at +0.000152. Only 10 of 20 consecutive
batches of 1,000 passed both simulation gates. This quantifies simulation
noise conditional on the same recordings. No field dates were added.

In the planned sensitivity with shared shifts on nominally 5% of
agreeing slots, 537/1,000 placed sequences reached the observed gain,
versus 53/1,000 relocated. These shifts are planted in runs of up to
three. Shared edits are invisible in a comparison between recorders.
Their true rate and coherence are unknown. Independently re-annotate
continuous scenes selected before counting, including gaps and echoes,
before attributing serial predictability to errors or to whales.

## Reproduce

From repository root, Python 3.12.16 and NumPy 2.3.5. Set TABLE to
the [S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Recording by the Dominica Sperm Whale Project. Retagged release by
Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. The repository
license does not establish separate table terms. No rows redistributed.
Both input digests are checked against the [plan](plan.md).

```sh
D=$(mktemp -d)
P=experiments/correlated-codas
python3 -I "$P/run.py" "$TABLE" tools/coda-pairs.csv > "$D/results.txt"
python3 -I "$P/check.py" "$TABLE" tools/coda-pairs.csv > "$D/check.txt"
diff -u "$P/results.txt" "$D/results.txt"
diff -u "$P/check.txt" "$D/check.txt"
```

[Main calculation](run.py) checks adjacency by exhaustive comparison,
edit budgets by signed multiset per day, and agreement under shared
edits. [Recount](check.py) regenerates the primary draws, checks
permutations by indexing slots and independently recalculates losses
from edge lists for all 3,000 primary independent series. Expect empty
diffs. The placement intervals in the output describe simulations,
not uncertainty across animals.
