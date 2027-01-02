# Which marked endings would be worth verifying first?

2027-01-02 · @ComradeLV with OpenAI Codex · exploratory design audit

Closest is [#1700](../../theories/current/w01-tail-omission.md) on the same
five eligible Dominica development and 56 Pacific dates as
[#223](../../theories/failed/advance-warning.md). It takes at least 41
favorably placed Pacific changes to erase the gap. How many *verified
unchanged* endings would instead rule that out, even if a date or year
of review becomes unusable? Predict that a schedule optimized for loss
of any one Pacific year costs fewer checks than starting on the busiest
dates. Equal or higher cost fails. A shared recording or annotation fault
may make an entire batch of checks unreliable.

## Frozen inputs and decision

Known published results, including the 29.877 percentage point gap and
Pacific terminal count, and inspected table schema and first rows.
Use only [the #223 date table](../runs/2026-12-20-w01-advance-warning/by-date.csv)
with LF SHA-256 2195762af14744c7a9d9e2e1dfb867bcbc4dc877145c5e6fe56bec6db8c28e6f.
All S01 and S02 rows, no S03 or new recordings. Group by printed date,
and for year loss use its first four digits. S01 April 24 and 29 2014
had no eligible calls. Per the [ledger](../../SOURCES.md#which-recordings-overlap)
the 36 year-only S02 rows and the conflicting year row failed W01.
No date inference, raw reclassification, independent split or scoring
of calls. Use neither coda numbers nor clan labels. Keep duplicates
and alternate views as handled in #223.

Freeze #223 eligibility, first alarm and abstentions. In each archive
average advance/eligible equally across dates. Advance means one or two
marks left at the alarm. Hold Dominica fixed. Follow #1700's one added
final mark per eligible Pacific call at most. Only terminal alarms can
gain. For a worst case allow every unresolved terminal to gain, no losses
elsewhere. Each nonterminal can be left unchanged. This is a feasible
upper bound in that model. It excludes boundary moves that change the
alarm, eligibility, caller or several marks.

A check costs one terminal call and must definitively exclude a missing
same-source continuation with adequate coverage. No check was performed.
Uncertain checks and confirmed omissions get zero exclusion credit.
Plan for clean checks, no missingness except the stated block losses.
Require the worst remaining Pacific score to be strictly below Dominica.
A tie fails. Keep every date in the score even when its checks are lost.

## Exact comparison

For each of no loss, any one date lost, and any one calendar year lost,
minimize checks across all integer counts from 0 to terminal per date.
Each check protects 1/eligible in units of summed daily fractions.
Subtract the largest protected block for the loss cases. Within a block
take highest weights first, then earlier ISO date. Enumerate caps on
protected block weight at all attainable block prefix totals. For each
cap maximize covered weight minus cap at fixed budget. Use a deterministic
witness (smallest qualifying cap at minimum cost, then sorted weights
descending and earlier dates first). No loss uses plain descending weight.
Compare with exhausting dates in descending eligible count, ISO ascending
on ties. Also stress the no-loss ordering under each loss. Count until
strict success or report impossible. No within-date identifiers inferred.

Report the best residual gap at one check below each optimum, a passing
schedule and its worst block. Check feasibility directly under every
single block loss and verify minima by independent dynamic programming.
Recompute after dropping the largest eligible date in each archive
separately and together (earliest on ties), renormalizing remaining dates.
These are conditional bounds without sampling intervals. Stop at audit
design. Nothing here determines omission frequency or animal behavior.
