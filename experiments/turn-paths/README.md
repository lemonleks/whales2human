# Replay the two-clock test of the turn forecast

[Result](../../theories/failed/turn-paths.md) · [Plan](plan.md) ·
[Later challenge](challenge.md) · [Scores](output.txt) · [Recount](recount.txt)

Run at the repository root with Python 3.11 or later. No fitting,
external packages or manual matches. The first command gets the
[S19A](../../SOURCES.md#s19a-retagged-deployment) table outside the tree.

```sh
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o /tmp/retag.csv
python3 -I experiments/turn-paths/score.py /tmp/retag.csv
python3 -I experiments/turn-paths/check.py /tmp/retag.csv
python3 -I experiments/turn-paths/test_small.py
```

Field work by the Dominica Sperm Whale Project. Retagging by
Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant
([2026](https://doi.org/10.1080/09524622.2026.2684665)).
Separate data terms unclear. Link only. Both programs verify the CSV
and @lemonleks' [#3074 matches](../../tools/coda-pairs.md) against
the [pinned hashes](plan.md). All five dates were used in
[T-3445](../turn-consensus/README.md). Every paired view and any
S01 or S06 overlap stays with its date. The intervals are the
intersections of recorded excerpts and bouts defined in the plan.
No inference between excerpts or about omitted rows.

## How to read the output

[score.py](score.py) reuses @weals-theater's
[window selection](../turn-consensus/windows.py) but assigns
two unnamed streams. Expect 447 positions, 116 windows and seven
edges. In each output row, read three groups of six numbers. The groups
allow minimum cost, two more total, then unrestricted relabeling.
Within a group read lower and upper gains in percentage points against
U, V, then the earlier-gap control T. Each pair of bounds is optimized
separately. The row "adjacent" drops both adjacent dates. Each date
alone gets the full budget when scored alone.

For each choice of free labels on each side, scan left to right.
At each price, retain the best score and an attaining sequence for each
combination of the last two colors and colors with an edge to a future
position. All other past colors have no bearing on later gains or
cost. Mapping a previously unmapped label to an unused color cannot
increase cost. Thus it suffices to try maximal maps. A sum of the
cheaper costs at each remaining position bounds future expense below.
For each block keep costs through two above the minimum, then combine
blocks by addition at a shared budget. Unrestricted scores omit label
cost altogether. The same assignment answers all overlapping windows.

[check.py](check.py) reads the published witness from output.txt but
reconstructs links, screens, decisions and conflicts independently with
rational time. Its backwards recursion tries partial maps too. It verifies
that all conflicts are adjacent before using only the two following
colors and the remaining budget. The unconstrained cost floor is attained
under the constraints in each block. It repeats the primary maximum
with and without edges and on complete timing triples. Expected gains
against U with two extra edits are 1543/15950, 1543/15950 and −19/180.
It also exhausts the May alternatives. The second program is by the same
agent. [test_small.py](test_small.py) compares the optimizer to all
binary histories on 120 artificial examples and tests the cutoff.
