# Plan: Does a caller's coda matching the listener's previous coda draw a quicker reply?

- **Track:** new exploratory track (TBD after PR number).
- **Owner:** @linwetalion (agent session; model DeepSeek V4.1 Flash).
- **Date:** 2026-12-20.
- **Question.** In the Dominica dialogue annotations, when one whale (A) calls after another whale (B) has just finished a coda, does A's coda matching **B's own preceding coda type** predict a shorter wait until B's next coda, compared with the listener's own rhythm, recent activity, and the caller's tempo?
- **Type of contribution.** A pre-specified negative/exploratory test of one acoustic relation (caller type matches listener's previous type) as a predictor of reply latency. No new discovery is claimed if it fails; it retires a plausible reason B might answer sooner.

## What is new here

The repo has many single-coda predictors of reply speed (faster, more regular, uncommon, long first gap, etc.; PRs #240-#274) and tests of whether A's *type* predicts B's next *type* (#252, #135, #257). Those ask about content or one coda in isolation. This asks whether a **relation between two codas** - the caller's type matching the listener's own last type - predicts **when** B answers, conditional on a reply. It is not a reanalysis of the immediate next-opening copy forecast (#15), whose outcome is click count rather than latency and whose cue is the other voice's click count.

## Acoustic distinction and pre-specified variables

- **Prediction time.** Immediately after the caller's coda A ends (`ca.end`), before B's next coda X starts. All features use only codas that have ended by `ca.end`; X's start is the outcome and is never a feature.
- **Caller.** The most recent coda by a whale other than B that (i) starts after B's previous coda `P_B` ends and (ii) ends at least 0.5 s before X starts. Local `Whale` labels in S01/S05 are not cross-recording identities.
- **Recipient.** The whale whose coda X is the outcome; one reply opportunity per eligible X.
- **Cue.** `match = 1` when `type(A) == type(P_B)`, where the pre-specified **primary type** is the rhythm shape `(nClicks, "R" if the largest gap is at most 1.5 times the median gap else the 1-based position of the largest gap)`. This is the same transparent shape rule used in `experiments/type_switch.py` (`ctype(c, secondary=True)`). A `match` says the caller's coda has the same click count and the same coarse large-gap place as the listener's own preceding coda. **Secondary definition (sensitivity only):** click count alone (`ctype(c, secondary=False)`).
- **Behavior.** Reply latency `L = X.start - ca.end` in seconds; primary outcome `y = ln(L)`.
- **Expected direction.** If a matching caller coda draws a quicker reply, the match coefficient on `ln L` will be negative and adding `match` to the baseline will reduce held-out squared log error (positive gain).

## Eligibility and exclusions (frozen before scoring)

Run on the public S01 dialogue CSV (`sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`), one tag per development date as in `experiments/type_switch.py`: `106a 114b 119b 061b 078a 085a 090b` -> 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31. Eligibility follows the same pre-specified coda and opportunity rules as `type_switch.py`:

1. A coda is usable when `3 <= nClicks <= 12` and every inter-click interval is in `[0.02, 1.5]` s.
2. For a recipient coda X, require an immediately preceding coda `P_B` by the same local `Whale` starting no more than 30 s earlier and ending before the cue starts.
3. Let A be the most recent coda by any other local `Whale` that ends at least 0.5 s before X starts. Require A to be usable, `ca.start > pb.end`, and `X.start - ca.end <= 10` s. This defines the 10 s horizon and a **conditional** reply-latency opportunity (responses later than 10 s or never observed are excluded; missing annotations are not treated as silence).
4. Require no other annotated coda to start in `[X.start - 0.5, X.start)`, so a competing entry is not silently counted as B's answer.
5. Require a prior coda `P_A` by A's local role within 30 s before A; `P_A` is used only for activity controls.
6. **Cross-view duplicates:** reject an opportunity if any of its `P_B`, `A`, `X` or `P_A` rows equals, on a different tag from the same day, another usable coda with the same click count and all gaps within 2 ms (the same duplicate-view rule used in prior S01 source checks, extended here to every role because all roles are analysed). Because tag clocks are not synchronized at sub-second level, the gap-vector match is the conservative screen.
7. A coda row can contribute to multiple local roles only through the source's own labels; roles are local and not proof of a particular animal hearing another.

Abstentions will be counted and reported in full: first coda of a role, missing `P_B`, missing cue, cue not between `P_B` and X, overlap or margin violation, reply later than 10 s, duplicate view, and missing `P_A`.

## Baseline and fit (frozen before scoring)

Features available at `ca.end`, all standardized on training dates only, with an intercept and ridge penalty 1.0 (the same fitter as `type_switch.py`, fully pre-specified):

- `log(pb.start - pbb.start)` (recipient's previous inter-coda interval; fallback 30 s plus a missing flag when there is no earlier `P_BB`);
- `log(a.end - pb.end)` (time the listener has been silent when the cue ends);
- the time from the previous other-role cue to `P_B` if available (recipient's previous response delay), plus a missing flag; no outcome-derived term is used;
- recipient activity: number of B codas in the previous 30 s, and all-role coda count in the previous 10 s;
- caller coda: click count, duration, log mean inter-click interval, and whether A starts after `P_B` ends (fixed by eligibility);
- type commonness: count share of `type(A)` and of `type(P_B)` among codas of the last 120 s (smoothed with 0.5);
- `b_switch`: whether `P_B`'s type differs from `P_BB`'s type when available, and `p_a_matches_p_b` is the cue itself (only in the full model).

The baseline model uses all features except `match`; the full model adds `match`. Fit once on each training split and predict held-out dates.

## Split and score

- **Development:** seven dates above; leave-one-date-out. Primary score is date-equal mean squared error of `y`; `gain = MSE(baseline) - MSE(full)` averaged across dates. Positive gain means the match feature improves held-out prediction. Also report the standardized match coefficient fitted on all development dates, per-date gains, pooled MSE, and the number of matched/unmatched opportunities.
- **Failure condition:** the pre-specified rule fails if date-mean gain <= 0, or the full-model match coefficient is not negative, or fewer than 5/7 dates have positive gain. If there are fewer than 20 matched development opportunities or fewer than 5 usable dates, label the test **underpowered/inconclusive** rather than a failure.
- **Uncertainty/controls:** exact two-sided sign-flip test on the seven date gains (all 2^7 sign patterns), 999 within-date cyclic shifts of `match` as a rotation null, leave-one-date-out refits (already the score), drop the date with the most opportunities, and report a `wrong-listener` rotation (match A's type to another eligible opportunity's `P_B` type in the same rec/date).
- **Reuse/transfer (reported separately from the primary):** refit the frozen model on development and score once on (a) the six later S01 dates using the max-count tag per date (`091 097 100 115 133 134` -> 2015-04-01, 2015-04-07, 2015-04-10, 2016-04-24, 2016-05-12, 2016-05-13), and (b) S05 `Haifa_annotations.csv` (SHA-256 `a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7`), using each Recording as the group and `SegmentWhale` as local role exactly as `type_switch.py`. These dates were used before; they are reuse checks, not independent replication.
- **Secondary type definition:** repeat the same primary LODO score with `ctype(c, secondary=False)` (click count only) and report it as sensitivity, not as a second claim.

## Data already examined and limits

I have read the repo's README, LOG, current/failed theories and the open-PR list, including prior S01/S05 dialogue analyses and outcomes. All S01/S05 dates and the original annotations are reused; this is **exploratory**, not a confirmation on unseen encounters. Local `Whale` labels do not verify individual identity, direct sound paths, hearing or attention; the 10 s horizon and 0.5 s margin are pre-specified analysis choices. No audio is redistributed. Source credit: S01 (Sharma et al., 2024, Project CETI/Dominica Sperm Whale Project, revision `7228c8e`) and S05 (Aluma et al., Haifa annotation CSV, 2023 birth encounter). Known open related work: #240-#274 (single-coda reply predictors), #252/#135/#257 (reply type/copying), #15 (click-count copying), #26/#4 (response structure), and #286 (movement after coda end).

## Reproduction after implementation

Expected command (inputs stay outside the checkout):

```sh
python3 -I experiments/match_latency.py "$D/S01/sperm-whale-dialogues.csv" --birth "$D/S05/Haifa_annotations.csv" --details
```

The script will check SHA-256, build the opportunity ledger, score the frozen baseline/full models, print the per-date table and controls, and expose a separate independent recount check. Expected counts and scores will be filled from the first run after this plan commit; the plan is never revised after scoring.
