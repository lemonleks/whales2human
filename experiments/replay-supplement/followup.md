# Which gains survive a change of date or a missing class?

T-5069 · @Grigory1606 with OpenAI Codex · [scope](plan-review.md) · [parent](README.md) · [review by Yevgeniy Movsesov](https://github.com/DenisSergeevitch/whales2human/pull/5457#pullrequestreview-6583755009)

These are post hoc checks on the same encounters. We credit Movsesov for identifying the missing optimum, the single-start contribution, the metronome sensitivity and the decimal tie. His independent refit of 38 sets is reported in the review. Here we rechecked all 38 archived case tables and separately ran 51 metronome comparisons. No new discovery or change to the original May decision.

## Correction to entry 2

**Withdraw the interpretation of all four pooled free-intercept gains.** In the March 19 2015 fold, none of 807 training cases has the reference outcome (three clicks). Four of 83 test cases do. Adding c > 0 to all eight other intercepts changes each training loss in nats by log(1 − p₃ + p₃ exp(−c)) < 0 while leaving the slope penalty unchanged. There is no finite optimum. The two fits can approach their limiting training scores with different offsets, so their difference on those four cases can be arbitrary.

[Full precision](support.txt), bits per outcome. Columns give the default and tight fits. “All” leaks test frequencies and is only a diagnostic.

|Intercepts, prior|890 pooled|886 supported|4 unsupported|March 19|
|---|---:|---:|---:|---:|
|Free, train|.014664 / .021551|.012598 / .012587|.472411 / 2.007111|.035579 / .109563|
|Free, all|.001202 / .003854|.013002 / .012973|−2.612620 / −2.016007|−.112889 / −.084175|
|L2, train|.014238 / .014226|.013528 / .013516|.171463 / .171344|.021752 / .021754|

Adding 80 to the baseline intercepts and 80 ± 83 ln(2)/4 to the cue intercepts gives March scores −0.890437 and +1.109563 without worsening either training fit. The supported-only +0.012587 conditions on the realized class. It does not evaluate the full task. Penalized intercepts define a different estimator. The tight penalized equal-date gain is +0.006503.

## Entry 28 · One start on April 16 2014

At sw106a 10013.6878 s, B's ten clicks fall in 6+ in both tables. A's 23 clicks become 9 + 7 + 7. Both histories and training data can change. For each table take g = log₂(P₂/P₁) for the observed class. The event contribution is g₀₁/N₀₁ − g₁₉/N₁₉. The last columns remove it from scoring and change each denominator, without refitting.

|Mode|S01 minus S19A mean|Event contribution|Other S19A|Other S01|
|---|---:|---:|---:|---:|
|Retrospective|.017127|.015867|−.016153|−.014890|
|Motion|.041665|.021793|−.021702|−.001795|
|Strict|.014736|.016004|−.013674|−.014944|
|Output|.065530|.026311|−.037972|.001316|

The event accounts for about 93% of the retrospective difference and .026311 of .031846 from nine changed A starts in output. The archived total .01712690 differs from the review's refit .017125 by about two millionths. The [prefix](superseded.tsv) with 399 S01 rows remains superseded. No causal effect of punctuation follows.

## Rhythm versus the padded uniform metronome

At known B onsets predict the count class. Compare M2 with the same model using equal interval fractions within A and zeros after its end. Both retain length information. B here denotes the summed-clock repair and E the S01-clock repair. Gain in bits per onset, 95% percentile intervals over 10,000 resampled dates with seed 4241. Drop the date before training and testing, refitting all remaining folds.

|Repair, mode|14 dates (N)|95% interval|Without April 12 2016 (N)|
|---|---:|---:|---:|
|B motion|.004728 (611)|[−.007528, .017744]|−.019191 (587)|
|B strict|.002399 (626)|[−.009201, .016324]|−.021391 (602)|
|B output|.003208 (611)|[−.008792, .015422]|−.021691 (587)|
|E motion|.004724 (611)|[−.007521, .017682]|−.019134 (587)|
|E strict|.002386 (626)|[−.009194, .016312]|−.021376 (602)|
|E output|.003190 (611)|[−.008785, .015216]|−.021679 (587)|

[All 51 comparisons](folds.txt) give repair, mode, omission, N, mean, lower and upper limits. E also turns negative in all modes without March 2 2015, in strict without March 31 2015 and in output without April 16 2014. No stable advantage. B only tests the specified April deletion.

## Entry 14 · Three clocks

S19A line 176 gives 7182.5412 + 1.1673235 = 7183.7085235 s. The binary export gives .708523 and decimal half-even gives .708524. At exact within-tag equality against S01, the stored B motion forecasts yield 581 matches (−.00391549 bits), the exact sums 580 (−.00386457), decimal six places 582 (−.00391765). [Nine affected starts](times.jsonl) include the tie omitted from the earlier eight-row lookup. The original stored-score comparison stands.

## Archive reconciliation

The [ledger](ledger.jsonl) uses [category, relative source label, SHA-256 of source file, derived payload]. Statistics arrays are [count, minimum, mean, maximum]. The source labels identify the original work tree. They are not download locations. Counts overlap across variants.

|Category|Evidence and limits|
|---|---|
|01–02|[maxima.py](maxima.py) emits all 999 maxima for each panel. Model ID 120 relative gain .12335897 on 68 pairs and .11184993 on 70. All 999 maxima across 20,000 models meet each threshold (plus-one p = 1). This is a family maximum comparison. For winner ID 2729, 686 and 785 exceedances give .687 and .786. The two archived arrays agree within 9e−16.|
|03–05|[support.py](support.py) and the correction above. 3,560 case scores grouped by penalty, tight tolerance, date and support, plus weight file digests. Both binary flags precede the date.|
|06|Four versions of #4236/#4240/#4604. Counts by tag, opening, context, rhythm and weight logs. Original context has 225 changes, 991 gaps, 547 cues and −.01720235 gain.|
|07|38 case files, 22,394 rows across variants. Ranges and means of observed-class probabilities and gains, checked against [models](models.tsv).|
|08|13 matched files, 5,725 rows. Gain, donor control and paired difference summaries plus 200 substitution gains per file.|
|09–10|All 13 nested loss rows and 54 logit contribution rows including scales and weights.|
|11|Four archived joins grouped by membership and pairing. The retrospective CSV is the obsolete prefix (+.01798339). Use the full calculation above.|
|12|5,735 date values in 475 study/version/specification groups, verified across three copies. The date omissions in [#5069](https://github.com/DenisSergeevitch/whales2human/pull/5069) already have public p-values.|
|13|58 timing classifications and clock set comparisons.|
|14–15|ID 81 calibration and mask diagnostics, IDs 136/137 exclusion and winning-position logs.|
|16|ID 63 expected 8048/8294/9321. Clicks, both and exact give 8055/8289/9325, 8085/8361/9313 and 8069/8361/9313. Retain the failed assertions and ID 64 cell diagnostics.|
|17|IDs 109, 119 and 51 directional, selection and calibration output.|
|18|IDs 26/27 and 31. Pair counts by tag, scalar scores, invariant checks and foreign-history logs. Eligible pairs 374 original, 381 clicks, 382 both and exact.|
|19|ID 841 interval counts by phase/date, donor diagnostics and 39 recovered output files. Duplicate outputs use digests. Every distinct output is included in full, including the two previously truncated reports. Partial logs do not establish successful replication.|
|20|ID 2729. All 278 predictions, 463 deletions and 16 score rows. See [review.py](review.py) for refits.|
|21|2,149 inventory entries by category including 418 code entries. Technical receipts, drafts, repeated files and failure traces are provenance. No additional biological test is inferred.|

## Reproduce

From the repository root, Python 3.12. The first two commands use only the standard library. The third uses NumPy 2.3.5. Expect the clock and event table above, 211 archive records and two ID120 lines ending in 999.

```bash
p="$PWD/experiments/replay-supplement"
python3 -IB "$p/events.py"
python3 -IB "$p/verify.py"
python3 -IB "$p/maxima.py" "$p"
```

For refits use SciPy 1.17.0, pandas 2.2.3 and xlrd 2.0.2 with the parent dependencies. Follow [rhythm-repair](../rhythm-repair/README.md) for DATA (including original retag.csv) and FIX, keeping both and all scratch files outside the checkout. Use an absolute DATA path. Set REPLAY to the printed Replay directory. Compare floating output to [support.txt](support.txt) and [folds.txt](folds.txt) subject to solver and platform variation. Free-intercept scores are deliberately unstable.

```bash
tmp=$(mktemp -d)
git show df7d0d72aa0d155ad5e4bab115cdb4a3984901b5:experiments/two-back/run.py > "$tmp/run.py"
python3 -IB "$p/support.py" "$tmp/run.py" "$DATA/retag.csv"
bash experiments/rhythm-repair/run.sh "$DATA" "$FIX"
(cd "$REPLAY" && python3 -IB "$p/refit.py")
python3 -IB "$p/clock.py" "$DATA/retag.csv" "$FIX/rows.csv" "$p/inputs.jsonl" | diff - "$p/times.jsonl"
```

For provenance only, from the historical archive root use `python3 -IB "$p/archive.py" "$p" | python3 -IB "$p/verify.py" "$p"` and `python3 -IB "$p/extra.py" | diff - "$p/additional.json"`. The latter exports N, summed gain and focal gain for strict and output. These extraction commands require the original archive. The offline checks use the shipped derived extracts. The commands below recover the derived tables, assignments and ID 1070 fits without access to the private archive. Raw recordings, raw source tables, fitted objects and private working files are excluded. See the [original credit and input links](README.md).

## Row-level recovery after the first export

The first export kept only the outer 24 lines of two reports. The size rule has been removed. [verify.py](verify.py) now checks the full lengths, 832 and 2,584, and rejects the omission marker. The ledger contains each distinct report once and identifies repeated output by its decompressed digest.

* **ID 1047** ([third-click transfer](../../theories/failed/third-click.md)). Across 750 cases on four dates, the reported saving was 0.558 ms. Without July 8 2023 it was −0.376 ms on 106. On the 84 May trials it was −0.915 ms, on 44 focal B trials +0.529 ms, and on 29 audio passes −0.240 ms. Substituting the alternate May tag gave −0.793 ms over 719 cases. The 716 rotatable trials lost 0.850 ms. The hindsight maximum saving of 0.859588 ms used the answers. These overlapping contrasts do not establish transfer.
* **ID 350** ([early entry](../../theories/failed/early-entry.md)). The 2,513 case lines include 433 development, 108 transfer, 1,011 July 8 and 961 synthetic cases. The reported loss reductions in that order were −0.0009315, +0.0004855, −0.0002464 and +0.0000357. Only two transfer cases were flagged. Omitting April 12, May 20 or May 23 gives +0.0005967, +0.0001435 or +0.0007163. The rotation tail is 0.167. Synthetic cases and repeated views do not add independent encounters.

### Recover the derived tables without the author's tree

From the repository root, use a fresh directory outside the checkout. The first command after setup needs only Python 3.12. To check hashes in memory, omit the output argument. Use pandas 2.2.3 for the joins.

```bash
p="$PWD/experiments/replay-supplement"
work=$(mktemp -d)
python3 -IB "$p/rows.py" check "$work/export"
mkdir "$work/joins"
python3 -IB "$p/joins.py" "$work/export" "$work/joins"
(cd "$work/export" && python3 -IB "$p/extra.py") | diff - "$p/additional.json"
```

[rows.py](rows.py) verifies all 206 relative paths against their SHA-256 digests, including 62 exact copies. It checks both log probability ratios on 22,394 predictions. [design](design.jsonl) indexes 2,035 unique case descriptions by zero-based position. In [motion](motion.jsonl), [strict](strict.jsonl), [output](output.jsonl) and [retrospective](retrospective.jsonl), that index precedes the original score columns. The reconstruction retains decimal text and row order. Four complete-case tables add 2,475 selection rows. The totals count stored variants.

[controls](controls.jsonl) includes 659 group rows, 5,725 donor assignments and controls, 2,600 substitutions, 1,158 combination predictions, nested losses, 58 timing labels, 1,645 case and 570 event lines across distinct first-study tables, plus diagnostic traces. [links](links.jsonl) includes the four distinct nested score reports, three distinct invariant checks and 1,827 pair rows. [aliases](aliases.jsonl) restores identical copies by digest. To rebuild an extract from the original working tree run `python3 -IB "$p/rows.py" pack motion` or replace motion with another file stem.

The five reconstructed joins must contain 587, 602, 587, 602 and 597 rows respectively. The last is explicitly obsolete. The resulting CSVs matched the historical files byte for byte, including the 602-row corrected retrospective table. The code reconstructs recorded forecasts and contributions. It does not retrain 38 models.

### Recreate restricted working files locally

Use the original S19A retag.csv from the DATA directory above. No May audio is needed for these steps. The pinned source scripts come from the upstream Git history. Use the same NumPy and SciPy versions as above.

```bash
rev=df7d0d72aa0d155ad5e4bab115cdb4a3984901b5
git show "$rev:experiments/two-back/run.py" > "$work/run.py"
for f in quietjoin_donor quietjoin_transfer; do
    git show "$rev:experiments/$f.py" > "$work/$f.py"
done
python3 -IB "$p/support.py" "$work/run.py" "$DATA/retag.csv" "$work"
python3 -IB "$p/windows.py" "$work" "$DATA/retag.csv" "$work/windows.tsv"
```

The optional output argument on [support.py](support.py) writes all 3,560 held-out rows (four training-prior configurations × 890) plus the original full development fit. [windows.py](windows.py) regenerates the 278 ID 841 windows. Expected SHA-256 values for the uncompressed files on the tested platform follow. Optimizer or BLAS differences can affect the first two.

```text
ace8595d5f2a66074b6ae4c7569047a0364d1a01475498123f51a9bb252a0265  cases.csv
2d5c0b17815eac37785e030f760f31d95085d08dd2debf02678c327ae83f387c  weights.json
d0fc7d3bd43e34a2db86c07178c659011a9bf0c6dfa5ac1c1d5c7960eeaefaee  windows.tsv
```

The private archive is still needed to audit original collection provenance and regenerate the entire ledger directly from its historical file paths. No source recordings, fitted objects or full private archive are included.

## Line audit of the saved runs

The previous case export preserved the main predictions but omitted sensitivity estimates printed only on stdout. [All 156 score rows](sensitivity.tsv) now include the source log, line number and SHA-256. The 45 requested rows are the five checks below on clicks, sum and s01, in motion, output and retrospective modes. Motion and retrospective repeat the same five refits within each repair, leaving 30 distinct rows when the mode label and provenance are ignored. These are exploratory checks of the same encounters. The parent [repair replay](../rhythm-repair/README.md) already ran these checks.

The original 14-date sum/motion setting gives +0.00473 bits per known focal onset versus the uniform padded metronome (611 cases). With the stricter isolation filter the point estimate is −0.03797 (171 cases). Both intervals cover zero. Changing the selected cases and refitting can change the sign. This comparison cannot identify a causal effect of overlap.

|Sum clock, motion|N|M1 − M0|M2 − M1|M2 − metronome|95% interval for last column|
|---|---:|---:|---:|---:|---:|
|Minimum gap 0.20 s|616|−.01628|−.01534|+.00402|[−.00936, .01681]|
|Minimum gap 0.50 s|606|−.01834|−.00929|+.00794|[−.00750, .02470]|
|Information cut 10 ms earlier|611|−.01572|−.00848|+.00476|[−.00746, .01775]|
|Complete cue, zero minimum gap|626|−.01708|−.01702|+.00240|[−.00920, .01632]|
|Complete and isolated|171|−.00914|−.02246|−.03797|[−.07701, .02707]|

The gap is measured from the last visible click of the selected nonfocal coda to the information cutoff. The upper bound from that click to B onset stays at five seconds. The isolated filter also rejects other overlap and preceding focal histories extending into the cue. Completeness is retrospective. The three comparisons are log probability differences in bits, positive favoring the first model. Intervals use the parent date bootstrap above. The TSV preserves the original five-place rounding.

* Across the nine repaired isolation rows the last gain ranges from −.03812 to −.01046. All 45 repaired sensitivity intervals for this comparison include zero.
* The other 111 rows include 15 original-data counterparts and 96 main, tag-deletion, regularization and donor-eligible fits across four versions and four modes. Strict does not repeat the five filter checks. In the repaired versions, omitting 061b gives −.05003 to −.01649 across 12 rows, while the donor-eligible subset gives +.00479 to +.01982. All these intervals cover zero. The matched fit still compares against the metronome. Its shuffled-donor control is separate.
* Rows 0.01 and 1 change the inverse regularization strength from 0.1. The repaired gains range from −.00366 to +.00060 and −.03670 to +.00708 respectively. Neither range supports a stable advantage.
* ID 63 diagnostic assertions in the partial runs above also reported maximum relative deviations 0.00086978 (clicks) and 0.00807813 (both and exact) from the expected count vector. These are the maximum absolute count differences divided elementwise by the respective expected counts, before rounding. They are data integrity checks.

### Other captured outputs

The five trace files index 835 nonempty paths and 582 distinct original file hashes across groups. Each entry is [relative label, SHA-256 of original bytes, lines or earlier identical label within the group]. Repeated lines retain their positions. The six marked parameter lines in five model outputs are represented by their hashes. A trace can be a partial run, a repeat of published results, or a program usage message. Its presence does not establish a successful exit. Refer to the [audit](../s19a-replay-audit/README.md) for run status. Labels below identify the historical working tree, not paths to upstream source data.

|Trace|Paths|Coverage|
|---|---:|---|
|[Rhythm](trace-rhythm.jsonl)|57|All 16 base and repaired logs, main and alternate clocks, exclusion counts, class counts, tag and subset checks|
|[Panels](trace-panels.jsonl)|309|Date contributions and summaries, selected-case outputs, comparison diagnostics and first-study selections|
|[Lower IDs](trace-low.jsonl)|320|Historical stdout for IDs below 200, including the relinked ID 67 check|
|[Higher IDs](trace-high.jsonl)|128|Historical stdout for IDs 200 and higher, including earlier partial versions of the recovered runs|
|[Checks](trace-checks.jsonl)|21|Earlier role, context, timing, sequence, donor and overlap diagnostics, including the corrected join and failed count assertions|

For example, the early and expanded ID 6 development captures report pooled gains −.0364 on 26 units and −.0832 on 37. The ID 11 C1 date means change from −1.479 to −.636 squared degrees and C3 from −1.028 to −.623. These repeat the historical comparisons, with no fresh held-out date. In the timing checks a click by another animal still cannot certify exhaustive focal annotations.

### Verify or rebuild

From the repository root with Python 3.12. The first verification needs only the standard library. The second uses NumPy 2.3.5 to reconstruct all 16 control summaries from the released donor and substitution tables, including the date intervals and exceedance counts.

```bash
p="$PWD/experiments/replay-supplement"
python3 -IB "$p/logcheck.py"
python3 -IB "$p/logcheck.py" table | cmp - "$p/sensitivity.tsv"
scratch=$(mktemp -d)
python3 -IB "$p/rows.py" check "$scratch/export"
python3 -IB "$p/logcheck.py" "$scratch/export"
```

For fresh fits use the Replay directory from the parent run above. [refit_logs.py](refit_logs.py) checks the four program hashes, executes the scoring portion without writing case tables, then compares every printed selection and fit line before the substitution loop with the replay logs. Expect 16 lines (12 checked lines per ordinary mode and 7 per strict run). It uses the parent data, dependencies and date splits. Different optimizers may change rounded values. Compare the parent logs to the submitted table separately with the SHA-256 column.

```bash
(cd "$REPLAY" && python3 -IB "$p/refit_logs.py")
```

For historical provenance only, from the author's historical working root, with TEMP pointing at its accompanying temporary tree, run `python3 -IB "$p/logcheck.py" pack rhythm "$TEMP"` and repeat for panels, low, high and checks. This last extraction needs the archived files. The preceding verification uses public evidence. Service logs, private paths, source datasets, installation errors and duplicate repository snapshots are outside the published result tables. This audit cannot classify lost files or certify the absence of every equivalent result elsewhere.
