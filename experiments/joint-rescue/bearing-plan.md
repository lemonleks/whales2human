# Can the opposite bearing expose a false peak?

31 December 2026 · [T-4992](../../theories/current/joint-rescue.md) · @eugeneasib with OpenAI Codex · [S4992M](../../SOURCES.md#s4992m), original MIT simulator, steering and paired comparison [at 58711a1e931d504ec7ee38b1eda421639a45f418](https://github.com/DenisSergeevitch/whales2human/tree/58711a1e931d504ec7ee38b1eda421639a45f418/experiments/joint-rescue).

## Before scoring

[Noise scaling](noise-budget.md) lost 58 weak hits and gained seven at 25 alarms. In [the polarity study](pulse-sign.md) 17 of 19 additions survived target removal. In [the four-peak study](peak-support.md) all seven weak votes of the minimum were already covered and neither rule found a weak V Free target. Those results are known. No scores from the following fresh groups have been seen.

Predict the presence of a commanded train after one 256 ms synthetic window. The previous wide sum uses the coherent amplitude and residual energy at the commanded delays. The distribution of that residual over other spatial patterns can still differ. An isolated interfering peak might focus at both the commanded and opposite delays. Penalizing that coincidence before choosing a path might lower the alarm cut enough to recover weaker trains. An antipode is a fixed comparison, not an estimate of the true rival. A sidelobe or clock drift may instead cancel a true arrival. Unlike [steer.extra](steer.py) we do not fit a nuisance direction. Unlike [the rhythm question](https://github.com/DenisSergeevitch/whales2human/pull/5154) this tests presence and joint misses.

## Frozen comparison

1. Use only the four channels and commanded delays t from [freefield.draw](freefield.py). N and V, Free and Double, keep replacements. Even indices are weak, odd strong. For each panel-index keep both labels and all eight views (two arms by offsets 0 through 3) together. No recordings, dates, caller, listener, behavior, training or fitted parameters.
2. Reuse [peak_support.py](peak_support.py) with the same pre-decimation Fourier shifts, bands, four-bin maxima and four-mark sum paths. Compute the complex waves for both t and −t. At each band and decimated position 32 through 943, D is half the magnitude of the sum of four complex channels and A is their total squared magnitude. L is half the square root of the mean A over positions −31 through −8 and +8 through +31 relative to the mark, floored at 1e−6. Let M = D − 0.45 sqrt(max(0, A − D²)). Use + and − subscripts for the two delay vectors.
3. Shared E and wide control U use M+/L+. Their gaps are [30,34] and [23,51] bins respectively. As before one gap may instead have double the limits. Wide K uses (M+ − 0.5 D−)/L+. Reverse J uses (M− − 0.5 D+)/L−. The half penalty discounts a shared response without a hard veto. Apply it at the same sample and band before maxima. Find each best path independently. B = E or U, H = E or K, R = E or J. Count a view once. Compare H against B and against R at their respective matched alarm counts.
4. Verify E and U against the original code, K and J under delay reversal, global sign inversion and direct path arithmetic within 1e−9 on N Free 8590000–8590009. Check coincident beams at zero command. Stop on failed arithmetic. Calibration backgrounds 8600000–8601999. Each component must strictly exceed the largest cell-specific sixth highest score across 16 cells. This permits at most five component alarms per 2,000 per cell. Freeze before development 8610000–8610999, then check 8620000–8621999. No changes after development. Report Silent separately for each offset using the first 500 indices per panel of each split without replacements. These are repeated groups.
5. For each pair of unions, raise only their second thresholds, retaining the greatest common attainable pooled background count and the smallest increases to reach it. Drop tied values together. This descriptive comparison uses evaluation backgrounds. Do not deploy or transfer its thresholds. Count added and lost hits. Tabulate H-only weak hits at frozen cuts by replacement and whether H stops firing on the paired background. A replacement changes another train, so only unchanged backgrounds test removal.

## What could this study detect?

On the check require at least 30% fewer joint weak misses against B, both frozen and matched, with both lower 95% limits positive. Use 100 times (B misses − H misses) / B misses. If no denominator, withhold success. Use [support_report.py](support_report.py) with the new index ranges. Draw 2,000 paired bootstrap samples within panels over whole even-index groups with replacement, seed 1709, conditional on thresholds. Require no weak or strong hit loss in any cell by count and positive weak hits in every cell at both comparisons. Keep B and H alarms at or below 1% overall, in every cell, on each weak-background cell and each eligible Silent panel-offset. Require complete coverage, no refusals, active U beyond E, more weak hits than R at equal cost and disappearance of a majority of H-only weak hits on unchanged backgrounds. Zero additions fail this last test. Any failed requirement rejects the method. No retuning. Independently recount the decisions from score tails with [support_audit.py](support_audit.py). This is an arithmetic check, not a field validation or an independent machine replay.

Windows x64, CPython 3.12, NumPy 2.3.5, SciPy 1.17.0, six workers, one numerical thread each. Use a fresh writable DIR with the pinned scripts alongside the following driver.

```text
python -IB bearing_contrast.py DIR identity
python -IB bearing_contrast.py DIR cal
python -IB bearing_contrast.py DIR dev
python -IB bearing_contrast.py DIR check
python -IB bearing_contrast.py DIR audit
```
