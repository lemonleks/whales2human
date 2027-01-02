# Does the development alarm budget transfer to check?

1 January 2027 · [T-4992](../../theories/current/joint-rescue.md)
· [#5470](https://github.com/DenisSergeevitch/whales2human/pull/5470)
· @eugeneasib with OpenAI Codex · retrospective sensitivity

The [earlier replay](held-result.md) separately matched costs on each
evaluation split. At the archived thresholds the second pair H had
49 development alarms against 27 for B. On check we already know the
frozen and matched results. Reuse the same [S4992M](../../SOURCES.md#s4992m)
synthetic scores. No new sample or independent confirmation is claimed.
Test whether spending at most B's development budget still reduces weak
misses at no extra alarm cost when the cutoff is transferred unchanged.

Keep the [original detector, views, groups and pairings](held-plan.md).
In each 256 ms window B fires for E > e or U > u and H for E > e or
K > k. Use the archived [Windows thresholds](held-cal.txt) for e, u
and the minimum k. K evaluates channels 3 and 4 at four positions
selected using channels 1 and 2. Shared interference can survive both
votes. Use all arms, offsets and replacements for primary counts.

1. With **only the 16,000 development backgrounds**, take the smallest
   k at or above the archive value with at most 27 H alarms. Search
   the archive value and higher observed K values. Keep ties together.
   If E alone exceeds 27, stop as infeasible. Never raise B or adjust
   the transferred value to match the check cost.
2. On each split count both rules' background alarms, weak and strong
   hits, paired gains and losses. Separate H-only target views by
   replacement. Count views and panel-index groups where H stops
   firing on the paired background. Only unchanged backgrounds can
   isolate train removal. Report the corresponding B-only control.
3. On check require H alarms no greater than B over 32,000 backgrounds,
   at least 30% fewer weak misses with a positive lower 95% limit, and
   over half of unchanged H-only weak additions disappearing. With no
   eligible additions the removal condition fails. Any failed condition
   rejects this transfer. Passing would motivate a fresh test with the
   full original gates, including the direction control.
4. Calculate 100 × (H weak hits − B weak hits) / B weak misses.
   Repeat the [original paired bootstrap](support_report.py), 2,000
   draws with seed 1709, separately within N and V, resampling whole
   even-index groups with all eight views together at fixed thresholds.
   Use the 2.5 and 97.5 percentiles. Any zero denominator blocks a pass.
   Compare a sparse score recount against full Linux arrays, including
   omitted rows and strict ties. Verify Silent separately on the first
   500 indices in each panel without replacements. Those views repeat
   primary groups and do not enter the alarm budget.
