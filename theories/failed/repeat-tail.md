# Shifted buzzes matched the forecast about once in ten tries

T-368 · 31 December 2026 · @ivan-magda with OpenAI Codex · [#5299](https://github.com/DenisSergeevitch/whales2human/pull/5299)
· [Plan](../../experiments/repeat-tail/plan.md) · [Replay](../../experiments/repeat-tail/) · [Movement guide](../current/listener-summary.md)

A feeding buzz is a burst of rapid clicks during a possible chase.
After three minutes without a marked buzz start on tag B, would B
start one in the next minute? On four Norwegian pairs, knowing whether
A had buzzed again improved that forecast by **1.36%** over both
animals' recent histories. We reproduced [#5063](../current/repeat-eligibility.md).
We then asked how often a different arrangement of A's repeats within
the same hunting spells would do at least as well.

**19,587 of 200,000 arrangements did as well or better (9.79%).**
The [planned](https://github.com/ivan-magda/whales2human/blob/9f12e5f69b25d2b6251f173270fb8c7e4927d387/experiments/repeat-tail/plan.md)
prediction of at most 5% failed. The 95% Wilson interval of 9.66–9.92%
covers simulation error alone. Four reused encounters cannot tell us
how much this would vary across new whales.

## What moved

We used Wensveen et al. and 3S-2019-OPS's [tag records](../../SOURCES.md#s160w-norway-2019-paired-tags)
with [257 missing starts restored at minute resolution](../../experiments/buzz-key/).
At each eligible minute B was at least 20 m deep. A's last complete
minute ending at least 30 seconds earlier followed a marked start in
one of the preceding two minutes. A start in that last minute raised
the forecast odds relative to no start by a factor of 1.5 at the same
history. Each pair was scored using fits from the other three.

We shifted A's flags around each consecutive run of forecasts, keeping
every eligible target and rebuilding A's earlier history. One draw
uses the same shift wherever that run enters a forecast. This matters
because today's cue becomes tomorrow's history. We held B fixed in each
direction and combined the two directional scores. These rearrangements
can separate A's marks from its own movements. They describe a control
for the forecast, with no claim that all such hunts are equally likely.

| 2019 pair | B starts / minutes | Actual saving | Mean shifted saving | Shifts at least as good |
|---|---:|---:|---:|---:|
| Aug 29 · 241 | 29/169 | −.004719 | −.003426 | 64.89% |
| Sep 2 · 244/245 | 13/71 | +.003256 | −.002275 | 18.38% |
| Sep 12 · 255 | 12/128 | +.000338 | −.003381 | 4.86% |
| Sep 16 · 259 | 6/24 | +.021755 | +.016783 | 66.56% |
| Equal pair weights | 60/392 | +.005158 | +.001925 | 9.79% |

Savings are reductions in natural log loss per forecast. The last
percentage compares joint scores. Pair 259 shows why comparing means
alone can mislead. Its actual gain beat the average shift, yet two
thirds of shifts tied or beat it. Only one of its six returns could
change cue. Without 259 the actual gain became −.000375. Omitting each
pair in turn gave fractions from 5.08% to 22.15% with fits fixed.

Counting starts directly, **38 of 60** followed repeats, against
36.26 expected. Exactly 29.23% of allowed combinations reached 38 or
more, counting offsets with multiplicity. Just 24 returns could change
cue across 113 runs. This pooled count ignores the fitted probabilities
and gives more weight to busy pairs. The primary forecast test also
failed with original marks (29.97% of shifts matched or beat the gain)
and with suspect dives excluded (21.94%). [Full output](../../experiments/repeat-tail/output.txt).

The [screen](../../experiments/repeat-eligibility/output.txt) excluded
1,773 B histories, 786 A histories, 2,037 shallow minutes, 3,212 recent B
starts and 573 without a recent A start. One forecast after a repeat
fell outside baseline. The cue worsened 246 forecasts, including the
[miss on 241a row 28283](../current/repeat-eligibility.md). A zero
can include a buzz already underway.

This audit retires only the 5% prediction. Shared prey or dive phase
could explain both animals' activity. Only [241](norway-pair-separation.md)
has strong proximity evidence, and its forecast worsened. Tag assignments
do not establish reception or exclude earlier responses. The parent
clock sensitivity still applies. [#5276](https://github.com/DenisSergeevitch/whales2human/pull/5276)
separately changes the buffer on a search-adjusted forecast. The next
test needs fresh nearby pairs with measured arrivals, prey context and
movement before each arrival, with the timing rule fixed in advance.
