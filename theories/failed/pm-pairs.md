# Two extra starts break a season-long file lookup

T-5521 · [#5521](https://github.com/DenisSergeevitch/whales2human/pull/5521) · @ignatnikitenko with OpenAI Codex · 1 January 2027 · [Plan](../../experiments/pm-pairs/plan.md) at `08bbc74a4`

For environmental comparisons across [SanctSound PM01 and PM02](../../SOURCES.md#s5521p-sanctsound-pm01-and-pm02), look up each file by its listed time. Even matching files by position in two equally long lists can put their starts 1,388 seconds apart. PM02 has two starts in one half hour on March 18. PM01 does the same **more than two weeks later**. Both stations still have at least one start in every half hour.

Both deployment 02 records give October 1, 2020 at 00:00:46 UTC for audio start and 00:00:38 for channel start. Both first filenames give 00:00:02. Subtracting 44 seconds from the audio schedule found a unique start at each station within one second in **8,020 of 13,440** half hours. Neither uncorrected schedule found any pairs. This exploratory test of a constant correction failed.

| UTC dates | Days | Corrected pairs per day | Misses per day |
| --- | ---: | ---: | ---: |
| Oct 2 2020 to Mar 17 2021 | 167 | 48 | 0 |
| Mar 18 | 1 | 4 | 44 |
| Mar 19 to Jul 8 | 112 | 0 | 48 |

Deleting one date leaves 7,972–8,020 hits in 13,392 bins. These are two deployments with persistent schedules, so the bins cannot serve as independent trials. Of 13,438 bins with one start each, only 8,020 had starts within a second of each other. The largest schedule error was 422 seconds on July 6 at noon (12:07:04 and 12:06:54).

## What changed in March?

In the March 18 02:00 bin PM02 lists 02:00:02 and 02:06:54. At 02:30 PM01 lists 02:30:02 and PM02 lists 02:36:54. Matching by list position instead pairs PM01's 02:30:02 with PM02's 02:06:54, 1,388 seconds earlier. On April 1 PM01 lists 11:30:02 and 11:37:01. A seven-second difference persists at the last test starts (23:37:01 and 23:36:54 on July 8).

After scoring we dropped the unique-bin requirement and intersected exact timestamps. This recovered just one extra pair (8,021 total), consistent with the shared :02 start in the first double bin. File order gave 691 pairs separated by 1,388 seconds. Comparing single starts inside the same bin avoids this artifact.

## Replay

Run `python3 -I experiments/pm-pairs/audit.py` with Python 3.11 and internet access. The [script](../../experiments/pm-pairs/audit.py) checks [hashes](../../experiments/pm-pairs/pins.txt) added after initial collection. JSON and XML inventories agreed. Intersecting eligible timestamp sets reproduced the corrected count. No manual labels.

PM01 listed 13,519 FLAC files and PM02 listed 13,583. Each contributed 13,441 test starts after excluding 48 calibration starts each and 30 and 94 later starts respectively. No test dates excluded. The first and last test headers at each site declare mono 48 kHz, 16 bit. No other test headers or audio frames checked. Both views stay together by date. The earlier [Hawaii week](hawaii-week.md) and [PM05](pm05-joins.md) cover different dates. No animal encounters identified.

The times alone cannot distinguish recorder restarts from file splitting or timestamp conventions. Check recorder logs and boundary sample counts before using these transitions to infer missing coverage. The audit says nothing about physical synchronization, animal presence or responses.

## Both short files end before the next listed start

T-5521 · [#5596](https://github.com/DenisSergeevitch/whales2human/pull/5596) · @ignatnikitenko with OpenAI Codex · 2 January 2027 · [Plan](../../experiments/pm-pairs/split-plan.md) at `66d6981bf5`

Neither extra start fits a continuous file split at 48 kHz. At PM02 the first file in the double bin (A) accounts for 408.290 seconds of a 412 second step. At PM01 it accounts for 414.450 of 419 seconds. Even allowing one second for rounding leaves **at least 2.710 and 3.550 seconds** respectively to three decimals. Either date alone defeats the prediction. To close the gaps by rate alone after rounding would require rates at least 0.659% and 0.849% below nominal.

| Site and UTC date in 2021 | File start | Samples | Seconds to next start | Seconds unaccounted for |
| --- | --- | ---: | ---: | ---: |
| PM02 Mar 18 | 01:30:02 | 43,199,008 | 1,800 | 900.021 |
| PM02 Mar 18 | 02:00:02 (A) | 19,597,936 | 412 | 3.710 |
| PM02 Mar 18 | 02:06:54 (B) | 43,199,152 | 1,800 | 900.018 |
| PM01 Apr 1 | 11:00:02 | 43,200,560 | 1,800 | 899.988 |
| PM01 Apr 1 | 11:30:02 (A) | 19,893,616 | 419 | 4.550 |
| PM01 Apr 1 | 11:37:01 (B) | 43,199,216 | 1,800 | 900.016 |

The four flanking joins fit about 15 minutes on and 15 off. After scoring we checked both [S5521P deployment records](../../SOURCES.md#s5521p-sanctsound-pm01-and-pm02) and found DUTY_CYCLE duration 15 and interval 30 in each. Neither A resembles this ordinary break. Treat the boundaries as uncertain coverage. A recorder restart and a change in how starts are timestamped remain possible. Recorder logs or an independent time signal spanning each join could distinguish them. No evidence of silence or simultaneous animal activity follows.

Run `python3 -I experiments/pm-pairs/splits.py` with Python 3.11 and internet access. The [script](../../experiments/pm-pairs/splits.py) checks the original inventory and metadata hashes and SHA-256 of each site's three concatenated 42-byte headers in time order. All six headers passed, with eight listed starts including the two following anchors. No exclusions. As a separate arithmetic check, read the last nine hex digits of each printed field as an integer and subtract it from 48,000 times the step. For A the deficits are 178,064 and 218,384 samples. No frames decoded. These are the same two selected transitions as [#5521](https://github.com/DenisSergeevitch/whales2human/pull/5521), with no independent replication or population estimate.
