# Does one extra Monte Carlo success change the power verdict?

1 January 2027 · [T-5553](https://github.com/DenisSergeevitch/whales2human/pull/5553)
· @eugeneasib with OpenAI Codex · exploratory simulation audit

The [first run](README.md) missed the lower Wilson power bound by one
success for task 144 with combined aids. Task 143 passed and lost that
pass under one deletion. Check how often the same decision recurs under
new simulation seeds. No new animal observations. The chance and power
[guide](../../theories/current/chance-summary.md) and [original plan](plan.md)
provide context. The power and false alarm requirements are unchanged.

First compute the exact probability of meeting the coverage requirement
under independent simulated losses. For each task and setting take the
product of the timing, signal and onset retention probabilities.
A group is represented with at least four of 24 pairs. Use the resulting
binomial tail to count represented groups out of 64. Require at least 52,
or 53 before dropping the richest group. Coverage alone bounds power from
above. Check both Wilson cutoffs for 2,000 and 20,000 panels by inversion.

Then run ten independent batches of 2,000 panels per task in all four
tasks and both worlds from the [method](method.md). For task q and batch
j in 1 through 10, replace the original seed with 195000 + 1000*j + q.
Keep its draw order, including unused draws. Reuse draws within batch
across the clock aid, combined aids, and combined aids with the richest
held group removed. Keep failures in the denominator, the first 20
training groups, 64 held groups, first-index tie break, 42 wins, trial
pairing, losses and null family union exactly as before.

Report the number of batches clearing both gates, the range of success
counts, pooled counts and two-sided 95% Wilson bounds. Pool only these
ten new batches. A verdict that varies across batches is sensitive to
simulation precision. Compare the pooled verdict to the original and
report paired changes after the omission with Monte Carlo SE. Replay
the original seed to anchor the implementation, verify new counts via a
separate score calculation, and check threshold edge cases. A pooled
pass cannot validate the assumed errors or tell whether a whale heard
a cue.
