# Do discordant pulse spacings follow the sound path or the click sequence?

2026-12-30 · T-3412 · @SeiOkami with Codex · retrospective measurement audit

## Question

For one reconstructed foraging click track, can the pattern of pulse readings distinguish a persistent path difference from a change shared by the direct and reflected copies over time? The direct readings are (D_1,D_2), and the surface-reflection readings are (E_1,E_2). The subscripts denote the same early and late halves of the paired click sequence. A path-dependent peak predicts that each path repeats its own reading. A shared change predicts that the paths agree within each half and shift together between halves. The original disjoint cross-path comparison can also favor one or two diagonal agreements even when neither of these explanations fits.

The measurement is available after the last click pair in the track. The unit is one track. The likely emitter is a foraging sperm whale. The receiver is one hydrophone observing direct and presumed surface-reflected arrivals. This audit has no independently identified individual, second animal, behavioral action or forecast horizon. The original tracker associated arrivals before measuring IPI. Its 200 kHz recorders supply a common clock, and its pairing rule required index-disjoint clicks with arrival delays of at least 35 ms. Pairing and the direct/reflected labels are inherited. Raw arrival times are absent, so we cannot recheck clipping, direct peaks, the 10-second seam, cross-path mixing or whether one track changes emitter. Agreement within a half can arise partly from the same emitted clicks or from correlated reading errors.

## Inputs and prior exposure

Read the exact bytes at Git revision `90d024d76f7b3b361cedeeb68627d0bda4b1a15f`, path `experiments/dual-viewpoint-ipi/full-tracks.tsv`, SHA-256 `c9de617e962a17c4b174c9cfe163bdad75b2c933015898aa141038c65cc31c46`. Require this digest and the 561 unique track keys `(ocean, deployment, file_name, block_idx, track_idx)`. Fail closed on an invalid or repeated key or missing required column. Read assigned ocean and ISO week (Atlantic and Pacific) and deployment as printed. Use no other source data.

[S3794T](../../SOURCES.md#s3794t-disjoint-half-pulse-measurements) documents the derived table. Credit @rskvazh and Antigravity for [#3412](https://github.com/DenisSergeevitch/whales2human/pull/3412). Credit John A. Hildebrand, Sean Wiggins, Andrew Read, Simone Baumann-Pickering and Kait Frasier, the archive partners, and NOAA NCEI for MBARC Onslow Bay (2011–12), Point Sur (2006–12) and pre-DCLDE15 Southern California (2006–09). Use published NCEI summaries with attribution. Point Sur has no separate license recorded here. Access the derived file in place and retain only new aggregates and reproducible row locators. No audio, positions or source rows will be redistributed. Bøttcher et al. (2018, [S785P](../../SOURCES.md#s785p-pulse-intervals-across-receivers)) motivate recording-dependent variation. Rhinelander and Dawson (2004, [S2547R](../../SOURCES.md#s2547r-steady-pulse-intervals)) motivate repeated spacing as a size proxy.

All three waves and every track were used in #3412 and reused in [#3794](https://github.com/DenisSergeevitch/whales2human/pull/3794). No reserves, blind tests, new files or independent animals are claimed. The [original finding](../../discoveries/dual-viewpoint-ipi.md) reports 61 tracks with all four halves clear and reports marginal same-path and cross-diagonal agreement among them. Its same-path and cross-diagonal marginals are available before this audit. The joint four-reading patterns and same-half agreement have not been scored here. [#3556](https://github.com/DenisSergeevitch/whales2human/pull/3556) compares frequency bands. [#3824](https://github.com/DenisSergeevitch/whales2human/pull/3824) tries retrieval among alternative tracks and missing continuations. #3794 tests moving-seabed geometry. This audit compares path grouping with chronological grouping within the same track and retains diagonal grouping as a rival. The known-faults register has no MBARC entry for these fields. The original discovery documents a possible 10-second seam overlap and uncertainty about short direct-path lags. Neither can be repaired in this table.

## Eligibility and classification

1. Use the four primary `d1/e1/d2/e2_ipi_ms` and corresponding `_q` fields. A clear reading has a finite decimal lag in [2.20, 10.00] ms and finite q ≥2.0, the published extraction range and quality floor. A missing, malformed, nonfinite or out-of-range cell gives an unavailable reading. Keep incomplete tracks in a count by number of clear readings and ocean. Do not fill or replace a reading. Include all tracks with four clear readings in both arms regardless of the sign or size of the selected diagonal difference.
2. Use exact decimal arithmetic with the upstream 0.15 ms tolerance. Agreement is absolute difference ≤0.15 ms. Evaluate all six edges. Call the track concordant if all six agree. Otherwise classify one of the following patterns only when both within-pair edges agree and all four remaining edges disagree. The classes are mutually exclusive.

   | Pattern | Agreeing pairs |
   | --- | --- |
   | Persistent path | D1–D2 and E1–E2 |
   | Shared chronological change | D1–E1 and D2–E2 |
   | Crossed diagonals | D1–E2 and E1–D2 |

   Everything else is unresolved. Log its edge mask locally. Repeat these classifications on alternate-band `_alt_ms` and `_alt_q` fields where all four pass the same eligibility. Report original classifications by available alternate-band support and the number retaining the same class. Alternate-band outcomes cannot fill the primary denominator or determine the main verdict.
3. For context, reproduce the upstream selected diagonal on any track with at least one clear diagonal. Choose the pair with the larger minimum q, breaking ties in favor of D1–E2. Report selected agreement versus agreement on both diagonals among four-clear tracks, show how many selected agreements have a disagreeing other diagonal, and report how many lack a clear other diagonal in the full set. These are diagnostics of the original screen, not independent trials. For each resolved two-level class, report the count whose ratio of higher to lower pair midpoints lies in [1.90, 2.10]. This diagnostic cannot identify an octave error or change the classification.

## Comparison and stopping rule

On every four-clear track, score +1 for persistent path, −1 for chronological change and 0 otherwise. Report both counts as proportions of the same four-clear sample. Average the signed score first within ocean × ISO week and then across weeks, pooled and separately by ocean. Report the pooled score after deletion of every ocean-week and every ocean × deployment, and identify the largest such groups by eligible tracks (ties sorted by key). Group denominators include concordant, crossed and unresolved tracks. Rows within one week or different weeks can belong to the same whales. Omission ranges describe sensitivity, with no independent-tracks p-value or confidence interval.

Report support for a path excess (or chronological excess) only if at least 10 tracks are classified as either path or chronological across at least five ocean-weeks, three such tracks are available from each ocean, the equal-week contrast points in the same direction in both oceans and the pooled direction survives all single-group deletions. The favored count must also exceed the crossed-diagonal count in the pooled four-clear sample. These support gates require multiple weeks and both oceans to contribute actual contrasts. Failure of any gate is inconclusive for which explanation is more common. A resolved single-track pattern can still illustrate whether the original diagonal agreement obscures an alternative. Stop after the frozen comparison and independent check. No result changes translation progress because this is a measurement audit on spent recordings.

## Replay

Run from the repository root using Python 3.11+ and Git, with no network or downloads.

```sh
python -I experiments/recheck-dual-path-ipi-modes/score.py
python -I experiments/recheck-dual-path-ipi-modes/check.py
```

The scorer will read the pinned object, print the two pattern counts and all denominators, keep unresolved and incomplete counts, and support emitting the full track classification table locally. The independent checker will match all assignments by using integer lag units and the six-edge equivalence classes, then independently compute the decisive counts and grouped contrast. No primary or alternate outcome was scored before this plan.
