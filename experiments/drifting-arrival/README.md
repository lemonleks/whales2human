# A later pulse is predictable on one recorder. Can a tag wearer be answering?

25 December 2026 JST · @gulldan with OpenAI Codex · Exploratory follow-up to [T-749](../../theories/current/two-tag-labels.md) and [T-2648](../../discoveries/click-imprint.md). One reused encounter supplies the positive result.

**If the responder stays within 40 m of a tag at reception and emission, one fixed response time cannot account for both selected sequences on 20 May under the tested direct-path assumptions.** Among 96 proposed links, at most 50 fit one wait even with separate hearing and emission points. Reassigning the marks within the same track pairs gives at most 53 links at one wait with this 40 m limit, up to 15 m/s motion and 4 ms lag error. The simpler point model gives 48 under its primary settings. Each series on its own can fit a different wait in the body-extent model. A hydrophone can predict the later energy from its own history. These results leave open a changing path, synchronized sources, a change of source between sequences, a variable wait, a fixed wait by a more distant untagged whale or mixtures of sounds. We cannot identify a caller, a tag wearer, hearing, attachment or a next movement.

## What the recorder predicts

[Plan f1fd1c005](plan.md) · [scores](score.txt) · [independent calculation](check.txt). The entire encounter had already been studied. Our earlier straight line missed progressively later arrivals. Here each forecast precedes its own outcome. A trigger comes from a rise in the preceding 12 samples on B. It is a detector event, potentially a secondary pulse. At that instant, predict an 8 ms window from a fitted delay plus a correction based only on completed earlier windows. A hit has at least 3 dB more energy than the median of 16 nearby windows. Each control displacement gets the same scoring rule. None of the 192 nominal B windows clipped for any paired-start method. No trigger was excluded.

Both recorders were used for initial calibration (46 matched links, first 45 s on A and 46.190 s on B). All five methods use the **same current B trigger**. Only the source of subsequent delay adjustments changes.

| Adjustment after calibration | First 52 s, n=123 | Last 28 s, n=69 | Total, n=192 | Best single local shift | Better of ±400 ms |
|---|---:|---:|---:|---:|---:|
| None | 55 | 6 | 61 | 96 | 51 |
| Prior B | 85 | 52 | **137** | 120 | 74 |
| Prior A, 1 s guard | 84 | 52 | 136 | **137** | 74 |
| Prior A, 2 s guard | 84 | 52 | 136 | **138** | 74 |
| Equal average | 85 | 53 | 138 | 128 | 74 |

B's own correction gained 84 hits and lost 8 against the line, a net 39.58 percentage points. Deleting any one 10 s block without refitting still gave at least 32.93 points. Its strongest local competitor, +10 ms, had 72 and 48 hits in the two sections. On the 102 irregular triggers, using the true trigger gave 69 hits versus 21 using the midpoint of the two neighbours, with 59 gains and 11 losses. The midpoint even sees the future. Actual trigger timing matters beyond that simple smooth rhythm.

**Transfer failed.** The 1 s guarded A adjustment won on 2 events missed by B and missed 3 won by B. It lost the local shift comparison in the second section (52 vs 55). Averaging gained only one hit overall, short of the 5-point criterion. These tests do not ask whether A could locate the B trigger from scratch. A second tag could still help for localization.

### Remove paired calibration

[Plan 3f7690e0c](solo-plan.md) · [all eleven files](solo.txt) · [cross-check](audit.txt). Each recorder chose its own starting line using only the prefix and a grid informed by prior work. B picked 197 ms at second 23 with slope −1.7 ms/s. Its line scored 87, the corrected version **137**, best shift 120, cycle 73. Same hit count as the paired start. A gave 141/192 vs 119, best shift 98, but its last section tied its own line 54/68. It failed the requirement for gain in both sections.

On **23 May** the search failed the two-clip requirement, **0/7 eligible clips passed**. Clips 1 and 4 were too short. In 2 and 7 it abstained (171 and 242 future triggers). Results below are by clip. A shared date, overlapping excerpts or uncertain sources cannot supply independent animal counts.

| Clip | Hits / scored | Fixed line | Best local shift | Unscored future triggers | Clipped hits |
|---|---:|---:|---:|---:|---:|
| 3 | 29/120 | 31 | 61 | 0 | 4 |
| 5 | 37/53 | 37 | 30 | 0 | 0 |
| 6 | 34/130 | 32 | 45 | 0 | 0 |
| 8 | 105/254 | 93 | 191 | 0 | 3 |
| 9 | 24/117 | 13 | 57 | 87 | 0 |

Clip 9 left the allowed delay range. Clip 5 beat shifts but tied its line and had only 17 midpoint cases. A missed track says nothing about whether a whale replied. The first solo run stopped after A15 because B19 was absent from the May manifest. The recorded [input correction](solo-plan.md) used the exact existing B19 hash. Rounding the absolute sample instead of the lag in the grid made no change to any printed result.

## What a fixed direct reply would require

[Plan 456d8db3c](wearer-plan.md) · [results](wearer.txt). This separate retrospective calculation returns to T-749 detections on the **full** recordings. Its 96 links are not the 192 online opportunities. The two earlier tracks (0 and 13) each have 144 events. The two later tracks (3 and 16) have 52 and 103. The original ordered matching selected 46 and 50 links. The first and second set begin around 21 and 98 s on A. The first set has B lags of 153–191 ms, the second 40–73 ms. A change in who was clicking across the gap is a serious alternative. No common clock offset is subtracted from a within-device lag.

Let q be the time between the second source receiving the first pulse and producing its own. Assume straight direct paths in a uniform medium, sound speed c, all source and receiver speeds ≤w and same-device lag errors ≤e. Let a tag be within R of the second source at hearing and again at emission. This is a test assumption, with **no** evidence of a verified on-body interval. The tag can receive the first pulse up to R/(c−w) earlier than the source and the reply up to R/(c−w) after emission. Thus a lag d on this tag requires

    q ≥ max(0, d − e − 2R/(c−w)).

For the other direction let D be the true arrival gap at either recorder. The indirect route from first emission via reception and reply covers c(D−q) more acoustic distance than the first wave's direct path. To connect those segments for the triangle inequality, bridge at most wq for movement of the responding point and wD for the recorder. Thus c(q−D) ≤ w(q+D). We assume a single moving point for reception and emission, with no separate offset inside the body. The smaller lag across the two devices gives

    q ≤ (min(d_A,d_B) + e) (c+w)/(c−w).

Each link now admits an interval for q. The interval is deliberately generous. Any overlap is a necessary condition only. Examine every lower endpoint, even allowing the favorable tag to change at each link. For rematching, admit **all** pairs 0→3 and 13→16 between 0.5 and 300 ms apart on both tags (52 + 52 alternatives). Drop smoothness, order and overlap constraints. Use a mark only once. No arbitrary searches outside those four tracks.

| w, e, R at c=1,500 m/s | Max of 96 fixed | Max with reassignment | Wait range required for any 72 of 96 | Any 87 | All 96 |
|---|---:|---:|---:|---:|---:|
| 5 m/s, 2 ms, 20 m | 48 | 48 | 102.00 ms | 112.58 ms | 119.40 ms |
| 15 m/s, 4 ms, 20 m | 50 | 50 | 97.14 ms | 107.72 ms | 114.61 ms |
| 15 m/s, 4 ms, 40 m | 50 | 51 | 70.20 ms | 80.78 ms | 87.67 ms |

Each column of wait ranges is a lower bound. For example, even discarding the most inconvenient quarter of selected pairs leaves a range of at least 102 ms under the first assumptions. On the first pair a wearer of B must wait at least 162.17 ms, while pair 95 requires at most 42.77 ms. An animal could change its latency. There is no biological speed limit inferred from these numbers.

**The result depends strongly on combining the two stretches.** Within the first series, the primary limit is 38/46 fixed, 39 with reassignment. Within the second it is 48/50 either way. Under the 15 m/s, 4 ms, 20 m setting, independent choices of q and pairing in the two stretches allow 46 and 50. The [audit](audit.txt) uses the smaller count of distinct early and late times as an upper bound, then constructs a matching of that size. Simply counting edges failed on the first series with 40 m, where 50 feasible edges give only 47 unique assignments.

### What if the ear and the sound source are separate?

[Additional plan 35758c3b4](wearer-plan.md#body-extent-sensitivity-0934-jst-after-the-preceding-results) · [limits](body.txt) · [check](extent.txt). Drop the point assumption. At reception the nearby tag cannot receive the initial wave more than R/(c−w) later. The reply can reach that tag no earlier than emission. Consequently **q ≤ d + e + R/(c−w)**. Allow the more favorable device independently for each end of each admissible interval.

| w, e, R | Fixed links | Rematched maximum | Minimum range for 72 fixed links | All 96 |
|---|---:|---:|---:|---:|
| 5 m/s, 2 ms, 20 m | 50 | 51 | 86.13 ms | 103.94 ms |
| 15 m/s, 4 ms, 20 m | 50 | 51 | 81.86 ms | 99.67 ms |
| 15 m/s, 4 ms, 40 m | 50 | **53** | **41.45 ms** | **59.27 ms** |

**Either stretch by itself now admits all 46 or 50 selected links.** The robust observation concerns the proposed *single wait across both*. Distinct endpoint counts gave 48 as an upper bound for the first stretch at 40 m, 15 m/s and 4 ms. Exhaustive enumeration of competing edges confirmed that only 47 could coexist there. A biological interpretation would additionally need correct grouping, true direct arrivals and proximity to a worn tag. T-749 attributed the faint tracks to other whales based on their low recorded levels. Proximity to the responder is therefore a substantive assumption.

## How far does the exclusion reach?

[Post-review plan](wearer-plan.md) · [calculation](proximity.py) · [full results](proximity.txt). The original opening omitted the proximity condition. [@DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/2795#pullrequestreview-6502931029) reproduced the counts and noted that the intervals overlap at 75 m (5 m/s, 2 ms) and 70 m (15 m/s, 4 ms). We verified both. A fixed wait by a more distant untagged whale is a live explanation.

Keep the body-extent allowances above. Across the 96 links let L be the largest of the smaller within-tag gaps (190.929608 ms) and U the smallest of the larger ones (42.852057 ms). A common nonnegative wait first becomes possible in these intervals when L − e − 2R/(c−w) ≤ U + e + R/(c−w). In seconds and metres the boundary is R = max(0, (L−U−2e)(c−w)/3).

| Speed and lag error | Boundary for the 96 assigned links | Common wait there | Rematched maximum one whole metre below the first passing integer | At the first passing integer |
|---|---:|---:|---:|---:|
| 5 m/s, 2 ms | 71.798646 m | 92.877907 ms | 94 at 71 m | 97 at 72 m |
| 15 m/s, 4 ms | 69.338388 m | 93.544574 ms | 95 at 69 m | 97 at 70 m |

The rematch searches the same 104 candidates. Its integer threshold is for at least 96 distinct links, which need not be the 96 originally assigned. An independent extraction and enumeration at upper endpoints checked the interval transitions and matching counts. Proximity is an allowed maximum distance between tag and responder at hearing and emission. The interval construction even lets the favorable tag differ between upper and lower bounds. Overlap is necessary but cannot locate the sources, demonstrate one feasible trajectory or establish a reply.

## Could the break between series explain the result?

[Plan 8656f12ae and subsequent speed check 9ec59cb73](middle-plan.md) · [all combinations](middle.txt) · [speed limits](speed.txt). In the intervening 52 s there are 122 earlier marks. 73 have at least one admissible later combination (239 alternatives in total). The other 49 lack such a pairing under these rules. Nothing establishes silence. A reference permitting changing lags selects 55 ordered links subject to a smoothness screen. It includes no knowledge of outer delays. Using only T-749 accepted late matches there are 77 alternatives for 42 earlier marks, and the reference drops to 31.

| Maximum links inside this section | All alternatives | Remove second 86 | Accepted only | Accepted and remove second 86 |
|---|---:|---:|---:|---:|
| No fixed q, order only | 69 | 66 | 40 | 37 |
| No fixed q, smooth reference | 55 | 55 | 31 | 30 |
| Fixed q, order only, 5 m/s, 2 ms, 20 m | 54 | 51 | 34 | 32 |
| Fixed q, order only, 15 m/s, 4 ms, 20 m | 58 | 55 | 35 | 33 |
| Fixed q, necessary speed limits, 5 m/s, 2 ms, 20 m | 52 | 50 | 33 | 31 |
| Fixed q, necessary speed limits, 15 m/s, 4 ms, 20 m | 57 | 55 | 35 | 33 |
| Fixed q, necessary speed limits, 15 m/s, 4 ms, 40 m | 62 | 60 | 35 | 33 |

The primary one-link deficit reverses with larger errors and speeds. The stricter heuristic smoothness rule gives 45, 48 and 51 at fixed q on all alternatives. We added a physical check after seeing the reversal. Propagation between moving points changes an interval by at most a factor (c+w)/(c−w) in either direction. Apply that bound three times from a direct recording through first emission and receipt at the second source to recording of the reaction. Allow timing error at all endpoints. This still assumes a common responding point. The second 86 exclusion removes three early events, including two known contested assignments. **There is no robust exclusion from this section alone.** Neither direction of the counting algorithm establishes that the feasible timings came from an animal.

## How to reproduce

[Original S04 recordings and credit](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), [article](https://doi.org/10.1038/s41598-025-97009-z). DSWP, R/V Balaena and field teams collected the sounds. Gero and Mevorach contributed collection and annotation, Gubnitsky processed the data. The programs read audio only. File terms are unclear, so no audio, sheets or individual arrival tables are included. Use the [recorded hashes](../sensor-shape.sha256) for A15/B19 and [May hashes](../may-audio.sha256) for the 23 May files. The scripts abort if inputs differ.

Place sw140a_Coda_15.flac, sw140b_Coda_19.flac and sw143a_Coda_1.flac through sw143a_Coda_9.flac in a single directory and set S04 to its path. From the repository root, run

```sh
sh experiments/drifting-arrival/replay.sh "$S04"
```

[Replay](replay.sh) uses uv with Python 3.12, NumPy 2.2.6, SciPy 1.15.3, SoundFile 0.13.1 and xlrd 2.0.2. It compares ten reports byte for byte. The event export lives only in a temporary directory. [check.py](check.py) independently rebuilds all 960 paired-start predictions and scores using blockwise decoding and separate window arithmetic. It shares the pinned T-749 extraction. Replacing future audio at 65, 95 and 115 s leaves all prior predictions unchanged. [audit.py](audit.py) checks both single-tag starts from direct sums, rebuilds the full tracks, and verifies the response limits from the opposite interval endpoints. [middle.py](middle.py) checks chain maxima in both time directions. These are calculation checks on shared observations.

The same encounter appears in [T-997](../../theories/failed/faint-groups.md), [T-1209](../../theories/current/ongoing-rhythm.md) and [T-2557](../../theories/failed/echo-ridges.md). The last study searched shorter delays around strong marks. [T-2497](../../theories/failed/wilkinson-pairs.md) shows why even a smooth path is insufficient to assign an echo. Dropping May 20 removes the entire positive case. There is no independent encounter estimate, proof of two sources or justified listener-stage change.

**Decisive next observation.** Localize the early and late pulses on synchronized, separated receivers with independent depth and tag positions. Fit an image source and two direct sources on one subset. Freeze predictions for an unused receiver and an unused encounter. Look for a second emission location inconsistent with the moving image. Before forecasting behavior, verify who wore each tag at those instants and when the first signal could have reached the proposed recipient.
