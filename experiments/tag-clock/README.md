# A click list and two competing stereo rhythms

[T-5353 · Result and failure cases](../../theories/current/tag-clock.md) ·
[Publication plan](plan.md) · [Expected output](expected.txt) ·
[Input hashes](inputs.sha256)

This Python 3.12 standard-library replay reads original files in place.
It uses no learned weights, stored alignments, external packages or network
during scoring. Leave assertions on. Run from the repository root.
It prints aggregate checks and neither writes nor republishes detections.

## Obtain the inputs

* **S07**. The Dominica Sperm Whale Project collected the recordings released
  with [WhAM, Paradise et al., 2025](https://arxiv.org/abs/2512.02206).
  The 86 original WAV files are listed in the manifest and are available at
  [revision a2e5d6d](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
  under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Use the original filenames under `audio/`. The optional helper below
  downloads just this subset, verifies existing files and refuses to replace them.
* **S19A**. [Retagged deployment table](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  from Assayag, Gero, Paradise and Diamant ([2026](https://doi.org/10.1080/09524622.2026.2684665)).
  Save unchanged as `s19a.csv`. The table supplies relative crop order and timing.
* **S429C**. Use the original `clall.txt` (417,146,705 bytes) linked under
  Related Files in the [2024 supplement by Tiago A. Marques](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L65-L69).
  Credit the multi-site tagging and annotation teams including DSWP.
  The 150 labels include entries without complete deployment metadata.
  No separate redistribution license was established for this list or S19A.
  Analyze locally. No individual list observations or matched times are supplied.
* **S01**. [Original dialogue CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
  from Sharma et al. (2024), DSWP and Project CETI as `s01.csv`.
  Omit the final argument to skip the annotation sensitivity only.
  Overlapping reannotations give no extra independent dates.

```sh
python3 -IB experiments/tag-clock/wham.py audio
```

With those inputs present, run the following offline. The script checks
digests and expected counts. The optional last command checks the full
transcript, including rounded stereo lags, against the tested build.

```sh
python3 -IB experiments/tag-clock/check.py audio s19a.csv clall.txt s01.csv
```

```sh
python3 -IB experiments/tag-clock/check.py audio s19a.csv clall.txt s01.csv | diff -u experiments/tag-clock/expected.txt -
```

## Reading the checks

1. [pulses.py](pulses.py) recovers the calibration strings and tests
   consecutive placements by eliminating the intercept. For any slope the
   permitted intercept intervals must intersect pairwise. The allowable
   slopes form one closed interval. No S429C timestamp is embedded.
2. [check.py](check.py) joins the audio and constrains one affine time map
   per REC. The earlier fit on a single fragment gives 79/79 above the
   median of ten controls, only 20/79 above all ten. Adding a second
   calibration fragment changes coverage. At a selected ±180 µs on
   calibration and validation the median comparison gives 71/71. The
   main fourfold comparison instead permits ±500 µs at calibration,
   fixes validation marks and uses a denser reference. These counts
   measure different tests. The 60 and 37 are reproducible lower and
   upper bounds, without requiring the same extremizing map for each event.
3. [quartets.py](quartets.py) tests three previously selected H and L
   pairs against all local energy rows. In the transcript, each triple
   means guaranteed by individual intervals, attained at the arithmetic
   mean of the calibration polygon vertices, and possible by individual
   intervals. The last number can overstate simultaneous feasibility.
   For full consecutive matches, intersect the calibration polygon with
   all four gates. A vertex of a maximal simultaneous set must be supplied
   by the calibration boundary or at most two rows. Test all such vertices.
   The shifted competitor can choose different alignments for different
   peaks. An upper bound still below the observed lower bound is decisive
   for that particular competitor.
4. The timing stress tests retain all original anchor locations. For the
   outer fragments, expanding each training strip by 30 times the slope
   admits independent ±30-frame errors. An explicit vertex allows one
   sign per test peak that misses every mark. For 1378 the additional
   post-score alternative is a variable-rate map. At frame p take the
   maximum over training pairs (x,y) of
   `y − 500000 + min(8250(p−x), (25250/3)(p−x))` in ns.
   Every secant remains in the original range. Verify the anchor errors
   directly and test whether a list mark lies between the images of the
   two ends of any ±120-frame H gate. All four fixed-rate hits disappear.
   The construction allows abrupt rate changes and provides no estimate
   of actual propagation.

## Audit trail

OpenAI Codex reproduced the original computations in a separate checkout
for @wargoblin, including a separate array-based pressure calculation,
reciprocal clock feasibility checks and the complete 1380 overlap.
This compact reader combines the independent scalar pressure check with
a separate rational polygon implementation for the quartets. The run
does not reconstruct the exploratory search that selected these examples.
A later overlap check changed the 1380 opportunity count as described on
the [result page](../../theories/current/tag-clock.md). All choices were
known before the first public commit. There is one recording day.
