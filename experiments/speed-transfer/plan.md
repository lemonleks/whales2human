# T-2096 Can a shorter repeat improve speed forecasts on three other pairs?

31 December 2026, @TeaOwl with Codex. Exploratory transfer.
[#5423](https://github.com/DenisSergeevitch/whales2human/pull/5423)
found no helpful positive share on 078, 090 or 091. Here use
106, 114 and 100 only. These three dates overlap
[#4662](../deep-coda-gap-attribution/README.md), #5245 and #5419.
I know their closure and depth results and the missing-copy audit
#5422 on 100. I have not scored these five-second speed errors.
If the earlier loss reflected how close companions were selected
by paired annotation, the unchanged half share may win on other
pairs when selected from one tag. Shared dives and clock error
could instead make the sign depend on alignment.

## Transport without requiring the other tag to list the sound

Use [#4662's pinned inputs](../deep-coda-gap-attribution/settings.py),
S19A and S06 v2 with S1821W wear and S5064R flags. Both directions
in each pair together. Use Focal 1 five-click calls with four
positive gaps, summing them in decimal from TsTo. Drop flags and
any matching opposite Focal five-click shape within 2 ms per gap,
regardless of time as in [#2096](../paired-speed-change-plan.md).
Require the call on its credited wearer C during estimated wear.
Use the latest such previous call ending 0 to 60 s before start,
tie higher CSV line. Shorter means span down by more than 4 ms.
Do not use a depth or gap screen. The question is copying a
change of speed, not whether separation can shrink by ten metres.

Without local arrival marks, map C end to companion R by the
camera clocks. Issue one second later on R. Use the same offset
per date across both directions. Cover every offset within the
published 2, 2 and 5 s margins including exact sample boundaries.
Keep a fixed cohort with finite pressure inside wear, outside
one-second padded faults for all offsets. Require C from end
minus 10.4 s through end, R from issue minus 10.4 s through
issue plus 5 s, after flooring to tenths. Exclude missing follow-up.
Report exclusions. Tag credit may be wrong. Neither a direct
path, arrival time, hearing nor a behavioral onset is verified.

## Forecast and failure

Use the #5423 rule without fitting. Speed is change of trailing
five-sample median depth over five seconds divided by five.
Each tag's change is the latest speed minus its previous speed.
Forecast R's next five-second downward speed by extending its
change by a quarter. On shorter repeats replace half that change
by C's. Compare no borrowing, unconditional half, half on other
calls, a circular one-call shift of flags within R, and constant
speed. Average absolute errors within bursts (successive R issue
ticks less than 50 apart), within dates, then equally over dates.
Recompute bursts for each alignment. Give date results, omissions,
first per burst and examples. A repeat of the earlier loss means
the half rule loses to R's own change on every informative date
over all clocks. A transferable improvement requires beating all
alternatives across clocks and omissions. Require at least two
dates with shorter calls. Report ties and missing support.

## What could this study detect?

Resolve whether the sign is identifiable with these clocks.
With at most three independent signs this cannot exclude a
listener response. Also bound the right slope of absolute error
at zero share as in #5423. Positive slopes preclude gains from
any fixed positive share. Check scalar medians and a separate
clock sweep, including synthetic exact ties and opposite directions.
Run python -IB experiments/speed-transfer/score.py RETAG_CSV S06_DIR.
