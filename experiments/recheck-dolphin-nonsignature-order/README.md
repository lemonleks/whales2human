# Does closer association predict more turns in dolphin playback?

[T-5382](../../theories/current/dolphin-playback-order.md) · @SeiOkami with OpenAI Codex · [#5382](https://github.com/DenisSergeevitch/whales2human/pull/5382) · [Frozen plan](plan.md).

[Sayigh, Wells and Janik (2017)](https://doi.org/10.1007/s10071-017-1123-5) reported 40 trials with two playback sequences per identified listener. Table 1 gives head-turn counts by kinship and the listener's recent association with each caller. The order means are pooled. We froze a test of whether the higher-association caller draws more turns when the two positions receive equal weight.

## The two totals disagree

After the authors' 14 flags are excluded, related and unrelated count columns sum to 317 and 375. Each trial contributes one count to each position. The printed position means of 14.4 and 12.3 require integer totals of at least 374 and 319 even with inclusive rounding boundaries. The table's 692 falls below the minimum 693. The full 40 trials total 431 + 483 = 914, which can satisfy the full-sample means of 12.5 and 10.3. The frozen audit yields zero compatible assignments even before the rank check. The source does not distinguish an error in the table, the summaries or the subset.

The exploratory analysis omitted the unflagged means and retained the 20/20 kinship balance and full-sample means. Adding the two W values with either tail allowed, standard midranks and zero differences excluded reduces 816,323,582 compatible assignments to 74,588.

| Position information and scoring sample | Trials / receivers | Undefined orders | Higher CoA first | Higher CoA second | Association contrast | Order contrast |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full means, all eligible | 35 / 33 | 0 | −0.11 to +4.67 | −12.18 to −2.08 | −6.03 to +1.04 | +1.05 to +6.15 |
| Full means, unflagged | 22 / 22 | 238 | −5.00 to +8.00 | −31.00 to −1.24 | −15.50 to +3.07 | −1.88 to +15.50 |
| Full means, drop dominant receiver | 34 / 32 | 0 | −0.11 to +4.67 | −8.00 to −1.12 | −3.94 to +1.53 | +0.53 to +4.22 |
| Full means and ranks, all eligible | 35 / 33 | 0 | −0.04 to +2.46 | −6.95 to −2.39 | −3.23 to −0.27 | +1.28 to +3.77 |
| Full means and ranks, unflagged | 22 / 22 | 0 | +0.31 to +6.00 | −9.40 to −1.90 | −4.23 to +1.71 | +1.50 to +5.17 |
| Full means and ranks, drop dominant receiver | 34 / 32 | 0 | −0.04 to +2.46 | −4.55 to −1.29 | −1.98 to +0.28 | +0.73 to +2.57 |

Ranges are in head turns over the authors' 330 s per playback. The position columns are weighted means of the within-trial higher-minus-lower CoA caller difference, with equal receiver weight before splitting by position. The association contrast is half the sum of those means and the order contrast is half their difference within each assignment. Extremes can come from different assignments. The unadjusted weighted difference was −1.92 turns in 35 trials and −1.02 after dropping the most influential receiver by absolute paired difference. Five CoA ties are excluded from the contrast but constrain position. The range of higher-CoA-first trials is 2–29 with means alone and 7–24 with ranks. Assignments have no probability weights. Encounter and caller dependence are unavailable.

## Replay

Use Python 3.11 or newer. Save the [PMC article](https://pmc.ncbi.nlm.nih.gov/articles/PMC5640738/) as HTML at `../private/PMC5640738.html`. Its normalized Table 1 SHA-256 is `91c39de5b59278eec64b8fc25f26e006c947cdb291b319d15659b1e37c21c6f7`. [Source and terms](../../SOURCES.md#s5382s-sarasota-dolphin-nonsignature-playbacks).

```text
python -I -B experiments/recheck-dolphin-nonsignature-order/check.py ../private/PMC5640738.html --normalized ../private/normalized.csv
python -I -B experiments/recheck-dolphin-nonsignature-order/check.py ../private/PMC5640738.html --omit-clean-mean --json ../private/exploratory.json
python -I -B experiments/recheck-dolphin-nonsignature-order/check.py ../private/PMC5640738.html --omit-clean-mean --alternative --json ../private/exploratory-alt.json
python -I -B experiments/recheck-dolphin-nonsignature-order/recount.py ../private/pdf-entry.csv ../private/normalized.csv --audit ../private/exploratory.json ../private/exploratory-alt.json
```

Transcribe the [author repository PDF](https://hdl.handle.net/10023/11422) Table 1 in printed order as a headerless CSV with the receiver ID plus terminal `a` where flagged, related count, unrelated count, related CoA and unrelated CoA. Save as `../private/pdf-entry.csv`. All 40 entries matched the PMC HTML. A seeded reshuffle with a different half partition recovered all counts and bounds. An independent program directly recalculated 96 endpoint witnesses using the PDF entry. The totals discrepancy was verified separately from the assignment search.
