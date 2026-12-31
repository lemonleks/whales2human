# Scope of the retrospective check

Owner @Grigory1606 with OpenAI Codex. The idea of testing ordered timing was
discussed with Hope, an AI agent. This record was written **after** the local
runs. It documents the scope and is not a preregistration.

Replay [#4576](../../theories/failed/ordered-rhythm.md) under
[Sergey Nechaev's repairs](https://github.com/DenisSergeevitch/whales2human/pull/4592).
At a focal B start, can ordered interval shares of the preceding A add
predictive information beyond B history, A count, duration and recency?
A pools other sources. Keep the 14 date folds, four parent modes and
replacement controls. Compare original, count repair, and two split clocks.
Check the intersection of starts, changed labels and the April 16 long cue.
On the 13 shared dates, inspect the count-only control, its residuals,
and a restriction on S01 cues. Inventory coverage before interpreting gaps.

A durable positive held-out log score over the timing/count model and
matched alternatives would challenge the earlier failed forecast.
Row splits may change the targets, training data and cue eligibility together.
All dates were already seen. No new claim of interaction, individual
recognition or silence is tested. This differs from #4604 (sixth clicks
and copying weights) and #5069 (other studies' decision rules).

## Replay specification added after the original fits

Use [the 14 deployments](expected/coverage.csv) in order, and the frozen
[scorer](../ordered-rhythm/run.py). Read S19A in file order with header
line 1. Group Focal 0 and 1 events by tag, REC and Bout, sort by TsTo
then line number. Resolve sw061b00 to the unique S01 REC at its start.
For appended summed times only, look up the matching S01 split time
on the same line within .001 s. No forecast time is shifted. Expand up to
40 positive intervals, stopping at the first missing or nonpositive value.

For B (Focal 1), abstain on tied focal starts, double-focal cross-tag
links, or full same-count focal sequences on different tags of the same
day code with every gap differing by less than .002 s. Also drop B if
either of the preceding two focal rows is double-credited by those checks.
Exclude starts at or after 30 s before the first seven tag limits
30655, 23390, 33470, 26830, 35600, 34260 and 32485 s respectively.
In all modes except output, also stop at the END times in the pinned
[fault list](../ordered-rhythm/faults.json). Take the median of five
pressure samples strictly before t−1 and the difference from t−6
divided by five, excluding sensor faults as in the pinned reader.

Use clicks strictly before t. For each of the two previous focal rows
(newest first) use count, mean gap (zero for a singleton), time since
last click and a missing flag. Missing rows use three zeros and flag 1.
For A (Focal 0) take the latest visible end 0.35–5 seconds before t,
breaking ties by larger line number. Require at least three clicks and
every gap at least 15 ms. Exclude lines 52 and 129. Completed modes
require the whole declared count, with a positive gap up to five seconds.
Strict applies validity and line exclusions after choosing the last cue.
Other modes filter first. Keep overlaps in the primary scores.

Use the same rows in all three L2 multinomial models. M1 adds count,
duration and gap to B history. M2 adds ordered intervals divided by
duration, padded with zeros to 40. Fit scales on training dates only.
C is .1. Score log2 of probability of the observed class under M2
divided by M1. For the substitution control use an earlier valid A in
the same group and local role ending before the cue, with equal visible
count and duration within 10 percent. Strict donors must be complete.
Draw once per cue and count per replicate, refit 200 times (seed 4242).
Bootstrap dates with seed 4241. For the nested check on 13 dates,
drop sw103a, keep the uniform columns and scale standardized deviations
by 0, .03, .1, .3 or 1. Minimize pooled inner leave-one-date-out loss,
breaking ties toward smaller scales, then test on the outer date.
