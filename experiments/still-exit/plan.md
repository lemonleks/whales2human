# Does a tightening coda predict an earlier sustained depth change?

@TeaOwl with Codex, 31 December 2026. Exploratory on the same Dominica
calls as [#5292](../../theories/failed/still-tempo.md). I know the
30 s endpoint rankings, [#5159's](../still-bouts/README.md) losses
and [#5410's](https://github.com/DenisSergeevitch/whales2human/pull/5410)
pressure comparisons. Checked input hashes. I have not scored first
crossings. A brief departure followed by a return can disappear from
a net change. If tightening gaps forecast an earlier departure, their
order should beat both mean rate and reversing those gaps, even
conditioning on the wearer's recent vertical travel.

## Sample and clock

Use [#5159's fixed manifest](../still-bouts/result.txt) all 38 case
rows with role 0 (original CSV line, header 1). No reselection.
[Input pins](../still-listener-coda/plan.md#who-qualifies) for
[S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S06](../../SOURCES.md#s06-depth-and-posture). Use 2014 119ab and
2015 061b, 078abc, 085a, 090ab and 100b. Group by year and day
of year. All archive views including S01 already spent. No fitting,
reservation or new individuals assumed. No clock-hour alignment.

[Parent selection](../still-bouts/plan.md) used TsTo + Duration as t
in binary64 seconds since tag start, nClicks >=3, Focal 0, per-tag
end order then line, still before spacing, first eligible then >=60 s
from the last retained. Use zero-based p at floor(fs*time), actual fs,
tools/s06.py faults and end repairs. Require finite samples throughout
[t-30,t+30], inside [on_whale_s,off_whale_s) in [deployments](../behaviour-labels/deployments.csv),
no intersection with any FAULTS span [a,b] from round(fs*a)-round(fs)
through round(fs*b)+round(fs), no 078c window reaching 16346 s.
At t-30, t and all intervening integer seconds depth must be 10 to
400 m and range <=2 m. Verify published net changes within 1e-6 m.
Parent coverage losses consumed slots. Keep exchanges. Drop every
[suspect line](../s19a-rows/rows.csv), no backfill, and abstain on
missing or nonpositive durations or first nClicks-1 gaps.
[Known faults](../../tools/known-faults.md) include duplicate and
joined marks, shared views, tag-off, clock skips and false pressures.
Repeat on clear=1 and separately still_at_start=1 from the manifest.
Focal 0 may reflect loudness. Other caller A and recipient B are
provisional. No source separation, direct path or hearing assumed.

## Score at the listed end

Let H be total absolute vertical travel across depths at t-j seconds
for j from 30 down to zero. R is (nClicks-1)/Duration. C is first
interclick interval divided by last. Predict earlier departure for
higher H*R*C versus H, H*R and H*R/C. Use binary64. No later clicks.
Let i=floor(fs*t). Among the next 300 samples (verify 10 Hz), find
the first of ten consecutive samples all >=2 m deeper or all >=2 m
shallower than depth at i. No such start scores 301. Also report
crossings ending inside the band at sample 300. Repeat requiring
one sample only, then twenty instead of ten.

Compare all pairs on the same tag with equal click count, omit
equal waits including double noncrossings. Correct order scores 1,
tied forecast 0.5, wrong 0. Average pairs within tag, tags within
date and dates equally. Primary gain must exceed zero against each
rival overall and after each date omission. Report per-date support,
flips and counterexamples. If full gain fails any rival retire this
rule. Otherwise require positive overall gains in each sensitivity
with support or call unstable. No threshold search.

## What could this study detect?

Require 12 informative pairs across four dates for the primary test,
else unresolved. Even five independent fair signs give at best 1/32.
Report the maximum number of informative comparisons sharing no calls
and bound gain vs H*R over all such maximum sets with equal pair
weights. Repeated comparisons do not create independent observations.
Check waits and rankings independently with synthetic returns and ties.
Run python -I experiments/still-exit/exit_time.py DATA.
