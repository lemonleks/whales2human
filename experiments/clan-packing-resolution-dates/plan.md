# Does the T-4561 expansion result survive matching recording days and timing resolution?

2026-12-31, @antonakulov with OpenAI Codex. Exploratory calculation check and sensitivity analysis.

[T-4561](../../theories/current/clan-acoustic-packing.md) and this audit share the entire [S02](../../SOURCES.md#s02-pacific-codas) Pacific catalogue. If richer repertoires still occupy a wider range of rhythm and tempo at equal numbers of days and calls per day after removing coarse rows, that weakens the sampling explanation. The earlier result, its sensitivities, a preliminary estimate of 1,915/2,276 missed coarse rows and a possible rho +0.6786 (p 0.1095) were known. I checked headers, input versions, prior work and date capacities before this plan. No tuning to match those estimates. This resolves a question about robustness only. There are no fresh encounters, split, caller or recipient assignments, prediction time, response, horizon or progress claim. Days may share animals or campaigns. No attempt to join S19 or S20 or to infer coverage across midnight.

## Inputs and stopping conditions

Both offline programs check this plan's SHA-256 and every file below before scoring. Paths are repository-relative except S02, relative to WHALES_DATA_DIR (default ~/whales2human-inputs). Parent programs are provenance only. Neither is executed or imported. The renderer pin below includes the planned static link to this audit, its original hash at 7d9d69540a was 5be7785002588af56cc63d4f8225e1497d88c9097cf6d80a33c5b00ebfc7c905.

```text
96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf  S02/pacific_coda_data.csv
ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049  tools/known-faults.csv
909bbd509ec26a66d38683d83e06220470ceaa32bb2141baf08a36f38b20352b  experiments/pacific-steps/coarse.py
38f24aeab23a2bf306e6b99abf6a6b930aa0b179e51cb09425d9057a973123f6  experiments/clan-acoustic-packing/plan.md
dcb79491d4b25fd04ba5ef4b93705171ac47620051aff18a149d34fcc5edf96d  experiments/clan-acoustic-packing/score.py
1c7c2593bc77496c9cf3db455691b18b1bce662f99765330ccc64ba488fef709  experiments/clan-acoustic-packing/check.py
52a5484b86517237c78938807fd04fe8329995aa656de9b1fa0e861e084e7880  experiments/clan-acoustic-packing/results.json
e7edefa54b215ebb743fdd77ee1f622496d02dbe6c0f0347499b7e0af81f9083  experiments/clan-acoustic-packing/report.md
b1ccb939694679522bf5a2b2e52c50916d6ea7c1f153fb45cd0defe8fb82a6d5  experiments/clan-acoustic-packing/render_reports.py
```

## Rebuild before changing anything

Follow the [parent plan](../clan-acoustic-packing/plan.md) and [scorer](../clan-acoustic-packing/score.py).

1. Read UTF-8 with BOM, strip fields, reject missing clan_name, coda_type, grpvar or loc (empty, #N/A, NA, UNK ignoring case), then require integer nclicks 3..31, integer year 1900..2100, first nclicks minus one finite gaps in (0.02,3] seconds and blank or zero tail through ICI30. Keep first per date string, grpvar, clan, loc, type, click count and gap tuple rounded to six decimals in CSV order. Preserve near doubles. Ignore coda_number as text. Keep date exceptions for row-based replay and resolution-only analysis. Require all four S02 fault IDs in [the register](../../tools/known-faults.csv), including coda-odd-rows, pacific-coda-number, pacific-dates and pacific-coarse-days.
2. Use seven clans in lexical order, each with at least 500 codas. Reset CPython random.Random(20261228) per arm and sample size. For 200 draws, then each clan, sample 500 rows without replacement from that clan in file order using sample. Repeat for 300 and separately take all rows once. Within draw and clan retain (type, click count) classes with at least five rows. K counts these classes. Average vectors (natural log of summed gaps, each gap divided by that sum) by class. Within each click count with at least two retained classes take each class centroid's Euclidean distance to their unweighted center (Spread) and closest other centroid (NND). Mean over participating classes, then average each metric and K over draws per clan. Require paired classes in every draw.
3. Correlate clan means of K and Spread, also K and NND, by Spearman (midranks). Count all 5,040 outcome permutations with absolute rho at least observed minus 1e-12, divide by 5,040 for two-sided p. Re-rank after removing each clan from the means. Parent expansion needs Spread rho >= 0.75, p <= 0.05, positive 300 and full rhos and >=6 positive deletions. Crowding mirrors this with NND rho <= -0.75 and negative signs. Require expansion alone.
4. Gate against [results.json](../clan-acoustic-packing/results.json). Match the full hygiene counts (24,237 raw, 22,013 kept), clan sizes, K, Spread and NND means, both rhos and two-sided p for 500, 300, full and the parent's 500-row fine-grid arm, plus both primary deletion series and verdict. Absolute tolerance 1e-10 for floats. The old fine-grid arm keeps a row if any used gap in seconds has round(gap * 1000) % 10 nonzero. It never gated the original primary. Any input or replay mismatch stops as INCONCLUSIVE before testing robustness.

## One robustness decision

Use the [T-3399 coarse-row rule](../pacific-steps/README.md#the-days) for the 12.5 ms steps as stored. Flag a row dated 1992-06-01 through 1993-04-30 inclusive with at least one positive ICI and every positive ICI through ICI30 strictly within 0.051 ms of a multiple of 5 ms. The values were rounded, so literal divisibility by 12.5 is inappropriate. Require 2,276 flags on 21 raw dates. Drop flagged rows after parent deduplication. Keep finer rows on mixed days.

For date matching, exclude incomplete dates (36 raw year-only) and year disagreements (one raw), with no imputation. Take calendar dates within clan with >=50 remaining rows. Draw **10 different dates and 50 different codas per selected date** to keep 500 codas and give every selected day 10% weight. The smallest clan by eligible day count supports ten such days. Reset an independent random.Random(20261228 + zero-based lexical clan index) per clan per arm. Repeat 200 times, sampling ten from sorted dates with sample, then 50 from each day's file-ordered rows in returned day order with sample. Pool those rows before applying the same five-row rule and metrics. Average before ranking as above.

**PASS** if and only if this joint arm retains Spread rho >= +0.75 and two-sided p <= 0.05. **FAIL** otherwise for a valid test. **INCONCLUSIVE** for failed gates, insufficient dates or clans, any invalid primary draw or undefined primary correlation. This tests the necessary primary expansion association alone. A miss does not establish a biological null. Name the joint primary screen NULL_OR_UNDERPOWERED if neither that criterion nor the corresponding NND criterion (rho <= -0.75 and p <= 0.05) holds. Only the original replay gets the full parent decision procedure.

## Diagnostics without a vote

- Cross the two changes. Show original, resolution alone (parent pooled sampling), date matching alone (including coarse rows) and both, plus the old fine-grid comparison. For each matched arm also sample 500 pooled from its qualifying dates under the original algorithm to separate day eligibility from weighting. Report support and means, exact permutation numerators and leave-one-clan-out rhos for the joint arm. Report the middle 95% of draw-level Spread rhos (linear interpolation at 0.025 and 0.975 times 199, zero for constant draw ranks) as sampling variation only.
- Count old-screen passes among flagged rows per clan and overall both raw (all positive ICIs, include unnamed) and after eligibility and deduplication. Count unflagged rows rejected by the old screen. Give dates and counts for the largest raw leak by day (earliest tie).
- Delete each qualifying calendar date across all clans in turn. Since one clan has only ten days, use **nine** dates of 50 for every deletion and a matching nine-day reference. Restart the same clan streams, reusing unaffected estimates. Report each Spread rho and exact p, the range and number crossing the primary thresholds. No p from a diagnostic can rescue the decision.
- Run analyze.py and an independent recount.py from this folder with Python 3.11+ standard library. Compare stdout byte for byte. Resolve implementation disagreements before interpretation. A stronger test would need independent clan assignments and comparable sampling on unused encounters.
