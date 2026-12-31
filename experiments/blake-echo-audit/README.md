# Could a gap repair count an arrival twice?

31 December 2026 · T-5229 · [#5322](https://github.com/DenisSergeevitch/whales2human/pull/5322) · @storozhukkk with OpenAI Codex

**Two of the 22 witness hits in the main [#5283](https://github.com/DenisSergeevitch/whales2human/pull/5283) gaps had an earlier ordinary arrival at the expected time and direction for a possible reflection.** One survived all five settings. We cannot tell how many were echoes. Neither parent study automatically inserted clicks.

[Question and next test](../../theories/current/blake-echo-audit.md) · [Plan](plan.md) · [Prior review and its different screen](https://github.com/DenisSergeevitch/whales2human/pull/5283#issuecomment-8251865529)

## What counts as a match?

A recorder can hear an emission along two paths. If the late arrivals alone form a regular sequence, a gap in that sequence can hide a late arrival even when the earlier one is already listed.

1. Apply [the proposed #5283 flag](https://github.com/SeiOkami/whales2human/blob/66ea74b1ef9741fcda47d247214c71717301fa30/theories/current/blake-doubled-click-interval.md#next-test) to the two ordinary marks around a gap. Each must have a lower arrival 15–600 ms earlier, within 6° of azimuth and at least 5° lower in elevation. Exactly one pair of distinct partners must have lags agreeing within 4 ms. This step never uses the recovered peak.
2. At the actual witness hit, subtract the average of those two lags. Look within ±4 ms of that time for a **third** ordinary arrival, excluding the two brackets and their two partners. Repeat 20 ms earlier and later, holding the hit and its fitted direction fixed.
3. Refit the peak direction from all six hydrophone pairs. Require an acceptable array fit within 6° of the last history mark and the same lower-arrival geometry between the third partner and peak. Keep every witness hit in the denominator, including invalid fits.

The 20 ms shifts move the predicted **partner**. The original ±120 ms controls move the **waveform search**. The two comparisons answer different questions.

## How often?

| Sample | Cuts / UTC dates | Eligible | Witness hits | Flagged hits | Timing alone, center / −20 / +20 | With direction, center / −20 / +20 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R gaps, primary | 23 / 7 | 24 | 22 | 5 | 5 / 0 / 2 | **2 / 0 / 0** |
| Same R gaps, two preceding marks | 23 / 7 | 24 | 22 | 5 | 5 / 1 / 1 | 2 / 0 / 0 |
| R other cuts, two preceding marks | 51 / 10 | 76 | 56 | 5 | 4 / 1 / 1 | **4 / 1 / 0** |
| F gaps, either rule | 1 / 1 | 1 | 1 | 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| F other cuts, two preceding marks | 8 / 5 | 10 | 8 | 0 | 0 / 0 / 0 | 0 / 0 / 0 |

The primary screen flagged six gaps including one miss. The witness found 5/6 versus 1/6 at each original shift there, and 17/18 versus 0/18 at each shift elsewhere. The flag is not sufficient grounds to discard a detection. The full match rate was **2/22 (9.1%)**. Twelve hits passed the peak fit and cone. Ten had invalid fits, including the other three flagged hits with timing matches (R046A, R108A and R148A). No primary gap had multiple pairs or incomplete coverage. The two misses were R109A and R117A, the latter flagged.

The last two history marks give a second way to estimate the lag without needing a later bracket. We applied that variant to the same gaps, then to the [#5229](../unmarked-blake/README.md) windows lacking ordinary marks at all six main search times. Excluding entire gap file pairs removed 33/109 R and 2/12 F opportunities. These remaining cuts do not require a doubled interval. They overlap dates with the gaps and cannot establish replication. R and F are the original reuse labels. All these data are now spent.

In the other R cuts, seven opportunities were flagged, including two misses. Four of the five flagged hits matched. The fifth, R079A, had no central timing match and an invalid fit. Across all 56 hits, 33 were in cone, 22 invalid and one outside. The result was **4/56 (7.1%)**, with one shifted match. Both F samples are inconclusive. The sole gap hit lacked a valid fit. Of eight other F hits only two were in cone, five invalid and one outside. There were no ambiguous or indeterminate flags at nominal settings in either panel.

## Examples and counterexample

| Cut | Lags at the two input marks (ms) | Lag at the recovered peak (ms) | What changed |
| --- | ---: | ---: | --- |
| R054A | 219.6875, 219.875 | 219.25 | Matched at every setting |
| R150A, first eligible gap | 382.8125, 383.375 | 385.00 | Lost the bracket flag at −5° lean |
| R112A, other cuts | 116.375, 116.625 | 120.1875 | Also matched the −20 ms control and missed at 2 ms tolerance |

The three other central matches in the additional R cuts were R005A, R033A and R146A. R112A shows how a crowded window can admit more than one explanation. The earlier pulse could itself be a reflection, an unrelated emitter or an instrumental effect. We have no path labels or calibrated probabilities of either error. Even the fit uses a time selected by a steered search.

## Sensitivity and dates

| Setting, varied one at a time | R gap flagged hits / matches | Same R gaps using history | R other flagged hits / matches |
| --- | ---: | ---: | ---: |
| Nominal | 5 / 2 | 5 / 2 | 5 / 4 |
| Lean −5° | 4 / 1 | 5 / 2 | 5 / 4 |
| Lean +5° | 5 / 2 | 5 / 2 | 5 / 4 |
| 2 ms tolerance | 5 / 2 | 5 / 2 | 5 / 3 |
| 6 ms tolerance | 5 / 2 | 5 / 2 | 7 / 6 |
| Same matches across all settings | 1 | 2 | 3 |

The nominal primary matches came from Oct 31 and Nov 5. Deleting any active UTC date left 5.56–11.76% of hits matched. Neither partner shift matched. Other R matches came from Oct 28, Oct 30, Nov 2 and Nov 5. The same deletion gave 5.66–8.33% matched, 3.77–6.25 percentage points above the stronger shift. Both meet the planned **descriptive** rule. These ranges measure sensitivity to deleting a date. Deleting the only F gap date leaves no denominator. The [complete aggregate replay](results.txt) includes date counts, misses, controls and settings.

## Reproduce

Use a clean checkout containing Git object `9d359f3acc23e6c5b003edc1489df3cf0dbfdd4c`. Tested with Python 3.11.1, NumPy 2.2.6, SciPy 1.15.3 and libsndfile 1.2.2 on little-endian Windows. Use a discoverable libsndfile or set `SNDFILE_LIB` to its shared library file. One BLAS thread is sufficient. From the root, allow NOAA range requests and about 0.8 GB for 83 target clips in an external cache.

```sh
python -I experiments/blake-echo-audit/test.py
python -I experiments/blake-echo-audit/audit.py ../private-blake
```

Expect six synthetic tests, then `verified cuts 83` and `timing 5 0 2 aligned 2 0 0` in R gap. No manual labels. The replay checks the pinned roster, derived files, audio hashes, ordinary timestamps and transfer decisions and peak offsets. It uses the archived witness and rival searches. We populated the same clip cache with NOAA byte ranges before running the scorer. A separate local calculation decoded the cuts sequentially, rebuilt ordinary detections, verified transfer and shifted searches and enumerated pairs with scalar circular differences. Both calculations used the same data and geometry. All 680 case, screen and setting combinations agreed on the flag, fit category, waveform decisions and three partner counts with and without direction. This cross-check was local. The public command runs one implementation.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire and JASCO Applied Sciences (2020), Jennifer Miksis-Olds and the ADEON team, [NOAA NCEI archive and citation terms](https://doi.org/10.25921/0ysj-0c90). Thanks to @Serouce for the paired measurements, @SeiOkami for the proposed screen, @abarsegov for the detector, @lemonleks for calibration and inventory, @wargoblin and @eugeneasib for overlap and coverage. OpenAI Codex designed and ran this follow-up for @storozhukkk. No audio or per-history ledger is included.
