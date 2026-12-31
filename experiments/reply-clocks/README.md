# Reproduce the reply-clock audit

T-1268 · @Billibonk with OpenAI Codex · 30 December 2026 ·
[Result](../../theories/current/reply-clocks.md) · [Plan](plan.md) ·
[Implementation note](conventions.md) · [Follow-up plan](guard-plan.md)

Use Python 3.10+ and its standard library. Tested on CPython 3.12.16.
Run from the root of whales2human. No fitting, simulation seed, network
access during scoring or manual classification. Codex wrote both programs.
They are separate calculations by the same agent. No independent analyst
review is claimed.

## Without any animal data

```sh
R=experiments/reply-clocks
python3 -IB "$R/test.py" -v
python3 -IB "$R/guard.py" | diff -u "$R/guard.txt" -
```

Expect five tests to pass and an empty diff. The last two guard lines
read True for null control and False for the four sensitivity checks
taken together. The test suite also recomputes all primary synthetic
rates through 80 trials and checks a six-call example.

## With the original label table

Download the [pinned S19A CSV](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
outside the repository and assign its path to F. Keep the original bytes.
The [deployment key](../galapagos-ocean/extensions/dominica/deployments.csv)
is already in the repository. Both programs verify both SHA-256 digests
in [the plan](plan.md). The working tree must preserve the key's LF endings.

```sh
R=experiments/reply-clocks
python3 -IB "$R/score.py" "$F" | diff -u "$R/score.txt" -
python3 -IB "$R/check.py" "$F" | diff -u "$R/check.txt" -
```

Expect two empty diffs. The [first output](score.txt) includes exclusion
counts, a row per date, the largest omission, errors in ms, and exact
probabilities printed as decimals. W, L and T mean positive, negative
and zero votes. The MAE columns are midpoint, local delay and own period,
then the same three after a swap. The [second output](check.txt) must
agree on all date rows, MAEs, trial probabilities and the first crossing.
The second script accepts the same inputs and imports no score code.

- The first program partitions decimal timestamps into runs and counts
  alternating prefixes. The second uses rational timestamps, adjacent
  edges and moving four- and five-mark windows. Both choose one tag per
  date by the number of fourth and later starts.
- The first constructs timestamps and sums binomial tails over every
  possible number of non-ties. The second uses residuals, expands the
  integer polynomial for win/loss/tie sequences and builds fair counts
  by Pascal's recurrence. In [guard.py](guard.py) the primary votes
  come from enumeration or exact interval integration. The second count
  uses closed-form integer weights. The code checks exact equality
  before printing. Only the displayed decimals are rounded.
- [test.py](test.py) covers time boundaries, the first eligible prefix,
  a shared-clock counterexample, direct listing through eight trials and
  agreement between the two exact engines. [guard.txt](guard.txt) prints
  unconditional pass rates and the chance that all trials abstained.

## Coverage, credit and limits

[S19A](../../SOURCES.md#s19a-retagged-deployment) is the Dominica Sperm
Whale Project material retagged by Maor Assayag, Shane Gero, Orr Paradise
and Roee Diamant. The [source study](https://doi.org/10.1080/09524622.2026.2684665)
and the [original T-1268 reconstruction](../switch-distribution-plan.md)
supply the provenance and screen. The source ledger identifies no separate
dataset licence. We distribute only aggregate counts, original methods and
synthetic results. See the [fault list](../../tools/known-faults.md).

All 14 dates are reused. The [encounter register](../../tools/encounters.csv)
and the [plan](plan.md) document S01 and S06 overlap. Only tag, recording,
local label, bout, focal completeness, count, duration and relative start
are used. No marks are aligned across tags. No timing response or animal
movement was scored. A missing sixth mark could reflect missing coverage.
A complete pattern need not be two whales. No reserved sample was opened.

The screen follows @ashtukaturov's [T-1268](../../theories/current/shared-pause.md)
and @d0kukin's [#1340](https://github.com/DenisSergeevitch/whales2human/pull/1340)
and [#2649](../../theories/current/switch-distribution.md).
@vectorvp's [#5104](https://github.com/DenisSergeevitch/whales2human/pull/5104)
motivated the varying-delay challenge. @sergey-nechaev and @d0kukin
describe the [effect of joined rows](https://github.com/DenisSergeevitch/whales2human/pull/4592#issuecomment-8192674462).
Those authors are responsible for their own results.
