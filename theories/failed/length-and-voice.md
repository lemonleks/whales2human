# T02 · Does the opening give length and the ending give identity?

2026-12-22 · @Nafarion with OpenAI Codex · [Plan including later checks](../../experiments/opening-voice/plan.md) · [Shared rhythm](../current/shared-rhythm.md)

**Retire this division of labor for the tested rule.** On 94 long codas the opening did better for length with the primary templates. Closing shape did not identify the caller better on average. The combined rule got both labels right seven times. Using the opening twice got eight. In a separate timing test a more familiar ending failed to improve prediction of the next marked wearer start. Whether a particular whale responds differently to two known senders remains open.

These are exploratory tests on reused annotations. We knew [W04](../../discoveries/fourth-click.md), [#1360](duration-shape.md)'s 8i exception and earlier timing results. The two archives cannot be joined into a single test of recognition. The historical catalogue has IDs but no reliable exchange clock. The tag table has a clock but no sender IDs on the other roles. See the [historical order correction](../current/borrowed-rhythm.md), [sender audit](../current/partner-switch.md) and [companion crossover](../current/companion-addressee.md).

## Two questions on the very same calls

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues), original fieldwork and annotation by Gero and the Dominica Sperm Whale Project. Follow the [#1275 screen](../current/caller-by-type.md). Of 4,388 historical rows from 2005–10, remove 2,769 for ID, 107 for unit or type and four duplicates. Of the 1,508 left, 39, 46 and 28 are 7i, 8i and 9i. Require two dates per ID per type. This leaves 94 calls from nine catalogue IDs across 19 dates. Both windows have three gaps, with no common gap.

Predict the count from the first four clicks, assuming membership in these three completed classes. The ending is a retrospective comparator. For count, use log gaps. For identity, subtract each window's mean log gap to remove overall scale. Use nearest Euclidean profiles with ties split within 1e−10. Fit on all dates except the target date, average calls per date then dates per ID, and average IDs to get a class profile. For ID matching initially supply the true type. Score calls within ID-day, days per ID, IDs per type and types equally.

| Actual | Calls | Predicted 7 / 8 / 9 from opening | Count, opening → closing | ID, opening → closing | ID guess |
| --- | ---: | ---: | ---: | ---: | ---: |
| 7i | 37 | 10 / 4 / 23 | 55.56 → 45.00% | 18.08 → 30.86% | 20% |
| 8i | 32 | 19 / 1 / 12 | 2.50 → 3.61% | 23.00 → 29.61% | 20% |
| 9i | 25 | 11 / 0 / 14 | 60.71 → 50.40% | 40.48 → 17.46% | 14.29% |
| Balanced | 94 | 40 / 5 / 49 | 39.59 → 33.00% | 27.19 → 25.98% | 18.10% |

* The opening cleared five points over both 33.33% guessing and the ending. Yet raw count hits were only 25 vs 27. Excluding all other calls by the target ID as well gave 36.03% vs 40.09%. The advantage depends on known callers and weighting.
* Closing ID beat guessing and won in two types but lost to opening overall. Closing got 35 raw hits against 28 for opening. The advantage in balanced points was −8.20, −5.12 or +9.69 dropping 7i, 8i or 9i respectively. These are fixed type omissions, not independent trials. Keeping absolute pace gave 43.19% vs 47.13% (opening vs closing).
* After scoring, using the nearest individual training call instead of a template reversed both comparisons. Count gave 35.61% vs 36.82%, centered ID 15.12% vs 28.66%. Frequent callers get more chances under this alternative.

### Joint check without revealing the roster

After scoring, select the roster by predicted length, then match the caller with the specified centered window. Only supply the window itself. The pair of labels must both be right. With an incorrect count the ID can still match by itself. Joint guessing picks one of three counts then one of that count's names uniformly.

| Count window / ID window | Both correct | Balanced joint | Balanced ID alone |
| --- | ---: | ---: | ---: |
| Opening / closing | 7/94 | 10.60% | 21.44% |
| Opening / opening | 8/94 | 10.70% | 20.24% |
| Closing / closing | 5/94 | 4.40% | 16.43% |
| Closing / opening | 9/94 | 9.59% | 14.31% |

Joint guessing gives 6.03%. Rebuilding after each date deletion put opening / closing between 3.40% and 15.09%. On CSV row 644 (header 1) closing shape picked 5703 given 8i but the opening predicted nine. The seven joint successes were rows 752, 753, 984, 1605, 1738, 2015 and 3409. Only one was 8i. A completed series reveals its actual count, so this is a diagnostic of information in each part, not a model of how whales listen.

### Broader prediction at click four

For all 1,508 screened calls with at least four clicks, 260 reached seven. On 43 held dates, adding centered opening gaps to mean log gap worsened equal-date Brier from .109456 to .113814 (required .005 reduction). This broad linear test does not invalidate W04's threshold for a specific opening. Applying its screen after scoring (first two gaps each ≥220 ms, third 15 to under 160 ms, sharp below one third of the first two's mean), just 1/2 sharp vs 2/90 mild historical calls reached seven. Across all seven development dialogue tags the corresponding counts were 30/63 vs 16/344. Unmatched, not the W04 controlled comparison. The catalogue test and those dialogue counts use distinct eras.

## Does a familiar ending predict the next start?

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment), retagged DSWP data. Before exclusions, **all 1,511 nonwearer rows carried IDN 0** across 106a, 114b, 119b, 061b, 078a, 085a, 090a. Name describes the wearer. These dates overlap the S01 dialogue check. As in [#1287](rhythm-roles.md), omit three incomplete REC blocks (239 rows), collapse zero gaps, keep 2,222 rows on one view per day. No spent dates. The [two-tag audit](../current/two-tag-labels.md) explains why arrival times alone cannot assign callers.

On one recorder per date, reconstruct starts and gaps on a 0.1 microsecond calculation grid. This is not measurement precision. At the annotated end of a nonwearer five-click call A, forecast time to the next wearer B start, conditional on observing it within eight seconds. The boundary and type are retrospective. Require two preceding B starts within 16 seconds, latest within eight. Exclude B starting during A, ongoing B or another ongoing A at issue, and tied cue or target starts. Among 908 named-type five-click cues, 521 lacked history, 158 were active, 49 lacked a bounded return and 180 qualified. Absence of a mark does not imply silence.

For 167 cues with a prior completed five of that same local role and type in the excerpt, add the absolute change of the log ratio of the last two gaps. Compare with the corresponding opening change and a test-time rotation of the closing feature within excerpt. Context uses B recency and last period, wearer and other activity over eight seconds, cue span and 1+1+3 status. Both ridge tasks standardize on training dates only, penalty 10, free intercept, clipping to [0,1] or [0,8] seconds. Average within dates then equally across dates.

| Date | Cues | Context MAE (s) | + closing | + opening | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 2.099 | 2.112 | 2.080 | 2.092 |
| 2014-04-24 | 11 | 1.352 | 1.352 | 1.363 | 1.352 |
| 2015-03-02 | 69 | 1.314 | 1.321 | 1.329 | 1.332 |
| 2015-03-19 | 17 | 1.045 | 1.046 | 1.074 | 1.046 |
| 2015-03-26 | 44 | .708 | .709 | .716 | .710 |
| 2015-03-31 | 24 | .755 | .757 | .761 | .752 |
| Equal dates | 167 | 1.2122 | 1.2162 | 1.2205 | 1.2141 |

The test cleared 50 cases and four dates with at least five each. No cases on 2014-04-29. The closing change cost about 4 ms against a required saving of 50 ms over every alternative. Row 514 used 511 as its reference. B started at row 516 after 3.894 s. Adding the closing change moved the prediction from 2.931 to 2.894 s, farther away. These 167 trials reuse 153 target rows.

Removing March 2 saved only 1.2 ms. Removing both FORK dates cost .6 ms with just three sufficiently large dates. Shifting other tracks ±2 ms and reselecting cost 3.6 and 3.3 ms. In later checks, excluding five possible cross-role endpoint collisions within 2 ms cost 4.2 ms. Holding both FORK days out together for their predictions cost 3.9 ms overall. Only four longer 7–9 click comparisons survived on two dates. Separate 103a on 2016-04-12 gave two five-click comparisons, 2.258 vs 2.255 s with development training. Neither sparse check supports transfer.

For a direct **local role** comparison, require previously observed waits ending before the cue for both the same and a different role in the excerpt. Context alone gave .876 s, adding the last same-role wait .881 s and the last other-role wait .847 s. Only 70 trials with 57 distinct target rows on **three** dates (58, 7 and 5). The four-date floor failed. No biological sender contrast was available.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired the errors are .895, .895 and .848 s on 72 trials, so the other role's last wait still helps. With the joined codas cut apart too they are 1.063, 1.080 and 1.083 s on 73 trials, and it no longer does.

A variable role label, annotation boundaries, repeated activity and a shared situation can all mimic a response. No independent source tracks, sound arrival at B, echo rejection, clock calibration, masking or movement control establish a listener here. Next require two independently localized senders for the same recipient on at least three dates, repeated types and comparable prior movement and activity. Compare their endings against both earlier behavior and matched alternate senders.


## Follow-up checks on the same question

Can an apparent ending help predict another whale's next move? These seven exploratory analyses followed the primary result. They reuse annotations and do not constitute independent replications. The split between a detectable ending and a predictable listener response survived these checks. No discovery changes.

| Check | What limited the interpretation |
|---|---|
| [When length becomes predictable](click-horizon.md) | At click eight, only 16 of 38 predicted stops were real when all longer continuations were allowed. |
| [Does slowing signal an ending?](punctuation.md) | A longer last gap occurred in 137/139 long calls but did not reliably predict a new start or a pause. |
| [Two five-click labels](five-switch.md) | All four starts following wearer 5R2 came from an unmatched day. |
| [Returns to a previous type](return-after-switch.md) | 35 returns after 103 switches vs 34.4 on paths preserving transitions. |
| [Within-run warnings](repeat-dynamics.md) | Adding drift raised loss on 329 forecasts. Only 13 switches had usable other-role histories. |
| [Paired changes](paired-changes.md) | Five joint changes vs 5.10 expected. A selected cadence contrast depended on one section. |
| [ATWOOD section audit](atwood-cadence.md) | Three overlapping trials supplied 82% of the local reduction. Only 16/36 periods converged. |

Each report links its plan, post-score choices and replay. S02 is a separate Pacific check of gap shape only. S06 describes movement of the wearer. No additional listeners are identified by either source.

## Replay

Use Python 3.12, NumPy 2.3.5 and curl from the repository root. [Versions](../../experiments/onset-sources.tsv) and [SHA-256](../../experiments/inputs.sha256). Separate data redistribution terms unclear. No raw rows included. No manual decisions.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/DominicaCodas.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
python3 -I experiments/opening-voice/study.py "$D" > "$D/out"
python3 -I experiments/opening-voice/check.py "$D" "$D/out"
python3 -I experiments/opening-voice/joint.py "$D"
```

Codex designed and ran all tests. [Main output](../../experiments/opening-voice/study.py) gives call row, day, true count, ID, then predictions for count, ID and unseen-ID count, each in raw and centered opening then raw and centered closing order. Timing trials give REC, cue, target, reference row(s), observed wait and forecasts. [Separate reconstruction](../../experiments/opening-voice/check.py) verifies primary calls, reference and return rows, and unrotated ridge predictions by decimal timing and augmented least squares. Expect seven joint hits and 1.212211 vs 1.216164 seconds. [Joint checks](../../experiments/opening-voice/joint.py) print four pairs of joint and name-only credits per source row in table order. The code shares observations, not independent encounters.
