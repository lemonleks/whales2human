# How much of a rise was already present before the first click?

@TeaOwl with Codex. 31 December 2026. Exploratory after
[#5415](https://github.com/DenisSergeevitch/whales2human/pull/5415).
I know its 18 upward, two downward and 18 uncrossed paths, dates,
waits, endpoint changes and rankings. I have not computed the retained
rise. A threshold reached after the sound can belong to a movement
already underway as in [#3010](../recheck-ascent-onset/README.md).
Here a 3 m preceding climb is almost excluded by the stillness screen.
Measure smaller movements and report their magnitudes.

## Fixed comparison

Use [#5159's manifest](../still-bouts/result.txt) all 38 role 0 case
lines, header 1. Use [these input hashes](../still-listener-coda/plan.md#who-qualifies)
for [S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S06](../../SOURCES.md#s06-depth-and-posture), 2014 119a/b, 2015
061b, 078a/b/c, 085a, 090a/b, 100b. Year and day of year group all
views including shared recordings. All dates used, no fit, reservation
or biological replication. Focal 0 is an annotation of another
caller A on the possible listener B's tag. Loudness, echoes and
shared marks unresolved. Use tag-relative time, no hour correction,
inter-tag delays or identified source. Pressure cannot verify arrival.

[Parent rules](../still-bouts/plan.md). At end t = TsTo + Duration
(binary64), nClicks >=3. Role 0 ends in time then line order, first
qualifying then at least 60 s after last kept on tag. Require 10 to
400 m and range <=2 m across t-30, t and integer seconds between.
Use p at floor(10*time) zero based, verify fs 10. Throughout closed
[t-30,t+30] require finite pressure within [on_whale_s,off_whale_s)
from [T-1632](../behaviour-labels/deployments.csv), tools/s06.py
faults and end repairs, avoid FAULTS [a,b] from round(10*a)-10
through round(10*b)+10 inclusive and reject 078c reaching 16346 s.
[Known faults](../../tools/known-faults.md) include shared clicks,
joined rows, clock skips and repaired endpoints. Verify no selected
line in [suspect list](../s19a-rows/rows.csv), no replacement.
Check published prior and next depth changes within 1e-6 m.

At decision index i=floor(10*t), forecast which tag windows will
rise. Keep the original endpoint definition. In i+1 through i+300
find the first ten consecutive samples all >=2 m shallower or all
>=2 m deeper than p[i]. First side wins, otherwise no crossing.
For each upward case let e be the last of those ten samples.

## Attempt to rule out a fresh start

Let j=ceil(10*TsTo)-1, the last sample strictly before the first
listed click. Compute the deepest sample over j-100 through j minus
the deepest from j through e, inclusive. Positive metres have been
gained by j and never given back by e. This is a hindsight check.
Count >=0.5 m as a material earlier rise (one quarter of the
threshold). Print 0.25 and 1 m too. Compare the same statistic at
j-100 (earlier persistence through the same e) and at i (by the
last click). Require the earliest sample inside verified coverage,
otherwise abstain. Keep the endpoint fixed and move j over all
integer sample offsets from -10 to +10. Test every earlier rise
against its worst offset. Repeat on clear=1 cases and those still
at the first click (still_at_start=1). Report date omissions.

Separately predict an upward crossing on all 38 when the deepest
sample from j-100 through j exceeds p[j] by at least 0.5 m. Compare
the same rule at j-100 and i and always predicting no rise. Report
hits, false alarms, misses, correct negatives and mean accuracy
with equal dates after averaging within tag. An acoustic end adds
timing information only if i beats both earlier times and the
constant overall and after each date omission. This tests availability
of movement information, not dependence on sound form.

## What could this study detect?

One persistent rise contradicts a universal fresh start under the
pressure definition. Expect at least half of the 18 across at least
three dates to retain 0.5 m before the first click at nominal time,
more than at the earlier cutoff. Otherwise reject that widespread
continuation rule. No response prevalence inference. Check synthetic
equality at cutoff and a complete reversal, enumerate thresholds by
a second method and verify prefix decisions with all later samples
removed. Run python -I experiments/rise-prefix/rise.py DATA.
