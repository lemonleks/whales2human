# What reversed the caller-label forecast?

T-5072 · 2027-01-01 · @musashimiyomoto with OpenAI Codex · exploratory audit

Closest is [#5242](../still-median/README.md) by @ivan-magda on **the same six Dominica dates below**: if screening the calls used to learn a depth correction explains its reversal, screening training alone should make the caller label beat pooling on the original targets, whereas a change in which movements we score should make it win with the original training and screened targets alone.

I saw the published losses, exclusions, date and case examples in #5242, [#5159](../../theories/failed/still-bouts.md), #5240 and #5300, not the crossed scores. The label lost by 0.034 m overall but won by 0.170 m with both screens applied on both sides. [#5532](https://github.com/DenisSergeevitch/whales2human/pull/5532) checks call order within submergences, not this correction. Checked LOG, SOURCES, open PRs, known faults and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). Existing synchronized-tag inquiries, no new data or contact here. This can locate the source of a change in forecast error, not pass a listener check, estimate power for a response or infer its absence.

## Fixed cases and clock

From `experiments/` at `e57d851b1f`, verify SHA-256 before use:

- [still-bouts/result.txt](../still-bouts/result.txt) `ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa`
- [still-bouts/verify.txt](../still-bouts/verify.txt) `f86042077e1176f6d6f08aca2f085807fe15383f03e7522d475930763ee5cf32`
- [s19a-rows/rows.csv](../s19a-rows/rows.csv) `cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494` ([S5064R](../../SOURCES.md#s5064r-s19a-repair-list), flags only).

Use all 62 published case lines once, not the matched pairs. No raw reselection. [#5159 rules 2, 3 and 5](../still-bouts/plan.md) and [input pins](../still-listener-coda/plan.md#who-qualifies): [S19A](../../SOURCES.md#s19a-retagged-deployment) listed ≥3 clicks, Focal 0 (putative other caller) or 1 (wearer); decision t = TsTo + Duration on that tag, no clock shift. [S06](../../SOURCES.md#s06-depth-and-posture) depth p at floor(10 × seconds) for these tags. Stay within 10–400 m and range ≤2 m at both ends and intervening integer seconds of [t−30,t]. Per tag and role take first eligible end then ≥60 s from last taken, ties by file line. All retained have follow-up. Inherit on-whale bounds, finite samples, fault exclusions (rounded sample spans padded by one second), no 078c window reaching 16346 s; no 091a, 106a or unlabelled 133b cases. No angles, absolute times or silence used.

| Deployment date, all spent | Tag suffixes held together |
|---|---|
|2014-04-29|119a,b|
|2015-03-02|061b|
|2015-03-19|078a,b,c|
|2015-03-26|085a|
|2015-03-31|090a,b|
|2015-04-10|100b|

No partial dates, other annotations (including S01), additional channels or reserved sample. Labels assumed known at t; loudness, echoes and double credits can mislead. No localization, arrival, propagation, drift or hearing check possible from summaries. These are tag forecasts, not identified exchanges. A = all; S = both `clear` (neither line in shared-click or duplicate-view links) and `still_at_start` (same still screen at TsTo) equal 1, applied **after** spacing without replacement. This retrospective screen cannot certify a caller or rule out prior movement.

## Cross training and scoring

Follow [#5242](../still-median/plan.md). Predict next 30 s change (+ deeper) by preceding 30 s change plus median training residual (next minus preceding change, using printed case columns 8 minus 7 in metres). Pool both labels vs use only 0. Equal training cases; midpoint for even sizes. Train on all other dates, even dates without test cases. Test only label 0. For each training/target combination AA, SA, AS, SS average absolute error over cases within tag, tags within date, dates equally. Gain G = pooled minus label error. Report per-line losses, date gains, counts and pooled and label errors. Stop on mismatch with published AA and SS to 0.000001 m or empty required fit or score.

Predict **training alone** explains the sign switch: G(SA)>0 and G(AS)≤0. Reverse inequalities (AS positive, SA nonpositive) support target selection instead. Both positive: either suffices; neither: both required. Any alternative fails the prediction. This is a sign audit, not a practical threshold. Report interaction SS−SA−AS+AA in gains. Repeat deleting each whole date from both sides and refitting; call the ordering stable only if the crossed signs survive every deletion. Show whether losing entire test dates suffices by scoring all targets on S-represented dates only with A training unchanged. Repeat the four cells excluding all suspect lines on both sides after spacing. Empty sensitivities are unsupported.

As a decoy for the apparent SS win, swap training labels on every subset of the six dates, keeping targets fixed, held-out bit ignored. Count supported masks matching or beating true SS gain (tolerance 1e−10 m), not a randomization p-value. No changes to the earlier verdict. Synthetic check: training residuals 0,0 for role 0 and 2,2 for role 1 give gain 1 at target 0, tie at 0.5 and loss 1 at 1. Independently compute four gains via manifest groups and direct weights. Run `python3 -I experiments/still-screen/score.py` from root; standard library only. Next test requires independently assigned calls and comparable pre-call dive phase on new synchronized dates.
