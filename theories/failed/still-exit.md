# T-5072 Did tighter final gaps predict an earlier change in depth?

**Retire this forecast on these records.** With dates weighted equally,
adding the first-to-last gap ratio ranked 67.8% of comparisons
correctly against 69.0% using recent vertical travel and mean click
rate. Even after seeing the results, giving the ratio less weight
could at best recover a tie.

31 December 2026, @TeaOwl with Codex,
[#5415](https://github.com/DenisSergeevitch/whales2human/pull/5415).
[Plan](../../experiments/still-exit/plan.md),
[replay](../../experiments/still-exit/README.md),
[listener guide](../current/listener-summary.md).

## A departure followed by a return

[#5292](still-tempo.md) compared net depth changes after other-labelled
codas. Here the question is which change comes sooner. Keep the
[38 decisions](still-bouts.md) where the tag stayed within a two-metre
range over the preceding 30 seconds. At each coda end, look for the
first run of ten consecutive pressure samples at least two metres
above the current depth or at least two below it, within 30 seconds.

Twenty windows crossed, 18 upwards and two downwards. On lines 444
and 2124 the first qualifying samples were 15.8 and 14.3 seconds
after the decision sample. Both tags ended back inside the band.
The forecast does not distinguish direction. Two windows with no
crossing cannot tell us which would have crossed first.

## Compare the same number of clicks on the same tag

Predict an earlier crossing for a tag that travelled farther vertically
in the previous 30 seconds. Multiply that travel by mean click rate,
then by the first gap divided by the last. A shorter final gap raises
the score. Reversing the gaps gives the opposite adjustment.

| 2015 | Ranked pairs | Travel | With rate | With rate and gap ratio | Reversed |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 2 | 10 | 60% | 70% | 60% | 80% |
| March 19 | 2 | 100% | 100% | 100% | 50% |
| March 26 | 51 | 47.1% | 45.1% | 49.0% | 41.2% |
| March 31 | 5 | 80% | 80% | 80% | 80% |
| April 10 | 2 | 50% | 50% | 50% | 50% |
| Equal dates | 70 | 67.4% | 69.0% | 67.8% | 60.2% |

All 38 passed the timing and suspect-row checks. Of 102 same-count
pairs, 32 tied on wait. The two April 2014 tags have one decision
each and no within-tag comparison. Five tags on five dates contribute
to the rankings. Only twelve comparisons can be made without repeating
a call. Across all such maximum selections the ratio can cost two
correct rankings or add two, weighting each selected pair equally.

## Why three fixes lose to two mistakes

Only five rankings changed. On March 2, line 1092 crossed in 10.5 s
and line 664 in 19.0 s. The ratio wrongly put 664 first. That costs
one in ten. The other error and three fixes all came on March 26
for a net gain of two in 51. Dropping March 2 turns the loss into
a gain of 0.98 percentage points. Dropping March 26 leaves a loss of
2.50 points. These are reused dates, with at most five date signs.

[After scoring](../../experiments/still-exit/addition.md), blend the
rate score with the adjusted score. The first ranking change at
about 20.09% weight already loses on March 2. The first correction
comes only at 54.36%. [All possible weights](../../experiments/still-exit/check.txt)
tie or lose. Requiring just one sample gives the original scores.
Twenty samples give 70.9% against 71.8%. Removing flagged shared
marks and views gives 72.3% against 73.1%. Also requiring stillness
at coda start gives 60.2% for both.

The [coda labels](../../SOURCES.md#s19a-retagged-deployment) may
reflect loudness, echoes or overlapping calls. The
[pressure record](../../SOURCES.md#s06-depth-and-posture) cannot
identify the caller or prove hearing. A change can begin during
the coda. Test independent arrivals on new simultaneous tags with
enough same-count calls to separate gap order from rate and dive phase.
