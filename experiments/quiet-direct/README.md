# T-2834 · Replaying the direct-path check

[Question and result](../../theories/current/quiet-direct.md) · [PR #2834](https://github.com/DenisSergeevitch/whales2human/pull/2834) · @gulldan with OpenAI Codex, 25 December 2026. Exploratory. This replay starts at eight supplied sample locators. All subsequent decisions are automatic.

## Reproduce

On Linux from the repository root with Bash, curl, uv and cmp. Use an empty working directory outside the repository. The script downloads one 463 MB file from NOAA unless already present there and verifies size and SHA-256 before decoding. Python 3.12, NumPy 2.2.6 and SoundFile 0.13.1.

```sh
E="$PWD/experiments/quiet-direct"
scratch=$(mktemp -d)
cd "$scratch"
bash "$E/replay.sh"
```

Expect `pressure matches` and `plant matches`. [pressure.py](pressure.py) reads the eight peaks, checks the three constructed examples and calculates all pressure bounds. [plant.py](plant.py) checks the time windows on simulated arrivals without audio. Neither program fits a source or needs the exploratory search files.

## What to check

* [Plan before the test on separate clocks](plan.md), commit `59f656b50`. The supplied locators fix one example after viewing the recording. The cross-channel timing comparison was known, as were a preliminary pressure score assuming synchronized sensors and the three fits. The unknown-offset test measures **only a local time gap at each endpoint**, after assigning pulses. Only the measured pressure on the shallower receiver enters the level comparison. In contrast the three examples of possible origins use times on all four synchronized channels.
* [Original results and subsequent checks](pressure.txt). All four sections keep the same 16 settings (two timing readouts, two geometry ranges, four error allowances). Each `centers` field gives first and last included tick for the direct window, then first and last for the bottom window. `levels` are the largest direct and smallest bottom root-mean-square amplitudes of first differences, in raw recording units. The five upper bounds assume other sound and noise of at most zero, the neighboring median, twice that median, the 76th of 80 sorted controls and the maximum control. `inf` means no finite ratio from this comparison. These are sensitivity choices, with no confidence level attached.
* [After seeing the outcomes](geometry.md), commits `4c4812df0` and `e4a519192`. Keeping one depth, bounding horizontal displacement and then keeping one first timestamp increase the number of settings with disjoint windows from 6 to 8, 10 and 12. The original test already passes its primary comparison. Each change only removes combinations inconsistent with the earlier assumptions. The last step constrains the latest direct center, leaving the printed lead interval unchanged.
* [Earlier windows](geometry.md#is-quiet-unusual-in-the-neighborhood), commit `527464322`. A post hoc control using the same 80 background levels moves the full direct search window earlier by 25 to 200 ms. The two `earlier` lines in the pressure report give all eight substituted ratios in order, for each readout. Seven also fall below one. This limits the specificity of a quiet interval. No original score changed.
* [Simulation results](plant.txt). In the original order, apply the same 100,000 by 4 matrix of random errors before filtering the geometry for all four checks. Of 100,000 draws, 5,293 have excessive sensor separation and 48,585 do not yield an informative geometric bound. All 46,122 remaining true leads are covered, including the last step's additional check on the direct time. The plan could also mean drawing the errors after filtering. On that reading the first calculation covers 46,104 of 46,104 informative leads with 48,603 abstentions. This tests the inequalities, not acoustic detection or suitability of a uniform ocean.

A separate Codex agent implemented the plan from the FLAC without seeing the primary implementation. It evaluated the envelope with zero padding and direct summation and recovered all eight interpolated times, both integer energy sums (26,502 and 1,417,140 for the broad primary windows), the original ratio and all three witness errors. Its joint timestamp calculation prompted the last reproduction. Different programs on one recording do not provide a second encounter.

## Credit, overlap and scope

[S1812G](../../SOURCES.md#s1812g-gulf-receivers), BOEM, Cornell University and Woods Hole Oceanographic Institution. [Audio data from the assessment of ocean ambient sound levels in the northern Gulf of Mexico](https://doi.org/10.25921/5zsb-7z22), NOAA NCEI (2023). Canyon SHRU, 7 July 2018, 06:59:29 UTC file. NOAA MD5 `1dc7e3199cfc9a1be8a3826f48bd8a3c` in the [T-2560 inventory](../gulf-pace/inputs.csv). [File, digest, metadata and 2019 deployment report](plan.md#data-and-prior-exposure). Ying-Tsong Lin, John N. Kemp, James R. Ryder, Peter A. Koski and Richard P. Trask, WHOI. [NCEI terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3ABOEM_NGoMexPAM_Raw_Audio) request attribution and carry no warranty. No original audio or third-party tables are redistributed.

The T-2560 detector and track table by @abarsegov with Claude Code guided selection. The replay implements its envelope convention independently. The choice to examine a strong doublet in a pair screened as possible duplicates makes the first peak unusually easy to measure. A detector triggered on a different, earlier wave might have selected another pair. The outcome cannot estimate how often reflections occur, how many whales were present or how often a listener responds. The scoring script reads pressure directly even before a trigger. A missing mark in a catalog would not establish silence. [Earlier work and all shared recordings](plan.md).
