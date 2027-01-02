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

## Missing whole cycles cannot explain June

[T-5122 follow-up #5456](https://github.com/DenisSergeevitch/whales2human/pull/5456) · @ignatnikitenko with OpenAI Codex · 1 January 2027 · [Frozen plan](../../experiments/pm05-joins/phase.md) at `744121af8`.

**Use the individual start times even when selecting windows within files.** Deleting any number of complete half-hour cycles from a fixed schedule would leave surviving starts on the same clock phase. All 96 long June steps miss that prediction by more than the one second allowed for filename rounding. The February step also fails. The 12,029 ordinary steps fit exactly by construction. On 11 June at 00:02:53 the next start was 9,896 seconds away, 896 seconds off the nearest multiple. Even dropping any one exceptional left date leaves 66–94 June failures or 67–96 failures overall.

How much of the following file would a search miss by looking only in scheduled recording windows? At each long step we checked the successor against a repeating 15 minutes on and 15 off, starting at the first file in October (fixed), the preceding file (local) or the successor itself (oracle).

| Left date in 2020 | Steps | Failures | Largest error (s) | Files over half outside fixed | Outside local by over half |
| --- | ---: | ---: | ---: | ---: | ---: |
| Feb 21 | 1 | 1 | 370 | 0 | 0 |
| Jun 7 | 16 | 16 | 766 | 10 | 5 |
| Jun 8 | 30 | 30 | 879 | 16 | 19 |
| Jun 9 | 20 | 20 | 874 | 12 | 13 |
| Jun 10 | 13 | 13 | 891 | 8 | 8 |
| Jun 11 | 9 | 9 | 896 | 6 | 7 |
| Jun 12 | 6 | 6 | 609 | 4 | 2 |
| Jun 13 | 2 | 2 | 794 | 1 | 2 |

Of 87,300.571 declared seconds in those 97 files, **46,308.263 s** fell outside fixed windows (57 files lost over half) and **46,541.339 s** outside local windows (56). Even the oracle misses 0.965 s in total because some files run past 900 s, none by half a file. February illustrates why a timing violation need not lose a majority. These fractions apply only immediately after long steps.

Same [SANCTPM05](../../SOURCES.md#sanctpm05-sanctsound-at-gardner-pinnacles) deployment as above, including the T-2776 inventory. All 12,126 steps classified, all 97 successor headers readable, no exclusions or independent encounters. This exploratory check rules out deletion alone on the nominal clock. Recorder logs with independent timestamps could distinguish a changed schedule from filename clock shifts. It does not verify audio frames or any animal response.

Run `python3 -I experiments/pm05-joins/phase.py` from the root with Python 3.10+ and internet access. The [script](../../experiments/pm05-joins/phase.py) checks the original inventory hash and the selected header hash added after the first run. Expect the table above and zero oracle majority losses. Clock-face differences check the interval calculation and explicit window intersections check the time outside. No manual labels.
