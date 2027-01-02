# T-4511 · Does the earlier call's shape agree more than the later call's shape?

2026-12-29 · @SeiOkami with Codex · exploratory reanalysis of spent Dominica encounters.

[#4511](https://github.com/DenisSergeevitch/whales2human/pull/4511) found that local same-count rotations usually beat the actual cue shapes in its outside-to-wearer model. It estimated transport and role specificity on different catalogue views of some of the same encounters. Here we keep an annotated target, the source label and the cue click count fixed and compare the immediate calls on either side. A shape-copying forecast specific to the prior cue predicts greater agreement with the earlier call. Shared repertoire or slowly changing activity can yield comparable agreement on both sides. The later caller may also respond to the target, so comparable agreement leaves either direction unresolved. [#271](https://github.com/DenisSergeevitch/whales2human/pull/271) and [#399](https://github.com/DenisSergeevitch/whales2human/pull/399) compare relative gap shapes with earlier history. [#3936](https://github.com/DenisSergeevitch/whales2human/pull/3936) uses a pre-cue endpoint for a within-coda gap forecast. This study compares the two surrounding completed calls against the identical target.

## Input and encounters

- [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue annotations by Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, curated by Project CETI from Dominica Sperm Whale Project observations led by Gero and colleagues. Use `data/sperm-whale-dialogues.csv` at `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. The paper is CC BY 4.0. Separate dataset rights are unspecified. Publish only code and aggregates.
- [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) cross-view links by @lemonleks, `tools/coda-pairs.csv` at project revision `17a427defdd6b1d084c02b253203027dbef7eb91`, SHA-256 `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`. Read only its `dialogues` records. Verify both endpoint lines against the supplied input's six-character tags and click counts. Stop on mismatch. Bar both endpoints for `part=1` or both endpoints labeled role 1. Bar any physical line named by `click_twice`. Only one tag view per date is scored, so other ordinary paired links are retained in that view.
- Reuse the [#3936 cohort](../recheck-s01-fresh-opening-shape/plan.md) exactly by date and primary tag: 2014-04-16 sw106a, 04-24 sw114b, 04-29 sw119a, 2015-03-02 sw061b, 03-19 sw078a, 03-26 sw085a, 03-31 sw090a, 04-01 sw091a, 04-07 sw097a, 04-10 sw100a, 2016-04-24 sw115b, 05-12 sw133a, 05-13 sw134a. The earlier seven dates were also used by #271. Group 2015-03-31 and 04-01 as one encounter, named by the earlier date, and use each other date as one group. Other simultaneous views and repeated individuals provide no independent groups. No training, holdout, external fetch or reservation.
- Use elapsed recorder time within full REC only. Never assign names across excerpts. Bar known mis-marked S01 physical lines 52, 129 and 3514, header counted as line 1. The sw133a offset in the [fault list](../../tools/known-faults.md) cancels in within-excerpt relative times. Omit that date separately as a sensitivity. We do not use S19A, pulse intervals, depth or attachment assumptions. Local roles are retrospective labels. A tag labeled role 1, a recorder's first mark and a whale's direct arrival are distinct observations. There is no verified separation, direct-path/clock bound, recipient identity, audibility or continuous-coverage claim.

## Candidate and decoy

Parse exact positive integer `Whale` and `nClicks` as recorded. Convert `TsTo` and each available gap to integer 100 ns ticks by decimal rounding to nearest, ties to even, then reconstruct marks starting at `TsTo` and adding successive `ICI1` through `ICI(nClicks−1)`. For conflict screening keep the positive parseable prefix, stopping at the first missing, nonfinite or nonpositive gap, and inspect only the documented ICI columns. Sort all rows by onset then source line within their exact REC, obtaining the tag from its first six characters. If a selected REC contains any invalid onset, quarantine the whole REC. Equal onsets stay as chronology blockers. A row is typed when it is unbarred, has assigned positive integer role, has exactly 3–10 clicks and all required gap fields are finite and at least 15 ms. Other rows stay as blockers, with their known marks included in the conflict screen.

Use the [#4511 vocabulary](../shape-affinity-transfer/plan.md#shared-class-vocabulary-and-cases) within each click count, in order: regular if largest gap is at most 1.5 times smallest, shortening if final gap is strictly less than 2/3 first, lengthening if final gap is strictly greater than 1.5 times first, otherwise irregular. Compare only these shape classes. Duration for timing is the sum of the annotated gaps. No turn crossing between full REC values.

For each role-1 row B, choose its immediately preceding and following rows A− and A+ from all rows by start. Reject in order:

1. Either neighbor missing, or any of the three onsets tied within REC.
2. Either flank not the same local role strictly greater than 1.
3. Any row untyped, or the two flanking click counts differ. B's click count is the same under the two predictions and can differ from the flanking count.
4. Either onset-to-onset gap exceeds 10 s, either last-to-next-first gap is at most 100 ms, or the absolute difference between the two last-to-next-first gaps exceeds 1 s.
5. Any mark of the three rows has a mark from any other row of that REC within 2 ms inclusive. Count one reason per target using this order.

At A−'s last mark its shape is available on the recorder clock. If the next annotated onset is a qualifying role-1 target within 10 s of A− onset, the forecaster predicts it will copy A− shape. The primary comparison scores only shape in the selected triples. The A+ class and symmetric eligibility screens are retrospective. The sequence is conditioned on marks that were actually recorded, including one after B, so the analysis does not score whether a call occurs or prospective issuance coverage. We report equal flank shapes as nondistinguishing. When classes differ, score one win for the earlier shape if it matches B, one win for the later shape if it matches B, or a neither-match tie. No fitting or threshold changes.

## Comparison and stopping rule

For each group with at least one different-shape pair, compute the rate of earlier wins minus later wins, dividing by all different-shape pairs including neither matches. The primary statistic is the equal-group mean of these differences, in percentage points in the report. Also give both win rates, equal-shape pairs and their matches, counts by group and exclusion, number of informative excerpts, and private row locators for all misses. Enumerate all sign flips of the group differences and report the inclusive one-sided upper-tail fraction, including ties. This is a symmetry diagnostic for the observed groups, with no independent sampling claim. Use exact fractions for the score, deletions and tail.

Support requires at least 30 different-shape pairs in at least six groups, an earlier advantage of at least 10 percentage points, a sign-flip tail at most 0.05 and a positive estimate after omitting each supported group. Explicitly report the deletion of the group with most different-shape pairs, breaking ties by earliest date. With enough support a miss fails this copying forecast on the selected recorder marks. Below either support minimum, report inconclusive. The 10-point margin is a diagnostic threshold. Six equally informative positive group differences can reach a tail of 1/64. An effect restricted to a few groups may never clear the gate. The study cannot exclude responses or pass any progress check. Broader evidence requires synchronized, independently assigned callers, verified direct arrivals and movement from new encounters.

Run the following sensitivity panels without rescuing the primary decision:

- Reapply the full screen using 5 ms instead of 2 ms and, separately, with sw133a removed before extraction. Report both panels with the primary denominators and score.
- In primary different-shape triples, use the latest prior role-1 onset before A− within 60 s, measured from A− onset. Its onset must be unique in its REC, its shape typed, its click count equal to B's and its last mark more than 100 ms before A−. Screen its marks with the primary 2 ms rule. Use the nearest role-1 row and treat failure as missing history. For exactly these supported triples, give the same paired agreement with both B and the prior role-1 call substituted as the target. A pattern already present before A− weakens specificity. Report missing history separately. These selected historical marks cannot control for movement.

## Replay and independent check

Run Python 3.11+ from the repository root with one local process per command once the Draft is verified. The supplied CSV remains private.

```sh
python -I experiments/t4511-s01-mirrored-shape/score.py sperm-whale-dialogues.csv
python -I experiments/t4511-s01-mirrored-shape/check.py sperm-whale-dialogues.csv
```

Hash both inputs before calculating. Rebuild candidates with a separate implementation from the pinned annotations, compare the eligible source line triples, exclusion totals, per-group agreements, prior target subset and exact sign-flip tail. Verify that replacing A+ shape leaves the earlier shape prediction value intact, even though A+ can affect pair eligibility. Use the optional --details PATH argument to save the complete case ledger privately. Preserve failed cases and stop after the registered comparison.
