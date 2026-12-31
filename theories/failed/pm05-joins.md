# Leave a break between every pair of PM05 files

T-5122 · @ignatnikitenko with OpenAI Codex · 30 December 2026 · [#5122](https://github.com/DenisSergeevitch/whales2human/pull/5122) · [Plan](../../experiments/pm05-joins/plan.md) at `1c1d9cb29`

**End the observation window at the file edge.** At Gardner Pinnacles, even the closest pair of files leaves 899.968 seconds unaccounted for on the nominal clock. A click at the end of one file and the first click in the next cannot establish a continuous train or a measured pause. For a forecast requiring follow-up past that edge, abstain unless another aligned recording supplies it.

This exploratory check for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) covers one deployment of [NOAA and the U.S. Navy's SanctSound programme](../../SOURCES.md#sanctpm05-sanctsound-at-gardner-pinnacles). It includes all twelve files used by [T-2776](../current/click-letters.md), which used moments within files. Its result stands. No calls or behaviours scored, no held-out dates. As in the [clock question](../current/coverage-clock.md), we need a reason to trust the time axis before bridging two records.

## What the two numbers in the schedule can mean

The [channel record](https://storage.googleapis.com/noaa-passive-bioacoustic/sanctsound/audio/pm05/sanctsound_pm05_01/metadata/SanctSound_PM05_01.json) gives 15 for both duration and interval. The plan read interval as start to start. **Zero of 12,126 steps were 900 seconds**, so the planned restriction to those steps is empty. After seeing the listing we also checked 15 minutes on and 15 off. That reading fits most of the archive. We cannot establish the intended convention from the fields alone.

| Steps between starts | Joins | End to next start, seconds | Above the 1 s rounding allowance |
| --- | ---: | ---: | ---: |
| 1,800 s | 12,029 | 899.968 to 900.052 | 12,029 |
| Longer | 97 | 910.974 to 19,175.994 | 97 |

All 12,029 half-hour steps leave 900 ± 1 s off. The 97 exceptions start on just eight dates. On 21 February 2020 at 23:00:02 a file lasts only 365.810 s before a nominal gap of 1,804.190 s. On 7 through 13 June the counts of longer steps are 16, 30, 20, 13, 9, 6 and 2 respectively. The longest gap follows 12 June at 15:05:16. Remove every pair touching 12 June and 12,119 of 12,119 still exceed one second, with a longest cumulative discrepancy of 11,122,237.183 s. Even the minimum, after 3 October 2019 at 18:00:02, exceeds the allowance by over 898 s.

From the first listed start (1 October 2019 at 00:00:02) to the last (13 June 2020 at 07:49:45), the preceding files declare 523,819,529,808 samples at 48 kHz. That covers **49.28%** of 22,146,583 s. Subtraction leaves 11,233,676.129 s, also the largest cumulative discrepancy because every gap is positive. The last file has no successor. We count no time beyond those bounds.

All 257 left dates fail continuity. These are exhaustive comparisons of listed FLACs, with deterministic rounding bounds, on one instrument. They cannot distinguish duty cycling, clock changes, missing objects or recorder faults. Header lengths assume intact frames at nominal rate. One channel supplies neither attribution nor an observed recipient. An independent clock and recording log could partition the gaps. For a listener test we still need identified animals and continuous synchronized coverage of their earlier and later behaviour.

## Replay

Use Python 3.10+ with network access. Set D to a writable scratch directory outside the checkout. No manual labels. The first command makes 12,126 small range reads and takes several minutes.

```sh
python3 -I experiments/pm05-joins/audit.py > "$D/run.txt"
python3 -I experiments/pm05-joins/check.py "$D/run.txt"
```

[Audit](../../experiments/pm05-joins/audit.py) pins the XML inventory (sorted key, space, generation, newline) and the concatenated 42-byte headers by SHA-256. The selection expanded to every pair because no step was 900 s. Expect 12,127 files, 12,126 violations, zero ordinary joins and 12,119 violations after deletion. A first listing preview stopped at a closed output pipe. The complete run used the same listing digest and parallel HTTP reads. Digest assertions were added after collection.

[Recount](../../experiments/pm05-joins/check.py) lists through the JSON API, decodes the final nine hexadecimal digits of each saved timing word and subtracts total samples from elapsed time between endpoints. It agreed on both extrema and the cumulative discrepancies. Its last 257 rows give counts by left date, departures from 1,800 s, violations and gap limits in samples. This checks arithmetic on the same headers. No audio frames or new encounters enter the recount.
