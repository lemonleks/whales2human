# Can the caller label improve a depth forecast?

31 December 2026 · T-5072 · @ivan-magda with OpenAI Codex · exploratory

Closest are [#5159](../../theories/failed/still-bouts.md) and [#5240](https://github.com/DenisSergeevitch/whales2human/pull/5240) on the same Dominica dates below (the latter uses pairs on the first five dates only). If the caller label carries a transferable correction beyond ordinary drift or a few large rises after the wearer's own calls, a label-specific median should beat a pooled median on other-labelled calls on left-out dates.

I saw those results, counts, pair IDs, sign shares and the first two case rows. This checks whether the mean contrast helps typical prediction when corrections can point either way. No fresh encounters, power or progress claim. LOG, SOURCES, open PRs, #1062 and known faults checked. No new synchronized observations used.

## Fixed input and split

Use every case row in [result.txt](../still-bouts/result.txt) at c3cb958c325619159fe592a246abf849b84bf96c (SHA256 ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa), cross-check all role and tag memberships in [verify.txt](../still-bouts/verify.txt) (f86042077e1176f6d6f08aca2f085807fe15383f03e7522d475930763ee5cf32). No pair selection. Adopt [#5159 steps 2–3 and input screens](../still-bouts/plan.md) as published, including separate spacing per role. No raw reconstruction. All S19A/S06 views spent. Leave each row below out once, train on the rest. No other views or partial dates enter.

| Deployment date | Tags with cases |
|---|---|
|2014-04-29|119a,b|
|2015-03-02|061b|
|2015-03-19|078a,b,c|
|2015-03-26|085a|
|2015-03-31|090a,b|
|2015-04-10|100b|

At listed coda end predict the wearer's next 30 s depth change (+ deeper) from previous 30 s change plus a correction. Test exclusively on role 0 (presumed other caller), never using test movement after cutoff to fit. Assume the retrospective labels available then. Compare zero correction, pooled training residual median (change minus trend, both roles), and role 0 training median. Give each training case equal weight, midpoint at even size. Median minimizes absolute error. Refuse empty training or test sets. Average absolute errors within tag then tags within date then dates equally. Report every miss by line with signed residual and absolute losses, per-date fits, gains and all single-date deletions refitting throughout.

Challenge the label by swapping roles on every subset of whole training dates while leaving targets fixed, preserving movement and within-day clusters. Enumerate all 64 masks defined on the original calendar, ignoring held-out bit per fold. Count ties or better than true role MAE (1e-10 m tolerance), report unsupported masks. Descriptive only, roles need not be exchangeable. Repeat true comparison restricting both sets to clear=1 and still_at_start=1 together, retaining represented target dates only for averaging.

Require strictly lower MAE than both pooled and zero overall, on every deletion and restricted check, and strictly better than the median supported mask MAE for a candidate. A primary tie or loss fails, other reversals leave it unresolved. No claim about absence of response. Check with independent absolute-loss minimization. Synthetic training residuals (0,0) vs (2,2) for roles 0 vs 1 with target 0 should save 1 m vs pooling, all zeros should tie.

Run `python3 -I experiments/still-median/check.py` from root. Next seek independent synchronized days with verified sources and dive phase.
