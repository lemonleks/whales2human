# Can the Atlantic echo finder use a cutoff chosen on other dates?

T-4607 retrospective methods audit · 2026-12-31 · @SeiOkami with Codex

[T-4607](../../discoveries/version-4.md) compared the published v3 and v4 one-hydrophone echo finders. In its Atlantic comparison at matched four-microphone support, the same date sample supplied the v4 cutoff and the evaluation. [#5228](../../tools/whale-minutes.md#some-are-the-propeller-of-a-ship) removed five recordings with tracks classified as propellers and found an advantage in that pooled calculation, after seeing the data. The question here is whether a cutoff chosen without the evaluation date still finds more referenced whale-minutes, with a comparable share of issued lines backed. The competing explanation is that the clean-data advantage depends on giving the calibration procedure access to the evaluation labels. The published aggregate findings, including the influence of the 22 February 2020 Virginia Canyons recording, are already known.

## Signal, clock and judge

A finder proposes a line of repeated direct-click-to-echo delays across a section of a single-hydrophone recording. The putative source is the tracking study's sperm whale. An echo from the surface is the expected second arrival. A repeated beat from machinery can also put later impulses along a line. T-4255's four-microphone judge uses a higher arrival or arrival from the same side to back a line. The two finders use the first microphone alone; the judge is a separate measurement on the same recording and includes that microphone. Same-side or higher arrivals and matches to a track can occur for other sources. Recording times and the stored relative midpoints and delays come from the common recording clock. This audit tests the stored assignment support after a recording finishes, so there is no recipient, causal sound arrival, or future animal response to estimate.

## Recording scope and exclusions

Use the eight voting deployments from T-4607: BLE2018-384, BLE2019-705, SAV2018-509, WIL2018-504, HAT2018-501, HAT2019-378, VAC2018-510 and VAC2019-510. Read exact cited Git blobs, including their compressed-byte digests below. Use recording keys of the form recorder underscore UTC start timestamp (YYYYMMDDThhmmssZ), with the date in the timestamp as the fold shared across all deployments and all rows of that recording. Verify manifest keys unique, every candidate or minute key present, timestamps and numeric fields valid, and that no selected file crosses UTC midnight. If a selected file's length exceeds the seconds remaining until midnight, stop and report a grouping conflict before using any score. Omit manifest rows with a nonempty error and report them. Of the stored lines use only the published old and new finders. Use all stored minute rows from these recordings with reference delay at least 26 ms. Retain reference row multiplicity as in T-4607. Dates with no line but some eligible reference rows, or lines but no eligible minute rows, remain in the fold set. Show excluded recording, line and reference-minute counts, and the included date and recording counts.

Apply the [#5228 propeller rule](../../tools/whale-minutes.md#some-are-the-propeller-of-a-ship) to every published track on those deployments. For each recorder join its tracks to the beat table on exact recorder, recording timestamp and local whale; require a unique one-to-one match. Exclude a whole recording from both calibration and scoring if any track has uneven at least 8 and power at least 6.00. Exclude the file rather than matching track numbers across tracking runs, and rather than assuming a proposed line belongs to a named track. All remaining rows use the original locked judge and reference selection; this isolates the effect of prospective cutoff selection. The two documented missed propellers at VAC2019-510 on 8 March 2020 at 18:01:01 and 18:21:01 UTC are a sensitivity exclusion, if present. The tracker can miss quiet or slowly clicking whales. Faults in vertical calibration, sea-floor depth and hydrophone placement can change the original judge/reference. This analysis does not recompute physical geometry, rerun the sound processing, or correct unmarked machine clicks. The set of lines without a reference judgment and all manifest exclusions are visible in the result.

All recordings come from the now-published T-4607 test and are reused. Cross-fitting avoids evaluation-date leakage in this recalibration. It cannot supply new biological encounters or reset the original study's validation history. No reserved recording or new release is used. Grouping by shared UTC date can still leave dependence across adjacent dates and recurring whales.

## Frozen comparison

Use the locked v3 collection at its published setting. Treat v4 as a post-filter on the already-issued locked v4 candidate collection; it may withhold candidates but cannot rerun the detector or introduce a line below its existing limit. At each held UTC date use all other eligible dates as training. Define a line as backed if its answer or side field is 1. If neither is 1 and either is 0, it is adjudicable and unbacked. If both are -1, it is unadjudicable. This is the T-4607 rule without the shifted controls. The training target is the v3 backed share among all adjudicable v3 training lines. Choose the lowest v4 score cutoff, among the distinct numeric scores of adjudicable v4 training lines, such that the adjudicable v4 training lines at or above it number at least 20 and meet or exceed the training v3 backed share. Include complete score ties. Compare exact ratios by cross-products. Require at least 20 adjudicable v3 training lines as well. If no cutoff qualifies, v4 issues none on that date and this comparison cannot support the positive claim. Apply the cutoff unchanged to all held-date v4 candidates, even when a candidate could not be judged. Report the cutoff, train targets, and abstentions by held date.

For each eligible reference minute, each finder gets one hit if at least one of its issued lines from the same recording satisfies both published matching conditions:

- Absolute difference between the line and minute midpoint is at most 20 s.
- Absolute difference between the reference delay and the line delay projected to the reference midpoint, minus 1 ms, is less than 4 ms. Projected delay is line ms plus line way times (minute mid minus line mid).

Use the stored numeric values and the parent Python calculation order (line ms + way * midpoint difference - 1 - reference ms). A line may match more than one published reference row, as in T-4607. A candidate without an adjudicable line label can still match a reference minute. We evaluate the stored same-minute match; the parent used a time-shift correction for a separate finding condition. Count same-minute misses, v3-only and v4-only minutes, and neither, with reference row locators and date summaries. Show all issuance and label counts, including unadjudicable candidates, by finder.

The score is v4 minus v3 in percentage points, first for matched reference minutes (same total minutes) and then for backed lines (each finder uses its adjudicable issued lines as denominator). Each numerator and denominator is summed over the held dates before taking the ratio. Publish 95% percentile intervals from 10,000 draws of UTC dates with replacement, each draw the same length as the number of unique dates, from ascending date order with Python Random seed 4607. Resample both finders together. The intervals use the already-cross-fitted decisions, so they summarize the date composition sensitivity of those decisions, conditional on the fitted cutoffs. Use the linearly interpolated sorted quantile at positions (B-1)*.025 and (B-1)*.975, where B is the number of valid draws for that metric; omit zero-denominator draws for that metric only, report the omitted count, and require 95% of draws valid. As a direct cutoff refit sensitivity, remove the date with most eligible reference rows, breaking ties by earliest date, before fitting and evaluating the full procedure again. As secondary comparisons, use the same cross-fitting with no propeller exclusion and with the two known missed cases added to the primary exclusion. For context only, also apply a single cutoff selected by the identical calibration rule on the whole primary cohort and evaluate there, with no inference from the pooled evaluation. These comparisons may diagnose why scores move. Only the screened, held-date comparison can satisfy the prespecified decision.

Declare a held-date advantage only with at least 20 UTC dates with reference minutes, no cutoff abstentions, the lower interval bound for match gain above zero, and the lower interval bound for the backed-share difference above -3 percentage points. This is a noninferiority allowance, not a demonstration of equal support. Three points is the declared maximum tolerable loss of judge backing, close to the parent study's three-per-hundred tolerance for a different safety endpoint and more demanding than the parent's absolute 60% backing floor. Also require both point-estimate conditions (gain above zero and backed difference above -3 points) to survive the dominant-date removal. With adequate denominators, a match-gain upper bound at or below zero, or a backed-share upper bound at or below -3 points, counts against the advantage. Otherwise record the comparison as inconclusive. A detectable gain here addresses the recorded detector-selection question, while the backed share is only a proxy for correct source attribution. Quantify whether coverage permits the result; do not revise the locked finder, thresholds or cohort after seeing the scores.

## Inputs, credit and replay

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) were collected by the University of New Hampshire and JASCO Applied Sciences, archived by NOAA NCEI, and retain their terms. The voting sample uses SADEON. @Tenischev froze the finder comparison and the [comparison tables](../../discoveries/version-4.md), using [T-4255](../../discoveries/one-against-four.md) and array tracking by @abarsegov and calibration and track tables by @lemonleks. [T-4601](https://github.com/DenisSergeevitch/whales2human/pull/4601) independently documented the echosounder failure; [T-5021](../../discoveries/california-test.md) tested transfer of the mended finder in California. #5228, by @lemonleks with an independent sample check by @cheack, documented propeller tracks and reran the pooled Atlantic comparison. No audio or third-party data rows will be redistributed.

Git revision for Atlantic manifests and evidence tables: 39df4cc25ff3271bc66df2bb73a8aa34e459c36d. SHA-256 of compressed bytes, paths relative to experiments/echo-version-4/new:

```text
87e3da75d98a6120822bfc7261c9c2a835ed2cfae36d30e6de1efd90286d59c7 atlantic-recordings.csv.gz
aa39845b2d9bb64c69499dbe6371f8cc0390a332ff7be3811f33c1dab6e0946e atlantic-lines.csv.gz
a8be314235e68e11cd5f34cf0e61b6a01df3ae06868d4f4d7ed9f37ee0315677 atlantic-minutes.csv.gz
```

Git revision for propeller screening data: dfb6265327f568eb399cbf8bfa17026538b8e67e. Paths relative to experiments/whale-minutes:

```text
8a762ec685005ed0146476366aed58b6a46c82ca8ecd444de815834919d24421 beats.csv.gz
f06cf36c66e800dc89687bea73bab281bc5138633b2089e8c46201f1222369a4 whales/BLE2018-384.csv.gz
db316cbfee1c328bfce056ba338da943fc9de7219ef532c56378b2973bc53f6e whales/BLE2019-705.csv.gz
b6d4bee424e63963bf634969441f0b8d214932bab09ec1f2b853aa3cb6149144 whales/SAV2018-509.csv.gz
2fd3e6686ee714caf626612f03eb74e6cd36145f9bf3ba56c386a9d6fd89e08e whales/WIL2018-504.csv.gz
aede0fa88516a820216e7320afe9b4da544963369005088c8a5f470f5e501df2 whales/HAT2018-501.csv.gz
34d1083141bbbffe3aaec9f6c2d71eaf6b3d31c0831727046dc20b77c20ca26e whales/HAT2019-378.csv.gz
ac5cba2e7f6eb325f0e575dac3292d7610b33b7f6fa24ccbc338931c74e87265 whales/VAC2018-510.csv.gz
cd95f24a0752de8038da8c0f8510142795dbfb87f378fc33aa6e4365a87ab0b0 whales/VAC2019-510.csv.gz
```

From the repository root, using Git and Python 3:

```sh
python -I -B experiments/recheck-atlantic-finder-cutoff/check.py --self-test
python -I -B experiments/recheck-atlantic-finder-cutoff/check.py
python -I -B experiments/recheck-atlantic-finder-cutoff/verify.py
```

Freeze both programs before reading the published individual outcomes. The synthetic test should show that changing only held-date labels leaves its cutoff unchanged even if the pooled cutoff changes, and that the two cutoffs agree when the held labels do not move the calibration decision. The independent program will rebuild the screening, folds, and primary hit, backed and issuance totals by an alternative calculation.
