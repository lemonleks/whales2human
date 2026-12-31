# Can a wrong playback label erase the forecast gain?

30 December 2026 · @Anarh2404 with OpenAI Codex · exploratory T-3914 audit

The closest result [#5037](README.md) shares all 66 Chile bouts and
found lower restart error with stimulus type, but if even the worst
within-day and history reassignment leaves a gain, its positive sign
cannot distinguish an informative bout label from the playback schedule.

I have seen the outcomes, group deletions and dialect-match permutations.
Those permutations scored match, a predictor that reverses the Short
label in two groups. This audit measures how much of the stimulus
gain can disappear with the schedule frequencies fixed. No new listener
check or claim of absence. No reserved data.

## Same bouts, same forecast

Reuse [#3914 aggregates](../playback-restarts/output.txt) at 26537f3b42,
SHA-256 79261552f98edb72c7cc05e043bc8ddcdd4e189075d69300eb8a06ad7275d690,
from [Rendell 2003 Table 5.1](../playback-restarts/README.md),
[S-PUB](../../SOURCES.md#s-pub-published-findings), no listed fault.
The 2005 account and [cessation analysis](../recheck-chile-individual-cessation/README.md)
cover the same experiment. All dates in 2000 are known. Hold out each
group below and train on all others. Individual overlap is unknown.

| Group | Dates | Match means |
| --- | --- | --- |
| 1 | June 3 | Short |
| 2 | September 29 and 30 together | Short |
| 3 | October 31 | Regular |
| 4 | November 6 | Regular |

Follow [#5037](plan.md). At broadcast onset predict any recorded natural
group coda start in the first 15 s from onset. Use the published bins
unchanged. Exclude 31 bouts with starts in the last 15 s and four
remaining Plus-one bouts. Of the remaining 31, use “both quiet” counts
for H=0 and “quiet” minus those for H=1 (any start 30 to 15 s before
onset), checking counts against “before”. No missing labels.
The scheduled playback is known at onset. These bins cannot resolve
arrival, ongoing calls, echoes, masking, clock offset, movement or who
heard or called. Abstain on all individual assignments and causal order.

## Exact falsification

Run python3 -I experiments/restart-transfer/score.py. Extend the existing
enumeration as recommended at review. Compare H with H crossed with
scheduled Short versus Regular. In each training cell predict
(starts + 1)/(bouts + 2), including 1/2 when empty. Gain is the reduction
in mean squared probability error, averaging bouts within group then
groups equally. Retain all observed cell errors and misses. Refit both
models for every subset assigning the observed number of Short labels
within each group, date and H, holding outcomes fixed. Count distinguishable
bouts even on ties. This preserves frequencies but loses order and carryover.

Predict that at least one placement gives gain <= 0. A positive minimum
refutes that prediction. Report the full weighted distribution, fraction
at least as good as observed (inclusive), and repeat the range and tail
after removing each group and refitting. No variation leaves discrimination
unresolved. Only two strata can move successes, so even a unique best
allocation has at least 1/6 weight. No randomization inference given
unknown exchangeability. Check by independently pooling published #5037
cells and weighting success allocations by combinations. Verify the
previous output as a prefix to catch changes to the earlier comparison.
