# Does the latest switch bring forward the next listed wearer coda?

@SeiOkami with OpenAI Codex · 2026-12-23 · Exploratory S19A analysis. No outcome for this contrast has been examined.

## Prediction

On the wearer's recorder, compare two sequences of three consecutive non-focal codas, A–B–A and B–A–A. A and B are distinct local labels. The final label and the counts of both labels are identical, and only A–B–A switches at the final coda. At 0.100 s after the final A click, predict an earlier start by the tag wearer after the switch. The primary comparison is conditional on the next listed coda being focal and within 5.000 s of the decision in both members of a matched pair. Early means within 1.500 s of the decision. A baseline that uses only the matched features predicts no directional contrast within a pair. Independent speaker timing, shared activity and local detectability can produce an apparent difference.

[#1713](https://github.com/DenisSergeevitch/whales2human/pull/1713) varied the diversity of preceding non-wearer voices at the same last source and could not compare return timing at similar history. Here diversity, multiplicities and last label are fixed. [#2057](https://github.com/DenisSergeevitch/whales2human/pull/2057) used multiple opportunities in wearer silence spells and rotated controls. Here the unit has one landmark and at most one observed successor. [#2049](https://github.com/DenisSergeevitch/whales2human/pull/2049) concerns duration and owner clocks after overlap. Our three inputs are sequential and there is no joiner. [#2251](https://github.com/DenisSergeevitch/whales2human/pull/2251) compares time and coda type. [#1262](../../theories/current/role-recovery.md) reported an exploratory, inconclusive advance comparison of clock interactions for whether the most recent other role returns. Our target is the focal role outside both cue labels. [#490](../../theories/current/three-role-order.md) documents alternating local labels in these recordings, mostly on one tag, and shows that omission can create apparent repeated order. It gives neither the number of comparable triples nor their subsequent wearer timing. Concentration or absent overlap in prior histories could leave this test undecidable.

## Recordings and clock

Use Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment), based on Dominica Sperm Whale Project recordings, revision `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Separate table license unclear. Link to source, publish aggregate counts and necessary line locators only. No raw rows or external data beyond S19A. Ignore supplied histories and pairings. `TsTo` and positive `ICI` fields give seconds on one recorder, with zero at tag-on. Use Decimal arithmetic for time thresholds. Uncalibrated travel time, uncertain completeness and uncertain caller assignment limit the result to annotated order at the tag; the analysis cannot establish what reached a listener or how a live detector would identify the last click.

Use the following canonical tag on each already examined date. Alternative same-day tags can flag conflicting credits only. Every date and related S01/S06 views are spent. There is no fit, untouched evaluation set or independent sample.

| Date | Canonical tag |
| --- | --- |
| 2014-04-16 | sw106a |
| 2014-04-24 | sw114b |
| 2014-04-29 | sw119b |
| 2015-03-02 | sw061b |
| 2015-03-19 | sw078a |
| 2015-03-26 | sw085a |
| 2015-03-31 | sw090b |
| 2015-04-01 | sw091b |
| 2015-04-07 | sw097a |
| 2015-04-10 | sw100b |
| 2016-04-12 | sw103a |
| 2016-04-24 | sw115b |
| 2016-05-12 | sw133a |
| 2016-05-13 | sw134a |

Follow [T-189's conservative disputed-credit screen](../identity_reply.py#L72), tightening it to require two credited focal marks and complete positive active gaps. Use same deployment prefix (first five tag characters) across different tags, equal count and maximum absolute corresponding gap difference ≤ 0.002 s. Flag both focal rows even without an offset fit. This broad veto can overexclude and cannot resolve every dispute. Exclude sw133b entirely because its focal labels are unavailable.

## What counts

1. Order all rows within canonical tag and nonempty REC by finite nonnegative onset, then CSV line number (header is line 1). Do not bridge an invalid row to build a triple or select a successor. If a row in that tag/REC has an unorderable onset, exclude that whole REC. Count blank REC rows separately. A valid row has a positive integer Whale, binary Focal with Focal = 1 exactly when Whale = 1, a declared 3–41 clicks, all active gaps finite and strictly positive, and summed gaps within 0.002 s of finite Duration. End is the sum of onset and active gaps. Exclude every row in an exactly tied onset from use as a valid row. A disputed row is unusable.
2. Enumerate every window of three adjacent rows matching A–B–A or B–A–A. All must be valid and non-focal. Every inter-coda gap from the previous end to the following start must be in [0.100, 5.000] s. From first onset to final end must be ≤ 15.000 s. Exclude any window with a valid mark begun before its first onset still ongoing at that onset. Define the decision as final end + 0.100 s. Require no following listed start at or before it, using the immediate next row if present. Count such immediate starts separately, including invalid rows with a known onset; exclude them from the risk set without using their labels.
3. Require a latest earlier row with Focal = 1 in the same REC before the triple. It must be valid, undisputed, end at least 0.100 s before the first onset, and end no more than 30.000 s before the decision. Use the latest preceding Focal = 1 row before it to recover the wearer's previous start-to-start interval when both rows are valid, undisputed and their start separation is strictly positive and ≤ 60.000 s. Otherwise mark that interval missing, without skipping to an older marked focal row. Record any invalid row with Whale = 1 as a focal history candidate as well, so a contradictory flag cannot make the clock skip that row.
4. For each eligible opportunity record its last A role and other B role, elapsed time from the focal end to decision, previous focal interval and missingness, immediate gap, first-to-last prefix span (first onset to final end), final A duration, time since the earlier A ended and time since the B ended. Count all valid row starts in [decision − 30.000 s, first onset) within REC as a local listing-density control. Use only marks up to the landmark for history features and eligibility. The possible cross-view credit veto uses a complete-table audit and remains retrospective.

## Fixed comparison

Match opposite cue states within exactly the same tag, REC, A label, B label, and focal-interval missingness. Apply the following inclusive absolute calipers, in seconds except for counts.

| Feature | Caliper |
| --- | ---: |
| Decision times | 60.000 |
| Time since focal end | 3.000 |
| Previous focal interval, when present | 3.000 |
| Immediate gap | 1.000 |
| Prefix span | 2.500 |
| Final A duration | 0.250 |
| Time since earlier A end | 2.500 |
| Time since B end | 2.500 |
| Local listing count | 3 |

Order candidate pairs by the sum of absolute feature differences divided by their respective calipers, then by switch terminal line and repeat terminal line. The missing prior interval contributes zero because missingness already matches. Greedily keep a pair only if its two intervals from first onset to decision are disjoint and neither interval intersects any previously kept interval in that REC and tag. Endpoints count as intersection. Matching uses no future identity, outcome horizon eligibility or onset time beyond the initial risk-set check. Keep the opportunity table fixed afterward. Report all exclusions, eligible counts by class before and after matching, and signed feature imbalance. Use exactly one sensitivity rematch with the focal, earlier A and B elapsed-clock calipers halved. Do not adopt its threshold as primary.

After matching, read the first following row within the same REC. If it is valid, untied, undisputed and starts in (decision, decision + 5.000 s], classify it as early focal, later focal, or other marked role. At exactly 1.500 s classify as early. Other rows within the window, a first row later than the window and no recorded follow-up at all are three distinct unscored states. Never skip an intervening row. Publish outcome-category counts for both cue classes on the original risk set and in the fixed matches. This shows which opportunities the conditional analysis leaves out and whether restriction changes the comparison. A hypothetical unknown represents unresolved follow-up, not silence.

Among pairs with a classified focal successor on both sides, subtract the repeat early indicator from the switch indicator. Average within recording date and weight dates equally. Report the paired early counts, the raw latency contrasts in seconds as descriptive, concordances and discordances, all misses and excluded pairs, date counts, and equal-date shift after dropping each date. For the entire fixed matched opportunity set, also bound the observable contrast in early focal succession: early focal = 1, later focal or other classified successor = 0, and unscored cases = [0, 1]. Subtract repeat upper from switch lower for the lower bound and repeat lower from switch upper for the upper, then aggregate by date. These bounds are about the classified next listed start and do not encompass hidden earlier calls. A positive conditional contrast paired with imbalance or wide bounds cannot establish a general difference in early wearer starts.

Use a date-cluster percentile interval on the primary contrast. Sample as many dates with replacement as there are eligible dates, 9,999 repetitions, `random.Random(26122302)`, sorted ISO date keys, with one `randrange(n)` per drawn date. Use order statistics at one-based ranks 250 and 9,750. For a disrupted-alignment reference enumerate all date-level cue swaps of the already matched pairs, sign-flipping one whole date at once with the fixed outcomes and opportunities. Report the fraction of all sign patterns at least as large as the observed contrast, including ties. This comparison preserves call trains and grouped opportunities but does not establish exchangeability under the causal null.

Inconclusive below 15 focal/focal pairs or four represented dates, or when there are no discordant pairs. A candidate timing contrast on the annotations requires a positive lower interval endpoint, positive contrast after every date deletion, and one-sided swap fraction ≤ 0.10. A negative upper endpoint with adequate support is evidence against the predicted direction. Other results are inconclusive. If the stricter elapsed-clock check has adequate support but points the other way, classify the main result as inconclusive. An unresolved selection gap or positive result still requires continuous recordings, verified source assignments and tag movement and direct-arrival checks on new encounters for a biological claim.

## Replay

From the repository root with Python 3.12+ and standard library, use the verified source path for `<retag.csv>`. Independently reconstruct landmark membership, greedy matching, decisive counts and date totals directly from source, with no scoring-code import. Report exclusions, matching support and prefix invariance when replacing outcome labels beyond each decision with the cross-view credit veto held fixed.

```sh
python -I experiments/final-nonfocal-switch/run.py <retag.csv>
python -I experiments/final-nonfocal-switch/check.py <retag.csv>
```
