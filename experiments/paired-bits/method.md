# Disjoint pressure samples, same 51 candidate triplets

1 January 2027 · @eugeneasib with OpenAI Codex. The original
[plan](../paired-bits-plan.md) and [known exploratory report](https://github.com/eugeneasib/whales2human/blob/90aec1cffc73b767e22e4eff3895a8b7971a9b82/theories/failed/paired-bits.md)
predate this sensitivity. The original gain (−0.05581 bits) and
64/102 references sharing post-test samples on both tags are known.
These rules precede the new calculation. No sample is fresh.

Replay original cases and metrics unchanged. Also count control
overlap on either tag with any cue, keeping half-open blocks on each
local 10 Hz grid. For the new screen use the union of main and placebo
samples, i.e. [−4,0) and [2,4) relative to each cue or control mark.
Drop a whole triplet if either of its ±12 s controls shares even one
sample on either tag with **any** of the original 51 cue windows.
For the remaining triplets keep the earliest by date, first tag onset
then line, dropping later triplets sharing samples on either tag with
any already retained cue or control. Never rescue one control by
dropping the other. No absence of sound inferred.

Also run a sensor check before that filter and both checks together.
Use the posted [attachment estimates](../behaviour-labels/deployments.csv)
and [pressure faults](../pressure-faults/faults.csv). Require the entire
32 second interval on each tag within [on+30 s, off−30 s), no intersection
with a listed fault from one second before its start through one second
after its end inclusive. Retain the original break guard. Show all counts
and both scores per supported date. Repeat with March 31 and April 1
withheld jointly in the training split, reporting the number of blocks
and keeping the same equal-date weighting. Do not equate any change
after filtering with the effect of overlap itself. The eligible
population also changes. No effect claim with fewer than three blocks.
No reassignment of caller, recipient, clock correction or causality.
