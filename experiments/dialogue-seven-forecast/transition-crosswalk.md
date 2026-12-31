# Does the next marked transition survive the choice of annotation export?

25 December 2026 · [T-2937](../../theories/current/dialogue-seven-forecast.md) follow-up V · [frozen protocol](https://github.com/hey-dmitri/whales2human/blob/c21ebcd4e69ccabe9e337e43dcb7c92a99a7378f/experiments/dialogue-seven-forecast/transition-crosswalk-plan.md). The previous [45-opener audit](opener-crosswalk.md) left open the larger set of turn-taking, reply timing and ending opportunities. This audit falsifies the assumption that the jointly observable subset is a neutral evaluation sample, not a whale behavior hypothesis. All rows reuse the same spent S19A encounters and alternate S01 annotations; no new recordings, acoustic verification, model changes or independent biological result.

## Identity and labels

Reconstruct and check the original 267 ending, 260 turn, 105 timing and 105 content case digests. Ending subset is the universe; others overlap it (not independent examples). Whole-shape link to S01 using same tag/count, full ICI vector and onset, prior-only provisional role calibration, plus immediate raw next row on its own clock. Three tolerances .5/1/2 ms produce the same 3,521 mutual links and identical classifications for all 267 anchors. Compare S19A next row within REC ignoring Bout and within tag ignoring REC; S01 within exact REC and within tag as a diagnostic. A next onset must be >=.05 and <=60 s beyond anchor end; original task conditions then define eligibility. Group-level timing or identity is not a verified direct path. The grouping diagnostics do not require all later marks to pass the parent's full-recording isolation screen, and are not license to combine disconnected recordings.

| Endpoint | Original | Jointly eligible S01 same REC | Same linked target | Unmatched next target | Binary disagreement |
| --- | ---: | ---: | ---: | ---: | ---: |
| Turn (next focal, gap <=10 s) | 260 | 246 | 240 | 6 | 0/246 |
| Reply timing (next focal within 10 s; gap <=2 s) | 105 | 100 | 99 | 1 | 0/100 |
| Ending (next gap >=5 s) | 267 | 251 | 245 | 6 | 0/251 |
| Reply content (count check only) | 105 | 100 | 99 | 1 | 1 count difference; type not available |

No different *linked* next target; the unmatched target does not certify a different physical sound. For ending, 15 missing anchor links and one failed prior role credit; no other abstention. For turn, 13 missing anchor links and one failed credit; for timing/content 4 and 1. Strict prior same-REC role calibration leaves 237 turn, 93 timing/content, 242 ending scoreable cases; zero binary disagreements; the one count difference remains. S19A changing REC/Bout grouping leaves all original target locators and labels identical for these retained cases. S01 changing REC to tag leaves all observed successor classifications identical; one qualifying anchor has a prior close interval flag, not a verified isolated exchange. No conclusion about unselected anchors, other source views or actual acoustic coverage.

The six unmatched S01 target locators (original anchor -> original target / alternate next row) are 103 -> 104 / 104, 549 -> 550 / 556, 1203 -> 1204 / 1217, 1376 -> 1377 / 1394, 1429 -> 1430 / 1447, and 2251 -> 2252 / 2286. Each has a different provisional click count (5->4, 7->5, 6->5, 8->7, 6->5, 6->5). Only 2251 is an eligible focal content target; this is one alternative count, not independent classification as the same physical coda and not evidence that the S19A type is wrong. The dialogue S01 table has no source-specific coda-type column; no alternative 23-class label is imputed. The outcome is unresolved for actual waveform identity.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* **S19A [lists a click twice](../s19a-rows/README.md) in all six of these rows** (lines 106, 552, 1206, 1379, 1432 and 2254), less than 0.01 ms after the first. With every click once all six link to the row that S01 has, with the same number of clicks. One other row then links to none, because S01 lists a click twice there. In the next section turn-taking still changes its sign between all cases and the shared ones (−.0172 and +.0156), and timing no longer does (−.0125 and −.0391). With the joined codas cut apart too turn-taking loses on both (−.0282 and −.0072), and timing goes from +.0003 to −.0304.

## Selection changes the score without a label flip

Reconstruct the exact original date-held-out baseline and added-feature predictions, match original date-level Brier losses within 1e-9, then keep those probabilities fixed (no refit on the subset or alternate labels). On the common eligible cases, reweight dates equally within that subset and score the original and alternate labels; they match exactly. Below are absolute reductions in Brier loss (baseline minus added).

| Endpoint | Original gain (all original cases) | Common eligible subset gain (original = alternate label) | Full cohort gain range if unresolved labels can be either 0 or 1 |
| --- | ---: | ---: | ---: |
| Turn | -.011250 | +.010121 (246 cases, 12 dates) | -.028250 to +.041799 |
| Reply timing | +.012620 | -.009991 (100 cases, 11 dates) | -.067820 to +.012620 |
| Ending | +.016959 | +.011887 (251 cases, 12 dates) | -.026000 to +.040421 |

Thus turn changes from −2.89% relative Brier reduction on all original cases to +2.64% on the shared subset; timing from +1.78% to −1.51%. No actual label flip occurred in either. Selection—not alternative label corrections—is sufficient to produce those sign reversals with the fixed original predictions. All conditional full-cohort bounds include both signs. The original forecasts still miss acceptance gates; this is not a rescue, a confidence interval, or a claim the observed subset is less biased. No p-value or biological effect claim. Full ranges are conditional on accepting *shared* alternate labels as correct and leave only unmatched eligibility labels flexible; shared errors and training label changes remain possible.

Omit the original largest date (2 March 2015) without refit: original gain −.011652 turn, +.019979 timing, +.016024 ending; common subset gain +.010410, −.004157, +.009137. All full-cohort conditional ranges still straddle zero (turn −.029960/+.042154; timing −.067773/+.019979; ending −.029802/+.038989). The selection effect is not solely due to the largest date.

Post hoc descriptive decomposition (not a new gate): 12 April 2016 and 12 May 2016 disappear entirely from the turn subset (5 and 3 original cases, date gains −.103972 and −.044510); 12 April also disappears from timing (2 cases, date gain +.220828). Dropping only these absent dates from the original scores, without removing the other missing rows, gives −.000752 turn and −.006308 timing. This shows the influence of lost whole dates on equal-date aggregation. Within-date missing cases account for the remaining shift. The audit cannot determine which export better covers actual replies. S01 and S19A are not independent observations; no waveforms reviewed and no claim of silence or verified listener identity.

## Replay

Use the pinned S19A and S01 CSVs obtained outside the repository as in [opener crosswalk](opener-crosswalk.md) and the existing frozen result.json. From the repository root:
```sh
export OPENBLAS_NUM_THREADS=1
E=experiments/dialogue-seven-forecast
python3 -I "$E/transition_crosswalk.py" "$INPUT_DIR/s19a.csv" "$INPUT_DIR/s01.csv" "$E/result.json" > /tmp/transition-crosswalk.json
python3 -I "$E/transition_crosswalk_check.py" "$INPUT_DIR/s19a.csv" "$INPUT_DIR/s01.csv" "$E/result.json" /tmp/transition-crosswalk.json > /tmp/transition-crosswalk-check.json
sha256sum /tmp/transition-crosswalk.json /tmp/transition-crosswalk-check.json
```

[Primary](transition-crosswalk.json) SHA-256 cc604dc22da458913db88c50c08c05441d6a75f11d6f2c304e906a24e085c83b repeated byte-identically; [checker](transition-crosswalk-check.json) 32d6b970bcb14b75f17d42e0c26de9464b49bd67c11e5a77f435ba97a280d69a. Compact format stores identical sensitivity rows by reference to primary only (output-size change, not method change). Independent SQL full-shape candidate matching and next raw row query, independent prior-role and membership classification, direct augmented weighted least-squares ridge probabilities and scalar Brier extrema; 267 anchors × four views × three tolerances = 3,204 view checks, 4,438 numerical comparisons, max discrepancy 8.46e-14. The two programs share the previously specified source parsing and frozen case reconstruction, not the successor query or ridge solver.

Credit original data collection DSWP and CETI, S19A Assayag, Gero, Paradise and Diamant, S01 Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas ([SOURCES](../../SOURCES.md#s19a-retagged-deployment), [S01](../../SOURCES.md#s01-dominica-dialogues)). No raw source rows or audio redistributed; metadata and derived case locators/probabilities only. No acquisition, contact or discovery change.

Next: for new turn-taking, timing or ending forecasts, require coverage-qualified opportunities fixed before follow-up, consistent grouping and source assignment, record abstentions by date separately, and do not present an overlapping-export subset as an independent replication. Obtain complete, synchronized, independently identified caller/recipient recordings where the event and both prior states can be observed. Until then the original biological hypothesis remains unresolved.
