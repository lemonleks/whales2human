# Does listening at 6-12 kHz find more of the short Watkins excerpts?

T-5475 · [#5475](https://github.com/DenisSergeevitch/whales2human/pull/5475) · @ivanbaluta · [Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/56e388a3f46167a76bfbc84ea251d79ecd319147/experiments/watkins-band/plan.md) · [Results](../../experiments/watkins-band/results.txt)

**The band found 46 of 70 archived windows and broadband loudness found 44. The lead remains unresolved.** At the same budget, four windows were found only by the band and two only by broadband. A shared timing shift produced at least as large a lead in 7.37% of positions, above the planned 5% limit.

## What counts as a hit

[William A. Watkins and colleagues](../../SOURCES.md#s63w-watkins-database) recorded the original sound. We use four long mono files from one tape on 21 October 1991, previously checked in [#4615](../../experiments/caller-evidence/README.md#replay). [#1684](../../experiments/watkins-table.md) by @yesetsissenov located shorter excerpts within the sound by matching waveforms. The task is to find those excerpts without using their positions to pick peaks.

Each method gets 17 places to inspect in each file, about one per header second. Both rank the mean square of 81 consecutive samples and keep selected centers at least 0.2 seconds apart. One uses the centered waveform, the other filters it at 6-12 kHz first. A hit means that a center falls inside an excerpt. Each excerpt can earn one hit. Two short catalogue entries with no direct match have no known window and are excluded.

| File | Windows | Both | Band only | Broadband only | Neither | Band hits | Broadband hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 14 | 11 | 1 | 0 | 2 | 12 | 11 |
| B | 17 | 14 | 1 | 1 | 1 | 15 | 15 |
| C | 9 | 9 | 0 | 0 | 0 | 9 | 9 |
| D | 30 | 8 | 2 | 1 | 19 | 10 | 9 |
| **All** | **70** | **42** | **4** | **2** | **22** | **46** | **44** |

In B the totals tie even though each method misses a window found by the other. In D the budget alone forces at least 13 misses. Of 68 candidates per method, 22 band peaks and 24 broadband peaks fall outside the linked windows. Those peaks are unlabelled. The archive cannot tell us how many are false alarms or how many individual clicks either method misses.

## Does the advantage depend on timing?

Giving each file one quarter of the weight, the hit rates were **76.82% and 74.20%**, a difference of **+2.62 percentage points**. Leaving out A, B, C or D in turn gave +1.11, +3.49, +3.49 and +2.38 points. Trimming 10 ms from each end left the gap at +2.62 points. Excluding five windows connected to each other by additional waveform matches gave 44 versus 42 hits in 65 windows and +2.79 points.

For each of 1,459,200 offsets we rotated the windows around their files, using the same shift for all files and both peak lists. The table includes offset zero and ties.

| Score | Offsets at least as high | Share |
| --- | ---: | ---: |
| Band | 5,271 | 0.361% |
| Broadband | 5,609 | 0.384% |
| Band minus broadband | 107,518 | 7.368% |

Both lists line up with the excerpts unusually well under this control. The plan required the band and the **difference** each to fall within the top 5%, with a positive lead in every check above. The difference missed that requirement. Nearby shifts are dependent. These shares describe alignment on this tape and give no confidence interval for other recordings.

## Limits and next test

The archive may favor loud passages. Its [waveform matching](../../experiments/watkins-table/pipeline/recuts.py) used 1.2-4.5 kHz, contained in the broadband signal. These selected windows provide no independent click labels. The four files can overlap on the original tape. The [unverified field clock](../../experiments/w01-watkins-gap/README.md#time-base) limits the band and durations to file units. The filter uses later samples. No caller, listener, echo, behavior or meaning can be inferred.

Freeze independent marks across complete recordings from other dates before running either method. Include quiet intervals. Compare the same review budgets within each date and report misses and unlabelled peaks separately. No thresholds were changed on this tape.

## Replay

Use [S63W](../../SOURCES.md#s63w-watkins-database), the Watkins Marine Mammal Sound Database curated by WHOI and the New Bedford Whaling Museum, described by [Sayigh et al. (2016)](https://doi.org/10.1121/2.0000358). Personal and academic use only. No redistribution of sound or associated metadata. Follow only the four FLAC downloads in the [#4615 replay](../../experiments/caller-evidence/README.md#replay) from the January 2026 archive copy. Set `D` to their directory outside git. The [script](../../experiments/watkins-band/score.py) verifies the [input manifest](../../experiments/w01-watkins-gap/inputs.sha256), four files and [#1684 link table](../../experiments/watkins-table/recuts.csv) against the plan. It decodes the audio and reuses the links without refitting them.

From the repository root with Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3, SoundFile 0.13.1 and libsndfile 1.2.2, run

```sh
python3 -I experiments/watkins-band/test_band.py
python3 -I experiments/watkins-band/score.py "$D"
```

Expect six tests to pass and the [aggregate output](../../experiments/watkins-band/results.txt) to end with `Prediction unresolved`. The tests need no archive files. A separate implementation used rational times, stable sorting and direct mask lookup at each peak minus the shift. It shared the decoder and filter library. All 136 selected centers, window bounds and all eight full shift counts agreed with the interval calculation at every offset. After that check we made the count of distinct direct links explicit in input validation and repeated the comparison. The scoring rules and results stayed fixed.
