# Does time without another listed click improve the next count?

2026-12-30 · @SeiOkami with Codex · Frozen before scoring · Exploratory reanalysis

At B's first marked click, A's latest annotated coda has supplied `k` marks. Does the elapsed time after the last mark improve a forecast of B's final listed count beyond what we can already infer from `k`? If longer waits make short endings more plausible and B's count responds to that information, a wait-conditioned ending estimate should score better than a count-only estimate. The rival is that the visible marks and the usual counts account for the apparent improvement. The opportunity is one recorded B onset, using only strictly earlier recorded marks to forecast the rest of that row.

[#5064](../../theories/failed/unfinished-count.md) compared a wait-conditioned estimate with a point mass at the visible count, unconditional A frequencies and five. It recovered A's own ending more accurately than its comparators but lost to five for B. Its controls do not isolate wait because they do not infer A's ending from `k` alone with the same donors. [#4240](../../theories/failed/copy-weight.md), [#3378](../../theories/failed/count-at-entry.md) and [#4912](../../theories/failed/count-window.md) altered copy weights or cue windows. [#1836](../../theories/failed/anticipated-ending.md) distinguished opening timing from the subsequent B onset, a different target. We have seen these published totals and plans. All seven dates are reused and there are no reserved encounters. This audit can resolve whether recorded elapsed time adds to this forecast on these rows. It cannot pass a listener-stage check.

## Inputs and groups

| File | Source and use | SHA-256 |
|---|---|---|
| `retag.csv` | [S19A at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), marks, sections, role and count | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| `sperm-whale-dialogues.csv` | [S01 at 7228c8e](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv), section and fault locators | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` |
| `rows.csv` | [S5064R at 63d1ada](https://github.com/sergey-nechaev/whales2human/blob/63d1ada93015fb58ac7662abbdc28ba1c56016ff/experiments/s19a-rows/rows.csv), exclusion lines only | `cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494` |
| `tools/coda-pairs.csv` | [S3092L](../../tools/coda-pairs.csv), both line columns of S19A entries, including partial links | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |

Collection by the Dominica Sperm Whale Project. S19A annotation and sequence research by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [*Bioacoustics* 2026](https://doi.org/10.1080/09524622.2026.2684665). S01 annotations used by Pratyusha Sharma and colleagues with Project CETI for [coda temporal structure, 2024](https://doi.org/10.1038/s41467-024-47221-8). These views overlap. Dataset terms are unclear. Keep originals and case output private. Publish aggregates and source locators.

Use the exact [#5064 split](../unfinished-count/plan.md#inputs-coverage-and-split), grouping by date including all matching S01, S19A and any S06 views of the same encounter. Fit on the other dates for each scored group. Individuals can recur across dates. Prefix the tag suffixes below with `sw`. Stop times in seconds use #5064's existing 30-second buffer.

| Group | S19A tag suffixes | Guarded tag | Stop |
|---|---|---|---:|
| 2014-04-16 | 106a, 106b | 106a | 30625 |
| 2014-04-24 | 114a, 114b | 114b | 23360 |
| 2014-04-29 | 119a, 119b | 119a | 33440 |
| 2015-03-02 | 061b | 061b | 26800 |
| 2015-03-19 | 078a, 078b, 078c | 078a | 35570 |
| 2015-03-26 | 085a | 085a | 34230 |
| 2015-03-31 | 090a, 090b | 090b | 32455 |

## The fixed opportunities

Reproduce #5064 in recorder time. Header is line 1. Focal 1.0 is B, focal 0.0 is pooled A. Restore the section of each `sw061b00` row by its unique matching S01 `sw061b*` section at equal decimal `TsTo`. Within tag and section, order by onset then line. Fail on tied B starts. First mark is `TsTo`. Reconstruct with successive positive decimal ICIs through the smaller of the declared count minus one and 40, stopping before a blank or nonpositive gap. Clip counts to six classes 3 through 8, pooling either tail.

At Q, a B start at time `t`, identify P, its previous B row in the same section, and L, P's latest mark strictly before `t`. Exclude first B rows and cases with `t - L > 30` s. Take B history from starts in `[t - 60, t)`, using each row's count strictly before `t`. The B forecast `p` puts half on P's visible count class and half on the add-one class frequencies of this history. The cue is the A mark with largest `u` satisfying `L < u < t`, breaking ties by higher source line. The cue's `k` includes every mark of that row through `u`. The age is `a = t - u`. The target `y` is Q's clipped final listed count. Cases without an A mark use `p` in every arm and appear in the flow and all-return sensitivity. Use identical cues in every comparison, including the guard. The #5064 replay anchors are 991 returns and 547 cues, and 311 returns and 169 cues after its guards. Stop and investigate a discrepancy before interpreting scores.

Verify that erasing later marks and adding a mark exactly at `t` preserves the selected cue, `k`, `a` and B history. This check does not validate the original retrospective row boundaries or focal label. There is no second receiver clock, direct arrival estimate, or prior movement measurement. A reconstructed wait means an interval to a recorded mark in a specific row. Missing annotations, especially near the surface, do not establish physical silence. Shared clicks, masking, echoes, and local role labels can make the recorder order disagree with what an animal heard.

## Match the estimate and change only the age

Use complete reconstructed A rows from training dates, with one vote each. Count-only assigns frequencies of final classes among rows with at least `k` marks. Age assigns frequencies from the same rows that have exactly `k` marks or whose next interval at position `k` is at least `a`. If a donor set is empty, use a point at clipped `k`; retain and count such forecasts. Each B forecast is (0.90p+0.10q), where `q` is the respective distribution from A. Also evaluate a point at five under the same mixture and cue gate for context.

The main score averages the paired difference `log2(P_age(y)) - log2(P_count(y))` across cued returns within date, then equally across dates. Report contributions by date, absolute scores versus B alone and five, all-return sensitivity, counts of support and fallback, and cases that gain, lose or tie. Report mean summed six-class squared error for A's own final label in the same two arms on the cued cases, using the same weighting, as a calibration diagnostic. Repeated uses of one A row count as separate forecast opportunities.

For the pairing check, exchange observed ages within tag, section, exact `k`, P's visible class, and #5064's recent indicator ((a le u-L)). For each forecast average scores using all other ages in the cell, weighting each position once. Singleton cells retain their own age. Keep the original cue, `k`, B history and training donors fixed. Report on the full cued sample and on the subset capable of receiving a distinct age. This preserves listed common contexts and can assign an age inconsistent with components of an individual original clock. It is a decoy, with no physical interpretation. No randomization test or independent-return error bar.

A useful age increment requires at least +0.01 bits per cued return over count-only, positive gains on at least five dates, positive equal-date gain for every leave-one-date-out rerun, and a strict gain over displaced ages on the movable subset across at least three dates. Rerun each omission with that date removed from both donors and targets. Give the omission range and the rerun without the date with most cued returns. For an exploratory signal worth following, also require lower error for A's own count and a positive incremental sign in the guarded rerun. If the inclusive primary gain is nonpositive, the specified age enhancement fails on these rows. A positive primary gain that misses a guard is inconclusive for useful improvement. If the age arm loses to five, its practical forecast remains weaker than the simple control regardless of the incremental verdict. No population inference from the date omissions.

## Retrospective guard

Follow [#5064's guards](../unfinished-count/plan.md#decision-and-attempts-to-break-it) and [known faults](../../tools/known-faults.md). Assign the first applicable flag per row in this order: outside the selected single tag, last mark at or after its stop, either side of an S19A cross-tag link, in #4592 repair flags, incomplete vector or any reconstructed gap below .015 s, or acoustic ambiguity. The last category flags both roles of any same-tag mark pair within .001 s inclusive, S19A lines 901–904, and `sw061b` starts at the S01 timestamps on lines 52 and 129. Among Q, P, all used B history rows and the selected A, use the earliest applicable reason in that ordered list. Reject the flagged opportunity with no substitution. Restrict donors to rows passing the same guards. Recompute estimates, pairing check and date means where supported. Report exclusions and unsupported dates. Full-row flags are retrospective sensitivities only. Their use omits some clock problems through the single-tag restrictions. No `TagOnTime`, cross-tag alignment, IPI or identity fields are used. The slot has no new waveform material for direct-path, tag-attachment or receiver validation.

## Reproduction and stopping

After committing the scorer, run `python -I experiments/recheck-count-before-wait/check.py DATA` from the repository root with Python 3.11 or later, replacing DATA with the folder of the three named input tables. Verify the hashes before reading. Use `--cases` to retain event IDs, exclusions and paired losses locally. Run a separate standard-library reconstruction with a chronological mark sweep and compare the decisive per-opportunity scores and date totals with the main replay. No refitting after seeing outcomes beyond prespecified omissions and guards. A further biological test needs new localized calls with independently validated arrivals and recipient movement.
