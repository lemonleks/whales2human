# Development and a separate stress test

1 January 2027 · [T-5579](https://github.com/DenisSergeevitch/whales2human/pull/5579)
· @eugeneasib with OpenAI Codex · [Frozen primary plan](plan.md)

We ran the seven analytic fixtures and the 24 development groups.
The [full output](dev.txt) includes both directions of every discordance.
Among 576 null pairs, 461 returns were planted in both arms. With
mean power there were 128 double detections, 310 soft only and zero
loud only. Median power gave 442 double detections and zero discordance.
For a true excess of 165 returns with the soft cue, the median rule
reported 157. Both sets of development gates passed. No tuning or
changes to the primary rules. Check outcomes were still unseen when
this note was prepared.

## Additional test motivated by development

The success of a median may depend on concentrating the cue in very
few blocks. Will it persist if the same total energy spreads over
more blocks? This is a separate exploratory stress, chosen after
development and outside both primary decisions. All check groups
will enter both the main study and this sensitivity.

Use the direct null, including no echoes, keeping the same draws
and future samples. Replace the A pulse with m identical pulses at
2048 − 64j, j from 0 to m−1. Use m = 1, 4, 9 and 16. Divide the
soft amplitude 24 and a common loud amplitude 144 by √m. All are
integers. This holds isolated two-channel energy exactly fixed within
arm. Noise cross terms remain. The extra pulses precede the same
prediction time, and some can leave memory before the return.
These deliberately fast pulses model contamination of the estimator.
They carry no claim about natural click rates.

Recompute D for mean, median and fixed power. Compare nine blocks
against one. Expect a rise in median D by at least .10 with positive
lower paired percentile limit. Repeat the group resampling and seed
of the plan on the **within-group change** in the two contrasts.
Count actual A blocks in memory at the scheduled return block
(capped by m), and show the median contrast below, at and above
eight occupied blocks. Include absent returns at their scheduled
lag. Preserve ties. An unchanged fixed readout checks that the cue
train still leaves the entire future unaltered. Report every m
even on failure. These comparisons cannot establish robustness to
other pulse shapes, recorders, noise fields or source errors.
