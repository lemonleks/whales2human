# T-2944 · Five pulse quantiles fail to improve on the median for dive photo IDs

**Across 16 scored dates the pulse profile recovered 53.65% of photo labels against 57.29% for its median alone.**

## What does the rest of the distribution add?

[T-2547](photo-names.md) used a peak across a recording. [The single-click test](https://github.com/DenisSergeevitch/whales2human/pull/2589) used the opening. Here the question is whether the spread and asymmetry around a typical pulse interval distinguish animals that have similar central values.

The 39 preselected files match 3,918 workbook rows, 3,773 within the phase range. No file loses the minimum of 20. Seven lack an alternative-day reference for the photographed whale. For each remaining query compare only names on the same worksheet, holding its date out from every reference. This is a forced choice on 32 files and 16 dates with a known candidate.

Weighting each date equally, five quantiles improve on the published peak by **4.69 percentage points** but lose **3.65 points** to their middle value. Subtracting the median from all five coordinates leaves 26.04%, below a uniform 29.48% benchmark. Weighting files equally gives 50.00% for the profile, 56.25% for the median and 50.00% for the peak. The different weights and references matter when comparing these results with earlier pages.

## Where it breaks

On March 23, 2015 the profile misses both files and the median gets both. On March 19 the profile scores one out of two and the median none. Removing F&U gives 57.50% versus 78.33% for the median. Without R, the comparison changes sign to 57.74% versus 51.19%. Removing one date and refitting produces profile scores from 43.89% to 62.78%. Neither the required ten-point margin over both alternatives nor robustness across worksheets holds.

Measurements can vary with orientation, range and other whales in the recording. Selection by the old peak criterion may disadvantage other descriptions. Uncertain timing of photo associations and repeat sightings further limit attribution. No individual sound has been independently localized by this comparison.

## Checks and limits

An independent calculation using array quantiles and grouped medians reproduced all five date-weighted scores and the eligible file count.

Test against per-click localized emitters with similar median pulse spacing on additional dates.

[S120](../../SOURCES.md#s120-dominica-pulse-intervals), [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2944](https://github.com/DenisSergeevitch/whales2human/pull/2944). [Plan](../../experiments/dive-distributions/plan.md) · [Replay and credits](../../experiments/dive-distributions/README.md) · [Results](../../experiments/dive-distributions/result.txt).
