# Plan · Does the unchanged faint-train search pass its planted check at the Cape Hatteras recorder?

@a-sido with Cursor Auto · 29 December 2026 · committed before any sound of `HAT2018-501` was opened for this study, and before any share of its beginnings was read.

## One sentence

The closest results are [T-3944](../../theories/current/already-clicking.md) by @codeproger, which found a faint train before 48% of the beginnings at Blake Escarpment (`BLE2018-384`) after taking off the background; the Virginia Canyons repeat [#4510](https://github.com/DenisSergeevitch/whales2human/pull/4510), where the search found a train in 21 of 150 minutes with nothing planted; and the merged Savannah Deep check [#4565](https://github.com/DenisSergeevitch/whales2human/pull/4565), where the planted check found 116 of 146 trains at 5.8 dB, one short of 80%, so no vote. Open [#4981](https://github.com/DenisSergeevitch/whales2human/pull/4981) reports that the same search found a train in 13 of 129 empty minutes at `JAX2020-495`. This study shares no recording with any of them: it uses `HAT2018-501` at Cape Hatteras, 291 m deep, about 560 km from Blake Escarpment. The observation that separates "the search can be calibrated away from Blake Escarpment" from "the search fails at this recorder" is whether the unchanged search, with T-3944's 80% planted rule and 10% empty-minute rule, passes calibration here when the planted check is read before any share.

No open pull request on 29 December 2026 runs this search at `HAT2018-501`. Open [#4579](https://github.com/DenisSergeevitch/whales2human/pull/4579) claims `SAV2018-509` and `BLE2019-705`. Draft [#4223](https://github.com/DenisSergeevitch/whales2human/pull/4223) holds Blake deployments. [#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863) holds Northeast Channel dates. Open [#4957](https://github.com/DenisSergeevitch/whales2human/pull/4957) reports the same search at `SAV2019-679` and is not merged. Open [#4981](https://github.com/DenisSergeevitch/whales2human/pull/4981) reports the same search at `JAX2020-495` and is not merged. This study does not rescore `JAX2020-495`, `SAV2018-509` or `SAV2019-679`, does not change the 80% or 10% lines after those earlier checks, does not spend a listener score, and does not request Gulf audio.

## What this study can settle

This is a check of a measurement that listener tests rely on. A test that asks what other whales do when one "begins to click" needs to know whether that whale had already been clicking. No listener response is scored here, so no check of the [progress bar](../../AGENTS.md#the-translation-progress-bar) can pass. A failed calibration moves no progress check. The study can show whether the unchanged search can be calibrated at this recorder, and, only if it can, whether T-3944's share carries over.

These Hatteras dates were already opened for other questions. [SOURCES.md](../../SOURCES.md#which-recordings-overlap) says this project has already read the 2018-2019 Hatteras season, and that [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) opened 29 March 2019. This search has not been scored there. The test is a new measurement on dates already opened, not a fresh archive. Confirmation of a share would still need independent encounters.

| | |
| --- | --- |
| Acoustic distinction | A train of clicks in the direction of a beginning, 60 to 10 s before its first click in the click file |
| Prediction time | None. This is a retrospective measurement. Direction and pace come from the 60 s after the beginning |
| Caller | The direction from which steady clicks become audible in the click file |
| Recipient | None |
| Behavior | Whether that direction already held a train of clicks |
| Horizon | 60 to 10 s before the beginning |
| Unit | One beginning. Uncertainty is over whole weeks |
| Expected direction | If calibration holds, a corrected share near the 48% of Blake Escarpment |
| Strongest rival | Another whale of the same group clicking faintly nearby, or false finds of the search |

## What was already seen

All published results of T-3944 at Blake Escarpment, the published tables and verdict of #4510 at Virginia Canyons, and the published tables and verdict of #4565 at `SAV2018-509`. For `HAT2018-501` I read only the list of beginnings in [`begin.csv.gz`](../turn-to-starter/begin.csv.gz), the recorder table, the lean notes, the day kinds, the recording fits, the published direction notes and the archive listing row. I opened no sound of `HAT2018-501`. I did not rebuild the beginning list from the click file before this plan. I did not look at any faint-train share of this recorder.

From the published list: 214 beginnings, 165 recordings, 58 days from 26 November 2018 to 19 October 2019, 30 weeks. The days are 2018-11-26, 2018-12-17, 2018-12-23, 2018-12-25, 2019-01-04, 2019-01-17, 2019-01-19, 2019-01-24, 2019-01-27, 2019-01-29, 2019-03-24, 2019-03-29, 2019-04-05, 2019-04-10, 2019-04-13, 2019-04-28, 2019-05-02, 2019-05-18, 2019-05-19, 2019-05-20, 2019-05-27, 2019-05-28, 2019-05-30, 2019-05-31, 2019-06-01, 2019-06-08, 2019-06-09, 2019-06-10, 2019-06-16, 2019-06-19, 2019-06-22, 2019-06-24, 2019-06-25, 2019-06-27, 2019-06-28, 2019-07-02, 2019-07-11, 2019-07-14, 2019-07-15, 2019-07-16, 2019-07-24, 2019-07-29, 2019-07-30, 2019-07-31, 2019-08-03, 2019-08-06, 2019-08-07, 2019-08-09, 2019-08-10, 2019-08-15, 2019-08-20, 2019-09-15, 2019-09-25, 2019-09-27, 2019-10-02, 2019-10-15, 2019-10-16 and 2019-10-19. Recording names are complete UTC stamps, so every date is certain. A day is the first eight characters of the recording name, not a ten-character cut.

`HAT2018-501` has served other questions in this repository, among them the shared-course screens of the 2018-2019 season, direction forecasts and ship checks. It is new only for this search.

## Which recorder, and why

`HAT2018-501`, Cape Hatteras, AMAR501, 291 m deep in [`recorders.csv`](../whale-minutes/recorders.csv), 16,000 samples a second, four hydrophones. The published tables take the mast as upright: `lean` and `toward` are 0. The echoes gave 2.4 degrees toward −116, and that lean did not pass the rule that writes a lean into the tables ([lean.txt](../whale-minutes/lean.txt)). Passing ships miss that recorder's directions by less than 1.2 degrees in half of the cases ([whale-north.md](../../tools/whale-north.md)).

The older vertical of [#2069](../../theories/failed/start-stop.md) was upside down at this recorder. This search uses the published [T-2986](../../tools/whale-minutes.md#which-way-is-up-some-published-directions-were-wrong) directions, not that older vertical. After the direction correction, half of the followed clicks moved by 10 degrees or more in bearing, and clicks more than 5 degrees below the horizon fell from 53% to 3%.

The published recording table has a median array fit of 86 over the 1,521 recordings that have a fit. The 165 recordings that hold a beginning have a median fit of 95, and the lowest is 70. Recordings with a fit under 70 are already left out of the beginning list, as in T-3944.

**Split.** All beginnings of `HAT2018-501` in the published list are scored once, together. Nothing is fitted here. The programs split the weeks into odd and even halves only because T-3944's programs expect that; both halves are pooled for every vote. Weeks are days since 1 January 1970 divided by 7, rounded down. There are 30 weeks, 58 days and 165 recordings that hold a beginning. The odd half has 104 beginnings in 78 recordings and 28 days. The even half has 110 beginnings in 87 recordings and 30 days. Week 2586, 25 to 31 July 2019, has 25 beginnings. If two weeks tied for the largest, the scorer would drop the earlier week number. July and August 2019 together hold 58 beginnings.

The even half has 87 recordings, so `gate.py pick` can still draw 75 even hosts. Calibration still needs 100 hosts in all. If fewer than 100 hosts can be drawn, calibration fails. The host count of 75 a half is left as T-3944 wrote it.

Ten beginning dates overlap `BLE2018-384`, twenty-one overlap `VAC2018-510`, thirteen overlap `WIL2018-504`, five overlap `CHB2018-507`, five overlap `JAX2018-511` and five overlap `SAV2018-509`. No recording of those deployments is the same file as a recording of this one. A whale could in principle visit more than one site over months. Cape Hatteras in 2017-2018 and 2019-2020 is another deployment at the same place, with no beginning date in common with this list.

## Inputs

- Sound: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI, [doi:10.25921/0ysj-0c90](https://doi.org/10.25921/0ysj-0c90). Folder `adeon/audio/hat/adeon_hat_amar501.1-2-3-4.16/audio/` of the public bucket `noaa-passive-bioacoustic`. The listing of this deployment is checked against the digest `b55fe30894b474a3b5a49acadaf28c080fa2febd25d14ea3f62f637d9a95cfe5` in [`inputs.csv`](../start-stop/inputs.csv) of [S-AEONS](../../SOURCES.md#s-aeons-adeon-and-aeon-starts-and-stops) (4,671 files, 263,034,375,907 bytes). Every downloaded file is checked against the MD5 the archive keeps. Terms: no licence named on the landing pages; NOAA asks for the citation and gives no warranty. No sound is published.
- Single clicks: `HAT2018-501.parquet` from the [release of T-2986](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) by @lemonleks. The SHA-256 is recorded in `inputs.sha256` after download and before any score.
- Programs and tables of T-3944 and T-2986 as listed with SHA-256 below. They are used unchanged. Only the recorder name and the archive folder are set to those of `HAT2018-501`. The SHA-256 values of the repository files, written before this plan was committed:

```
70d77ae82b96c4a3ce877bc2e21935e1f75f8c41b0e5a9806e8e788b4df58aa2  experiments/turn-to-starter/begin.csv.gz
1af1b8c6fe245be138ba1e1a777310bae516ee2fbb4d8483dd8bfa7add008833  experiments/turn-to-starter/begin.py
f38fc13a9d5336419e7305acf2d06158b95eb8173d1123db744a62b260e753c6  experiments/turn-to-starter/tracks.py
04d069ec74a7f6a3cf91cc97b8128305027b440981b10f1ec6c84ef2b60b73ee  experiments/turn-to-starter/train.py
3b1655699d0e70ed6633a92fb42abdb9b351dc8c130ee8838e08beb39fe987c0  experiments/turn-to-starter/gate.py
8b8745cd70c460ebe29ad706d4a63e740c6432b420b024f9972a6800d9d07d75  experiments/turn-to-starter/near.py
b313a8787be4adeb804033a0851917d3d119f20213c3dba9d7eeced4759a3ebf  experiments/turn-to-starter/beside.py
253f3e5a8e1317ef8992a727e56799674143e68c8bbf79f355aa46d3f7e629c6  experiments/turn-to-starter/other.py
377842d3c6252e5dcc2c6c1ef1987e5ffdaa9d1aa19ff47ddad9c9e2e072c39e  experiments/turn-to-starter/second/second.py
bc2de8d87bb4adf47c6b54f55b403a2e3acfb2330f65cc1435bd8195aeb3860b  experiments/turn-to-starter/method.md
30d0c918d6cd6dffd799227a58a152607ea1033bd593fb83d4ecce37b2b011d4  experiments/turn-to-starter/gate.md
5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e  experiments/whale-minutes/recorders.csv
a06a8b7f7a3c68ad45d6e4e6571713f4c48b87deb9bc4da5bab25f77f50bd308  experiments/whale-minutes/moved.csv
9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308  experiments/whale-minutes/days.csv
7393184d155deadd6819f23595e1ca2cd99b030d44419cfade73d387665df153  experiments/whale-minutes/listen.py
a5a2558f169c3b7cc15889d9cb6f416803d758afaa4261df9638314bc71dd2d8  experiments/whale-minutes/lean.txt
0fef9cd4561e12d8aa492e74a53f5a68be614b195b7105654a00ece6f8cc5643  experiments/adeon/lander.py
ec7a51b4fd3970307c26ec5a42bfc424544fe2d5e59eb945dae321bc19c313be  experiments/start-stop/inputs.csv
143c34a9699bf9f39923cdba0e08981bb7628de0ac85a2c9e183311b1f4f4ed2  experiments/start-stop/inputs-recordings.txt.gz
a29d0eaa4fc49b90c1c621f91356dec1d60ce68805e4ae11d18cad6b5200dd09  experiments/silent-neighbour/left-out.csv
f001b674add3552d3e2f875b9bfabf0342b90d69e120cc5fef9d6b0e80d55e2e  tools/whale-north.md
3da8ade87de5003a656405213a8b416393a40a4e71a5b44dde82fb4a8b26f042  tools/whale-minutes.md
ff6e587853413648db771748a6904b1fce375f2ca6413f136bf2a8c783e99d82  experiments/whale-minutes/recordings/HAT2018-501.csv.gz
aede0fa88516a820216e7320afe9b4da544963369005088c8a5f470f5e501df2  experiments/whale-minutes/whales/HAT2018-501.csv.gz
```

**Known faults** ([list](../../tools/known-faults.md), [lean](../whale-minutes/lean.txt), [ships](../../tools/whale-north.md#which-recorders-lean-every-ship-tells-near-or-far), [directions](../../tools/whale-minutes.md#which-way-is-up-some-published-directions-were-wrong)):

- The published tables take the mast of `HAT2018-501` as upright. The echo lean of 2.4 degrees did not pass the rule. This plan uses the published tables.
- The older vertical of #2069 was upside down. The search uses the published T-2986 directions. After that correction, half of the followed clicks moved by 10 degrees or more in bearing.
- Days of kind `other` and recordings with an array fit under 70 are left out, as in T-3944. [`days.csv`](../whale-minutes/days.csv) lists no day of kind `other` for this recorder. Days with an empty `kind` stay in, as T-2986 asks, and the share without them is reported beside the vote. 75 of the 214 beginnings sit on days of empty `kind`.
- [`left-out.csv`](../silent-neighbour/left-out.csv) lists no recording of this recorder.
- [`moved.csv`](../whale-minutes/moved.csv) lists no later change of lean for this recorder.
- Bearings have no compass. This recorder has a north in [`whale-north.md`](../../tools/whale-north.md), at bearing −128.8 ± 0.5. Only differences within this recorder are used, so the search does not apply that north.
- The hourly lander hum of T-3944 was found at `BLE2018-384`. This plan does not add a hum screen. Beginnings after a noise stay in the vote, as in T-3944, and the share without them is reported beside it.
- The tracker loses a faint whale sooner if it clicks slowly, and `loud` is the middle of the detected clicks only. Beginnings already ask for a pace under 1.4 s. The share at 20 dB or more is not a separate vote.

## Method

Every rule below is that of T-3944, taken from its [method in words](../turn-to-starter/method.md), its [gate](../turn-to-starter/gate.md) and its programs, and copied from the Savannah Deep plan of [#4565](../savannah-beginnings/plan.md). Where the text and the programs could be read differently, the programs as hashed above decide. The same reading was used at Virginia Canyons in #4510 and at `SAV2018-509` in #4565.

### Beginnings

The 214 rows of `HAT2018-501` in [`begin.csv.gz`](../turn-to-starter/begin.csv.gz). They were made from the single clicks, without echoes, in recordings with a fit of 70 or more, on days not of kind `other`, and outside `left-out.csv`. A click at second t begins something if t ≥ 60, at most 3 clicks lie within 6 degrees of it in the 60 s before, and 20 or more clicks, itself included, lie within 4 degrees in the 60 s from it on. No beginning already taken may lie less than 60 s earlier and less than 10 degrees away. Those clicks must have 10 or more steady intervals and a pace under 1.4 s. Intervals of 0.12 s or less are dropped; an interval is steady if it and the one before lie between 0.35 and 2 s and differ by less than a fifth of the one before. The pace is the median steady interval. Direction is the mean of those clicks and loudness their median. A listener is a followed whale with an interval under 1.4 s, 5 or more clicks within 10 s of each of t − 60, t and t + 60, and a mean direction within 10 s of t at least 15 degrees away.

### Sound and direction

The piece from 62 s before the beginning to 1 s after it is cut from the recording, with zeros where the recording does not reach. It is band-passed forwards and backwards (fourth-order Butterworth, 2,000 to 7,600 Hz, `SOS` of [`lander.py`](../adeon/lander.py)) and its first second is dropped, so second 1 of the rest is 60 s before the beginning. A table direction is turned to the arms of the recorder with the vertical of that date (`listen.array`). The delay at each hydrophone is −`VERT` · T⁻¹v / 1,500 m/s. For this recorder that vertical is the upright mast of the published T-2986 tables, not the older upside-down vertical of #2069.

### The search

1. Each hydrophone is shifted by its delay in the spectrum of the whole piece. Total is the sum of the four squares, beam a quarter of the square of their sum, both averaged over 20 samples. Rest is (total − beam) / 3, at least 0.
2. The floor is the median of the rest in each full second, sampled every eighth sample; the tail takes the last floor. F = beam / max(rest, floor).
3. Peaks have F above 2.5, are not below the sample before and above the one after. Within 20 ms of the last kept peak only the higher stays. Peaks whose rest is 2.5 floors or more are dropped. Only seconds 1 to 51 count.
4. A peak weighs min(2.2 ln F − 4, 4). Linking two peaks d seconds apart costs the least of ½ (ln(d / (m p)) / 0.2)² + 0.7 (m − 1) for m = 1, 2, 3 if 0.3 p < d ≤ 3.6 p, or 3 for any d > 0.3 p, where p is the pace. The score is the highest sum of weights less costs.
5. Around each click of that train, 64 samples (24 before, 40 after) on each hydrophone are Hann-windowed and transformed at length 128. Between 1,900 and 7,700 Hz the cross-spectra of the hydrophone pairs are summed over clicks, each click divided by its energy in that band. The steered power is computed on a 1 degree grid on the tangent plane out to 16 degrees. The best point gives how many degrees the train is off.

**A find** has a score of 3.6 or more and is off by 5 degrees or less, with the score rounded to two decimals and the degrees to one.

### Calibration with planted trains

`gate.py pick` is run once for the even and once for the odd weeks, with 75 hosts each (seeds 20261227 and 20261228). A donor is a followed whale of the same half with an interval under 1.4 s, 60 or more clicks and a median loudness of 22 dB or more, with 20 or more clicks in each of two consecutive minutes and 22 dB or more in the first. Its direction and pace come from the second minute. A host is one beginning of a recording, and its donor comes from another day and lies 20 degrees or more from every followed whale of the host recording in any minute and from every bunch of 8 clicks within 4 degrees in a minute. Donors are used evenly.

Each donor click is cut from 2 ms before to 8 ms after its time in the filtered sound, with linear ramps of 16 and 32 samples, and added at the same second of the host minute. Power is the sum of the four squares averaged over 8 samples. The host floor is the median over seconds of the median power. For level L the donor clicks are scaled together so that the median peak power is 10^(L/10) floors less 1.12 times the median power of the host. The search uses the donor's direction on the donor's date. Levels are 8.8, 5.8 and 2.8 dB and nothing planted.

If fewer than 100 hosts can be drawn, calibration fails.

**The planted check is read before any share.** After the search, the calibration counts are written and read first. The shares of beginnings are not examined until that planted check is on record. If the check fails, the shares are still written, without a vote.

### Background

For each beginning the same search runs in four more directions at the same height, 12 and 16 degrees to the left and right along the arc. The bearing turns by 2 asin(sin(δ/2) / cos(height)). A direction is skipped if more than 3 clicks of the click file lie within 6 degrees of it in the 60 s before the beginning, or if no such place exists near the zenith. 20 and 30 degrees are reported beside it.

b is the share of finds among all kept 12 and 16 degree directions together. **The corrected share is (F − b) / (1 − b)**, where F is the share of beginnings with a find.

The older correction uses directions turned by 45, 90 … 315 degrees at the same height, at least 15 degrees from the beginning and with at most 3 clicks within 6 degrees in the 60 s before.

### Rhythm

As in `other.py`. The faint train is searched from second 1 to 60.95 and must be a find with 7 or more clicks. The loud train is searched in the piece from 2 s before to 61 s after the beginning (filtered, first second dropped), from 0.01 s before the beginning to 50 s after it, without the find rule, and must have 7 or more clicks and start within 0.5 s. The step is the square root of the product of the median intervals of the last 7 faint and the first 7 loud clicks, where intervals of 0.2 s or less are dropped, the others are divided by the nearest whole number of paces (at least 1), those of more than three paces are dropped and three must remain. The gap x in steps is not read above 4.5. The score is −1 if x ≤ 0.5, +1 if x is less than 0.15 from the nearest whole number, else 0. Another whale is the mean of 40 tries in which the loud train starts earlier by a random part of 5 of its steps. The same whale is the loud train cut at its first table click within 6 degrees at least 20 s after the beginning. The share that is the same whale is (mean score − mean of another whale) / (mean of the same whale − mean of another whale), over beginnings with a find, as in `near.py`.

### Noise

A beginning is after a noise if in 10 or more of the 59 s before it the median power of a second is more than 6 dB above that of the second starting with the beginning, as in `beside.py`.

## Votes

**Intervals.** 95% intervals draw whole weeks with replacement 4,000 times (NumPy `default_rng(0)`) and take the 2.5 and 97.5 percentiles. Beginnings and their background directions are drawn together. Every beginning counts once.

**Calibration.** At least 100 hosts in all, 80% or more of the trains planted at 5.8 dB found, and 10% or fewer found with nothing planted. These are T-3944's lines, kept unchanged. If this fails, the verdict is **search not calibrated here**, and the shares are reported without a vote.

**Vote 1, the corrected share.** Read only if calibration holds.

- **Repeats:** the corrected share is 35% or more and its interval begins at 25% or more.
- **Lower:** the whole interval lies below 35%.
- **Undecided:** otherwise.

35% is about three quarters of the 48% at Blake Escarpment. 25% keeps the lower end well above zero.

**Vote 2, the rougher rule without the sound.** The rule keeps beginnings of 18 dB or louder with `before60` = 0, that is no click within 6 degrees of the first click in the 60 s before. The published list has 22 such beginnings. The floor is 50, as in #4510. Because 22 is already below 50, vote 2 **does not carry over** by the floor, whatever the sound shows. The share among those 22 is still reported, without a vote. Vote 2 would otherwise require a find before fewer than 35% of them, at least 15 points below the share among the other beginnings, and at most 0.6 times that other share. Vote 2 is read only if calibration holds.

**Missing sound.** A file that fails to download or fails its MD5 is tried again. If any beginning still lacks sound, the run stops and nothing is scored.

## Reported without a vote

- The raw share, the older correction with turned directions, and finds within 3 and 8 degrees.
- The rhythm share and the raw share times the rhythm share.
- The corrected share without beginnings after a noise, with and without a listener, on days of kind `sperm` only, with a pace under 1.2 s, without beginnings that have more than 3 clicks within 6 degrees of their mean direction in the 60 s before, and without days of empty `kind`.
- The raw share by loudness: under 14, 14 to 16, 16 to 18, 18 to 22, and 22 dB or more.
- The corrected share in each month, with each week counted once, without the largest week, and without July and August 2019 together.
- Odd and even halves separately.
- The share among the 22 beginnings of the rougher rule.

## What could this study detect?

After this plan is committed, and before any sound of this recorder is opened, [`power.py`](power.py) will build 300 made-up recorders from the published weeks of Blake Escarpment, with the 30 week sizes of `HAT2018-501` (seed 20261229). The output is written to `power.txt`. I will not change a vote because of that count. The study proceeds with the rules above. With 214 beginnings the interval will be wider than at Blake Escarpment, so an undecided vote 1 is a possible honest result even if the share is near 48%.

## Checks

- A second count of every vote from the saved tables, written apart from the scorer.
- T-3944's [second program](../turn-to-starter/second/second.py), with only its recorder name changed, on the first 100 beginnings of each half in the order of the list, or on every beginning of a half that has fewer than 100. Both halves have more than 100 beginnings, so the first 100 of each half are searched. I report how many finds agree.
- The scorer is run on the published tables of `BLE2018-384` to confirm that it reproduces T-3944's numbers.
- The published beginning list is rebuilt from the click file after the plan commit and before scoring. If the count is not 214, scoring stops and the disagreement is reported.
- `JAX2020-495`, `SAV2018-509` and `SAV2019-679` are not rescored.
