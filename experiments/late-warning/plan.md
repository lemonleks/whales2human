# T-3250 · Does a wide gap give any advance warning after matching the preceding slowdown?

1 January 2027 · @Billibonk with OpenAI Codex. First commit before the new pairing or scores. Retrospective falsification on spent tables.

## Question and strongest rival

[W01](../../discoveries/closing.md) predicts at most two further clicks. [T-3250](../../discoveries/own-clicks.md) by @Tenischev with Claude reports a Gulf advantage of 22 percentage points over counting (537 hits, 389 expected on 663 matched rows). Two mechanisms can make that contrast unhelpful in advance. Rows may already be slowing at different rates before the long interval. And a correct call made on the final click leaves no click to anticipate. [@sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3250#issuecomment-8089038473) documented earlier slowing. The [ending guide](../../theories/current/ending-guide.md#the-next-test-that-would-help-most) suggests late triggers matched on the preceding gap. [#3285](https://github.com/DenisSergeevitch/whales2human/pull/3285) on Pacific catalogue rows had little room for misses. Here we use larger seabed recorder tables, match before the current interval and separate zero from one or two. The question concerns the next clicks of a reader's row. No sound exposure, independent human endpoint, individual caller, recipient, reply or progress claim.

**Prediction.** Given a similar recent trajectory, reaching the first gap of at least 100 ms at click 12 or later increases the probability of **exactly one or two more assigned clicks** by at least 10 percentage points in the Gulf. The strongest rival predicts that most or all of the conventional excess is at zero. Count every matched row including final clicks. Conditioning on a future click would remove the cases that separate these explanations. Even a negative contrast can occur when rows really do end earlier. It tests the yield of advance warnings and does not overturn the original endpoint.

## Exposure and scope

Read the original aggregate scores, plans, review, program logic and prior threshold studies. Inspected headers, date and deployment inventories and duplicate keys. No new pair or endpoint score inspected. Use just the two released parts of the first reader's retrospective table and the shuffled synthetic control from [the parent experiment](../own-clicks/plan.md), at upstream fdd0dd6103ad66f84c37b679da2f8a42b58384c2. All source rows have been used. No training, held-out or reserved recordings. No publication of raw sound or individual traces.

- [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell University and Woods Hole Oceanographic Institution, Klinck, Ponirakis, Dugan and Rice. [NCEI](https://doi.org/10.25921/5zsb-7z22), 2023, archive citation and distribution terms. No S9 on or after April 2, 2020 allowed. Stop if encountered.
- [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality), NOAA Pacific Islands Fisheries Science Center [PIPAN](https://doi.org/10.25921/69ge-bc95), 2025, CC0. Same underlying recorders as SPIPAN. Pacific results are a diagnostic only given the failed eye check. No pooling of seas or versions.

SHA-256 of repository files under `experiments/own-clicks/`

```text
654859bff15a8cf3c4622107bad9c207dffb24933f2cf4726109ae37920c437f  calls-1.csv
ceac13ac1b221f405fb294b2e1cc7bb3d8a3615b033c3ca696729177c8da8bd5  calls-2.csv
31b591a46ee07880b7e423528eb33d1f1c2edfa4c41d7b18326b92ca9c0b8d12  made-gulf.csv
0e0b6cbc7d48aa08e610acd1c2914ed71cd3af5c6b79df365b1729a6dc25973a  made-pacific.csv
```

## From a prefix to one pair

1. Concatenate calls-1 then calls-2, dropping headers. Keep source order as immutable row IDs, beginning at 1. Check unique (file,start). Use only sea, deployment, encounter, UTC, file, start and gaps_ms. Use the rows as exported, including ambiguous readings. No filtering by final length, label or remaining clicks. The parent already selected apparent calls and used future audio to reconstruct them. No claim that these prefixes were available live.
2. Use integer tenths of a millisecond. From [words.py](../own-clicks/words.py), require the first eight gaps to be present and each ≥15 ms, first two ≤230 ms. Opening pace is the median of gaps 1–6 unless either of the first two is ≥100 ms. Then take the median of the six gaps immediately after the larger one, ties to the first. Keep 30–60 ms inclusive. Use the exact average of the middle two. Recheck on printed values. Report exclusions including any caused by rounding.
3. At each click k = 12, 13, ... consider only unpaired rows reaching k with **every** gap ending at clicks 9 through k−1 below 100 ms. The gap ending at k separates triggers (≥100 ms) and peers (<100 ms). Never reuse a row, even across roles or click positions. A trigger without a match expires. An unmatched peer can remain at risk. No requirement about its future trigger.
4. Pair within sea, deployment, parent encounter and UTC start date. Use distinct starts separated by at least two seconds using the exported whole-second UTC timestamps, to reduce near duplicates. For uncertainty, join **all** rows within a sea by common UTC date or common parent encounter transitively before screening. Retain partial dates. The parent's encounters group stretches of one deployment less than six hours apart. Use connected groups rather than recordings as units. Identity beyond these links is unknown.
5. For each possible pair calculate absolute differences in opening pace P, elapsed time T from the first click to click k−1, immediately preceding gap L (ending at k−1) and median M of the three gaps ending at k−4, k−3 and k−2. Require P, L and M each ≤10 ms and T ≤100 ms. The last two timing scales follow the guide and [parent comparison](../own-clicks/count.py). Excluding the current gap from T keeps matching independent of its length apart from trigger status. No learned parameters. Within each k sort edges by increasing T + 4(P + L + M), then trigger ID then peer ID, and greedily take both endpoints if free. Finish k before k+1. This is a risk set comparison by click position, not a practical way to forecast one recording using a later one.
6. Re-run from scratch without the L and M requirements and with distance T + 4P. This count-and-pace comparison describes how support and imbalance change. The samples may differ. It cannot change the primary decision. Report signed paired differences in prior pace, elapsed time, last gap and prior median. No causal interpretation of residual differences.

## Scores and uncertainty

After locking both pair lists, count remaining gaps in each row after k. Group as 0, 1–2 and 3+. Report both margins, discordant counts and paired differences of indicators for 1–2 (primary), 0 and 0–2 (original endpoint). These sum as Δ(0–2) = Δ(0) + Δ(1–2). The primary contrast is the **unweighted mean of within-group differences** over connected groups with pairs. Also show pooled pairs, each group's counts and all single-group deletion range. Report one group's share of pairs at maximum. No independent trial count from individual clicks. A group can contain several animals and repeated animals could span groups.

Use a percentile interval for the mean of group differences, resampling whole groups with replacement 10,000 times at the observed number of groups. Order groups by first input row before matching. Use Python 3.12 random.Random(3250), reset per sea and comparison, randrange for each draw, sorting each metric and taking zero-based ranks 249 and 9749. Show also whether omitting any one deployment changes direction by removing all groups touching it. Undefined deletions block a pass. These are sample stability checks on reused observations, not external confirmation. As a sensitivity, reverse ties only (both row IDs descending) for the full match and report its mean.

**Negative control.** Reuse each sea's made table, original physical row IDs within that file, order = lot. Treat as one pool per sea without time or deployment constraints. Run the same full algorithm separately on the planted gaps_true_ms, and on the assigned gaps_ms where found = 1 and level ≥22, using the parent's [shuffled comparison](../own-clicks/count.py). Report counts and pooled differences. Shuffling changes timing but preserves length structure. The comparison can reveal artifacts of allocation or reading. It supplies no biological sample size. Also test constructed pairs differing only in trigger status with a tied outcome, a win, an end at the trigger, a reused peer attempt and rejection outside the preceding-gap limit.

## What could this study detect?

The [parent](../../discoveries/own-clicks.md) had 663 matched Gulf forecasts before these restrictions. The number of independent groups, their dispersion and the number of late pairs that survive are unknown. Require at least 30 disjoint Gulf pairs and eight linked groups, following the parent's minimum counts. For orientation, if the standard deviation of group differences is 0.30, a normal approximation with a two-sided 5% threshold and 80% power requires about 71 groups for a +0.10 contrast against zero and 18 for +0.20. With eight groups even a large difference can be unresolved. This audit cannot test the absence of a listener response.

**Decision.** Below the support minimum, inconclusive. Otherwise support a useful advance excess only for a Gulf full-match point estimate ≥+0.10, lower interval above zero, positive on every group and deployment deletion and reversed tie order. Require ≥30 pairs in each Gulf shuffled arm and both advance contrasts below +0.10 for a pass. A primary upper endpoint below +0.10 counts against the specified size in this sample. All other cases are inconclusive. Report a robust conventional excess separately if its interval is above zero and every group deletion positive. Never promote the secondary sea or synthetic control to rescue a failed prediction. A matched advantage cannot verify that the caller actually stopped.

## Replay

From the repository root with Python 3.12, standard library only

```sh
python3 -IB experiments/late-warning/test.py
python3 -IB experiments/late-warning/check.py
```

Check table hashes, support, pair IDs (aggregate digest), all outcome counts, group means and decision independently from CSV using another representation of the prefixes and grouping. Require exact agreement on pair assignments and counts, and agreement within 1e−8 on the primary contrast and interval. No downloaded program or external recording needed. Preserve any deviation and do not tune the match.

## Review clarification and exposed recount · 1 January 2027

[Original plan, before scoring](https://github.com/Billibonk/whales2human/blob/ec728add4a81ee3ea64503c1d00ac6a7110bd114/experiments/late-warning/plan.md). After [@cheack's comment with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/5518#issuecomment-8284405220) we clarified step 2 above. Both original programs already tested only the first eight intervals. As a reproduction check count Gulf exclusions if the 15 ms floor were extended to the full row and compare the full-match pair IDs. That alternative can use future information and is inadmissible for the primary test.

**Exposed before recounting.** [Claude Code for @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/5518#pullrequestreview-6584233964) reported a higher proportion of near endings among continuations. We have seen their estimates, including 81 vs 40 on 150 Gulf pairs and 58 vs 22 on 120 Pacific pairs. Reproduce this descriptive contrast on the same first-reader exports. No new sample, biological inference or change to the original decision.

Use the full matches above without rematching. Let r be the number of assigned clicks after k. Count r > 0 on each side, then keep pairs where both r > 0. For the latter compare r = 1 or 2 against r ≥ 3. Count discordances, use the same group means and bootstrap above on nonempty groups in original order, and report margins without the largest retained group, ties to first. Check each sea separately using both programs. Require identical pairs and margins, estimates within 0.05 percentage points of published one-decimal values. Report any mismatch. No threshold search or power claim.

At k we cannot know who will continue. Selection on later clicks can itself change the contrast, even without any new predictive information at k. A positive conditional difference cannot rescue the original hypothesis. A prospective test after the next click would need its own prediction time, comparator and independent data.
