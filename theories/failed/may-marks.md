# The Norway advantage did not transfer to either May date

T-5484 · [#5484](https://github.com/DenisSergeevitch/whales2human/pull/5484) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/b7c8d80224b5515c05a4b1bf8a7eb3823995e678/experiments/may-marks/plan.md) · [Counts by file and date](../../experiments/may-marks/results.txt) · [Shared rhythm guide](../current/shared-rhythm.md)

**The 6-12 kHz band recovered 89 fewer listed clicks on May 20 and nine fewer on May 23 at the planned 2 ms tolerance.** We expected it to win on both dates after it hit [35 more human marks in Norway](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/theories/failed/norway-marks.md). That prediction failed. At 5 ms the deficits shrank to six and two.

## Same peak rule, different reference

We used [#5483's selector and matcher](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/experiments/norway-marks/score.py) unchanged. Each band picked 29 peaks in every complete 29 s block with 200 ms minimum spacing. This is offline analysis. No labels were used to choose the peaks. A May mark is a **point** from a coda worksheet. In Norway the target was an interval around a sound. Both comparisons allowed 2 ms on either side. A peak and a mark could each be used once per band.

The [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11997145/) describes detector assistance for the 2018 data. One detector configuration considered resonance below 12 kHz. Which settings influenced individual labels is unknown. [#1647](../current/missing-codas.md) found evidence of missing codas. Unmatched picks can include actual clicks. Neither the tag role nor the reported pulse interval was used. This includes sheets with blank roles. There is no caller or recipient assignment, earlier behavior or listener outcome here.

| 2018 date | Blocks | Picks per band | Marks | Both | Wide only | Narrow only | Neither | Wide 3-20 kHz | Narrow 6-12 kHz | Narrow minus wide (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| May 20 | 77 | 2,233 | 3,132 | 986 | 295 | 206 | 1,645 | 1,281 (40.90%) | 1,192 (38.06%) | -2.84 |
| May 23 | 30 | 870 | 772 | 360 | 48 | 39 | 325 | 408 (52.85%) | 399 (51.68%) | -1.17 |

On May 20 the wide and narrow lists had 952 and 1,041 unmatched picks. On May 23 the counts were 462 and 471. Wide won 30 blocks on May 20, narrow won seven and 40 tied. On May 23 the split was seven, one and 22. One reversal was sw143a clip 3, where narrow recovered 42 against 41 of 108. In sw140b clip 13 wide recovered 56 against 34 of 118.

## How much depends on timing and clipping?

Each cell gives **wide / narrow** hit counts against the same marks within that row.

| Check | May 20 | May 23 |
| --- | ---: | ---: |
| Exact 48 kHz tick | 21 / 24 | 2 / 10 |
| 2 ms | 1,281 / 1,192 | 408 / 399 |
| 5 ms | 1,328 / 1,322 | 437 / 435 |
| Next block's picks at 2 ms | 9 / 9 | 3 / 4 |
| Below the clipping screen at 2 ms | 984 / 926 of 2,662 | 183 / 183 of 424 |

Exact ticks favor narrow but are rare. The sharp change from 2 to 5 ms leaves a timing explanation open. Counts alone cannot tell whether the two bands picked nearby parts of the same sound. The wrong-time comparison rotates blocks within each date.

Following the [clipping warning](../../tools/known-faults.csv), we screened marks for samples within 2 ms reaching 0.999 of full scale on the native track. Dropping the 470 and 348 flagged marks respectively while keeping assignments fixed left a tie on May 23. This is a change in the marks being counted. The selected lists can still be affected by clipping.

Omitting each block in turn gave narrow minus wide ranges of -2.99 to -2.38 pp on May 20 and -1.38 to -0.67 on May 23. Omitting each contributing file instead gave -3.23 to -2.22 and -1.51 to -0.72 pp. These are paired sensitivity checks within a short field period. Two dates and multiple tags do not provide independent population estimates.

## Coverage and overlap

The [27 launch pairs](../../experiments/voice-id/may.tsv) contained 758 coda rows. We found no exact duplicate times within files. Of 3,468 and 953 listed arrivals, 336 and 181 respectively fell outside complete blocks. Two clips (sw140b 38 and sw143a 1) were too short with context, leaving 17 and eight contributing files. [Pooling close times](../../experiments/id-masterpeak-strictmay-plan.md) removed one unmatched May 20 mark. [#2303](../../experiments/id-rowguard.md) used a stricter isolation rule and other budgets.

We kept sw140a 15 and 16 and excluded their overlapping sw140b views 19 and 21. [#749](../current/two-tag-labels.md#which-recordings-overlap) did not support the earlier overlap concern for b26. In six additional blocks from b26, wide recovered 147 of 319 arrivals and narrow 137. Adding it to May 20 gives 1,428 vs 1,329 of 3,451. It has no vote in the primary decision.

These recordings were already studied. The contrast concerns recovery of listed times, with differences in sounds, devices, timing labels and annotation methods from Norway. A useful follow-up would trace which 2 ms disagreements turn into hits on the same mark at 5 ms, keeping both peak lists fixed.

## Replay

Credit [Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant](https://doi.org/10.1038/s41598-025-97009-z), the Dominica Sperm Whale Project and the recording and annotation teams listed under [S04](../../SOURCES.md#s04-may-recordings). Separate reuse terms for the external files are unclear. Only aggregate counts and analysis code are included.

Use Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3, soundfile 0.13.1 (libsndfile 1.2.2) and xlrd 2.0.2. Set `D` to an empty directory outside git. From the repository root, download the 27 original pairs via [may.tsv](../../experiments/voice-id/may.tsv) and the two b26 files via [inputs.tsv](../../experiments/third-coda/inputs.tsv). Retain basenames in a single folder. For example in Bash

```bash
while IFS=$'\t' read -r digest name url || [[ -n "$name" ]]; do
  curl -fLsS --retry 2 "${url%$'\r'}" -o "$D/${name##*/}" || exit 1
done < experiments/voice-id/may.tsv
while IFS=$'\t' read -r name digest size url; do
  [[ "$name" == S04/sw140b_Coda_26.* ]] || continue
  curl -fLsS --retry 2 "${url%$'\r'}" -o "$D/${name##*/}" || exit 1
done < experiments/third-coda/inputs.tsv
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5483/head
git show 4fdebc406fa50836c689a14900381da91229767a:experiments/norway-marks/score.py > "$D/norway.py"
python3 -I experiments/may-marks/test_transfer.py
python3 -I experiments/may-marks/score.py "$D" "$D/norway.py"
```

Expect nine tests and [this output](../../experiments/may-marks/results.txt) ending in `Narrow lead on both dates failed`. A separate implementation agreed on all 6,554 centers and 672 block comparisons, including b26. A maximum matching check verified the hit counts.

After scoring we [preserved sheet order for rounding ties](https://github.com/ivanbaluta/whales2human/commit/a5054c251c55606751f8962ac45f3c463f6447cd) and added two tests. No distinct times from the same file rounded to the same tick across the 4,769 marks including b26. The [initial scorer](https://github.com/ivanbaluta/whales2human/blob/3cf2f0251c552e0537a10c86967b34bc79601813/experiments/may-marks/score.py) and final replay gave identical output. No decision rule changed.
