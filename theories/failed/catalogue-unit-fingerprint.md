# T-1982 · Recorded unit prediction meets the margin with uncertain score differences

**The catalogue comparison meets the prespecified point-estimate margin. The difference between metadata and acoustics remains uncertain.** On 93 held-out dates, date-weighted balanced accuracy for recorded `Unit` was **0.2343** for metadata, **0.1793** for acoustics, **0.1666** for both and **0.14516** for the planned training-majority baseline.

The predeclared rule was `A − M <= +0.05`. The observed difference of **−0.0550** meets that rule. The date-bootstrap 95% interval **[−0.1320, +0.0206]** crosses zero. Metadata won on 34 of the 93 scored dates, lost on 25 and tied on 34. Deleting any single date leaves the mean difference between **−0.0650 and −0.0447** using the original predictions.

The reviewer requested the alternate rank calculated only among retained rows. That sensitivity gives metadata **0.2306**, acoustics **0.1793**, and combined **0.1687**; acoustic minus metadata is **−0.0513**. The reviewer reports a rounded 95% date-bootstrap interval **−0.1317 to +0.0271**. Our independent replay of the frozen 10,000-resample, seed-3601 order-statistic implementation gives **−0.131547 to +0.027082**. Both lead to the same frozen-rule decision. The source-scope rank remains primary because the plan's `date_rows` refers to all rows for that normalized date, including excluded rows; the dated clarification in the linked plan preserves that original rule.

The metadata also carries catalogue structure related to click count and unit grouping. `codaNUM2018` increases across the full source file in 8,718 of 8,718 adjacent numeric-ID comparisons, so it is a catalogue-order key, not an independently verified call clock. In the 94 retained dates, retained rows are in nondecreasing click-count order on 40 dates. Pearson correlation between retained `nClicks` and the fractional original source-row rank (denominator includes every source row on that date) is **+0.1247**. **85 of 94 dates contain only one retained `Unit` label.** These facts show that date and archive order are entangled with the labels and call counts. The held-date score therefore diagnoses predictability of the table's labels under this classifier; it does not isolate an acoustic fingerprint from cataloguing practice.

## Training-majority comparison after scoring

The training-majority reference was planned. It predicts the most frequent literal training label in each fold, using lexicographic order for ties and the same held-date balanced accuracy as the feature models. The [review follow-up](https://github.com/DenisSergeevitch/whales2human/pull/1982#pullrequestreview-6488408889) requested intervals for the differences against that reference. These are post-score comparisons on the primary, source-rank folds. For each difference separately, resample the 93 paired date scores with replacement 10,000 times using seed 3601 and take the sorted means at zero-based indices 250 and 9,750.

| Contrast | Balanced accuracy difference | Post-score 95% date-bootstrap interval |
| --- | ---: | ---: |
| Metadata − majority | +0.0891 | [−0.0238, +0.1961] |
| Acoustics − majority | +0.0341 | [−0.0672, +0.1307] |

Both intervals include zero. The data establish no reliable advantage over the majority baseline for either feature model. An independent recount reconstructed each fold's majority label from the pinned source and verified the two model replays on all 93 dates.

## What was compared

This was one row per S01 historical coda, with all rows from a normalized calendar date held together. The pinned [plan](../../experiments/dominica-unit-metadata-acoustic-plan.md) was committed before scoring. The pinned S01 `DominicaCodas.csv` has SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Two date spellings were normalized as day-month-year. The selected table contained **7,271 codas on 94 dates and 13 literal unit labels**; 93 dates had every held-out label represented in training. The frozen inclusion rule excluded 936 rows for click count and 512 additional rows for `-NOISE` type.

Three nearest-centroid classifiers were fit with training-only standardization: metadata (calendar-day ordinal, numeric catalogue ID and fractional original row rank within date), acoustics (click count, log duration, log gaps and gap-presence indicators), and both. Each test date contributed equal weight; within it, recall was averaged equally across labels present on that date. The date bootstrap used 10,000 resamples and seed 3601. `IDN`, `UnitNum`, `Clan`, and `CodaType` were not model inputs. `IDN` and `UnitNum` could encode the target label, while `CodaType` is already a type label. Catalogue order was not treated as call time: [#1459](session-trend.md) established that 2005–2010 rows are sorted by click count and warns that within-count order is not reliable time.

## Limits and next test

The frozen point-estimate margin was met. The intervals leave the difference between the feature models and their separate advantages over majority unresolved. S01 covers one Dominica catalogue, the provenance of its `Unit` labels remains unverified, and the metadata model may exploit archival structure. The result applies to the recorded labels and this fixed nearest-centroid classifier. Caller identity and biological unit differences require independent evidence.

The discriminating next test needs recordings with independently documented unit membership, actual per-call times, and enough repeated dates per unit. Freeze the metadata-only and acoustic predictors before scoring those recordings, and keep repeated views of a date together. The closest catalogue cautions are [#1459](session-trend.md), [#1886](https://github.com/DenisSergeevitch/whales2human/pull/1886) (sorting and role-switches), and [#1948](https://github.com/DenisSergeevitch/whales2human/pull/1948) (type agreement against count-only); this test predicts unit labels and does not reuse their outcome.

2026-12-23 · exploratory reanalysis of S01 · @SeiOkami with Codex · [#1982](https://github.com/DenisSergeevitch/whales2human/pull/1982).

Reproduce the frozen primary result with `python -I experiments/dominica-unit-metadata-acoustic.py ../private/DominicaCodas.csv` and independently check with `python -I experiments/dominica-unit-metadata-acoustic-check.py ../private/DominicaCodas.csv`. Reproduce the retained-row rank sensitivity by appending `--rank-scope retained` to both commands. Run `python -I experiments/dominica-unit-metadata-diagnostics.py ../private/DominicaCodas.csv` for the order and support summaries. The independent implementation matched the primary and sensitivity fold scores and bootstrap intervals.
## When the archive fields are unavailable

2026-12-31 · T-1982 follow-up · @SeiOkami with Codex · [#5304](https://github.com/DenisSergeevitch/whales2human/pull/5304) · [Frozen plan](../../experiments/recheck-unit-forecast-issue-fields/plan.md).

A catalogue ID and the completed date's fractional row rank help recover the recorded unit in this archive. A forecaster listening to a completed coda can use the field date and the annotated timing. The code for the original [#1982](https://github.com/DenisSergeevitch/whales2human/pull/1982) replay gave the published metadata and acoustic balanced accuracies of .234260 and .179279. The new comparison fits each model on strictly earlier chains of field dates and contrasts the available inputs on common calls. The retrospective arms add the archive fields on those same calls with training and evaluation support held fixed.

| Inputs and fixed rule | Balanced accuracy | Raw correct out of 5,069 |
| --- | ---: | ---: |
| Date only | .12400 | 1,387 |
| Most frequent label on the latest eligible earlier date | .14867 | 1,356 |
| Date plus acoustics | .16792 | 1,314 |
| Acoustics alone | .20500 | 920 |
| Date plus archive ID and rank | .38423 | 2,087 |
| Date, acoustics, archive ID and rank | .28706 | 1,582 |

Each of the 25 scored chains has equal weight. Recall first averages across the recorded labels on a day and then across the chain's scored days. Consequently the raw hit totals can point in a different direction. For example, adding sound to date changes a wrong guess into a right one on 650 calls and changes a right guess to a wrong one on 723. The balanced accuracy gain remains positive when each chain is omitted in turn.

| Paired change | Balanced accuracy gain | 95% resampling interval across chains | Leave-one-chain-out gain range |
| --- | ---: | ---: | ---: |
| Add acoustics to date | +.04392 | [−.07386, +.15110] | [+.01352, +.08463] |
| Date plus acoustics versus latest eligible earlier date | +.01926 | [−.13119, +.16008] | [−.01217, +.05893] |
| Restore archive fields to date | +.26023 | [+.12870, +.39983] | [+.22941, +.28343] |
| Restore archive fields to date plus acoustics | +.11914 | [+.04075, +.22174] | [+.08504, +.12656] |

The planned acoustic gain is **inconclusive**. Neither comparison reaches the +.05 point-estimate requirement, and both intervals allow gains of that size. Omitting the largest chain (854 calls) leaves +.05941 against date alone and −.00795 against the latest earlier date. Restoring archive fields changes 2,582 date-only guesses and 1,059 date-plus-acoustic guesses. The archival fields improve the frozen rules on these reused opportunities. The source-order dependence limits what an archival score says about identifying a unit at the end of a coda. [#1459](https://github.com/DenisSergeevitch/whales2human/pull/1459) explains the ordering of the historical marks.

The final common support is 5,069 codas on 55 dates in 25 chains with 10 recorded labels. The structural screen quoted in the immutable plan counted 5,143 calls on 62 dates in 29 chains because it applied the two-earlier-chains threshold for each label but omitted the separate minimum of two candidate labels. The fixed scorer applies both requirements. Across the full 8,719-row source, 2,118 otherwise eligible calls fell outside the chronological support (395 small roster, 1,723 at least one unenrolled label on the date). A further 1,532 were excluded from the clean pool by the reference and duplicate screens. The two repeated timing fingerprints occurred within, rather than across, date chains. Removing the duplicate screen restores four calls on the common dates. The scores with those calls were .16809 for date plus acoustics, .12400 for date and .14867 for latest earlier date.

Eighteen of the 25 scored chains had at least one nominal caller code seen in an earlier chain. The overlap audit covers all source rows on the scored chains, including 4,502 of 6,905 with no usable caller code. These scores describe one reused catalogue and the supplied unit labels. The same callers and research practices may recur across chains, and all bootstrap replicates condition on predictions fit from overlapping earlier histories. Independently documented unit labels and completed-call boundaries from separate encounters would allow a field test.

Replay from the repository root with Python 3.11 and a local copy of the [pinned S01 source](../../SOURCES.md#s01-dominica-dialogues). The first command replays the historical estimate before scoring the chronologically supported comparison. The second calculates raw centroid distances independently, checks synthetic agreement and disagreement cases, and matches all 5,069 predictions for each of six models as well as the four gain estimates and intervals. The cases are retained privately. Only code and aggregate results are shared.

    python -I -B experiments/recheck-unit-forecast-issue-fields/score.py ../private/DominicaCodas.csv
    python -I -B experiments/recheck-unit-forecast-issue-fields/check.py ../private/DominicaCodas.csv
