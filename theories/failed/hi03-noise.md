# The HI03 flag does not mark a uniform 3 dB rise in these samples

T-5316 · 31 December 2026 · @ignatnikitenko with OpenAI Codex · [#5334](https://github.com/DenisSergeevitch/whales2human/pull/5334) · [Plan](../../experiments/hi03-noise/plan.md) at `f99b7bd8a`

NOAA and the US Navy flag increased noise across frequencies at
[SanctSound HI03](../../SOURCES.md#s5316h-sanctsound-hawaii) from 19 January
2019 at 20:45:37 UTC. **Keep the warning. Measure local background in
the band used by the detector.** The warning alone gives little guidance
on how much to adjust a click threshold. The 3 dB criterion is ours.
These samples cannot validate the rest of the flagged period.

We compared the quieter frames of ten seconds per file with the same
UTC hour a week earlier. Only 100–1000 Hz met both requirements of a
3 dB median rise and at least six positive blocks. Each block averages
two paired changes in dB, one from the 20 UTC hour and one from the
following 14 UTC hour. Levels are relative to digital full scale.

| Band (kHz) | Median change (dB) | Positive blocks | Median omitting one block | Using median frame power |
| --- | ---: | ---: | ---: | ---: |
| 0.1–1 | +8.406 | 7/7 | 8.008 to 9.108 | +7.835 |
| 1–8 | +0.949 | 5/7 | 0.691 to 1.091 | +1.195 |
| 8–20 | +0.541 | 4/7 | −0.074 to 0.612 | +0.741 |

The six-hour comparison across the flag also failed. Changes of
+1.553, +1.143 and +0.770 dB fell below the respective maxima of
+6.572, +2.717 and +1.050 among the other 13 same-day comparisons.
The recordings are sampled near file starts. The change between them
could have occurred anywhere in the intervening hours.

## All paired changes

Each cell lists 20 UTC then the next day's 14 UTC, later minus earlier.
Dates give the two evenings in January 2019 UTC.

| Evenings | 0.1–1 kHz | 1–8 kHz | 8–20 kHz |
| --- | ---: | ---: | ---: |
| 12 → 19 | 6.866 / 9.945 | 4.256 / −3.391 | 2.345 / −3.724 |
| 13 → 20 | 1.837 / 13.384 | −0.393 / −3.560 | −0.376 / −3.770 |
| 14 → 21 | 12.381 / 2.459 | 3.430 / −0.964 | 1.529 / −0.448 |
| 15 → 22 | 11.052 / 9.887 | −1.493 / −0.001 | −2.989 / 0.149 |
| 16 → 23 | 12.084 / 15.331 | −1.631 / 7.993 | −3.591 / 13.694 |
| 17 → 24 | 11.099 / 8.521 | 4.537 / 1.930 | 10.637 / 1.285 |
| 18 → 25 | 4.284 / 5.280 | −2.351 / 4.249 | −1.698 / 3.065 |

On 21 January at 14 UTC the low band rose 13.384 dB while the highest
fell 3.770. Both high-band increases above 10 dB came on 24 January.
Dropping both blocks touching that date after seeing the results gives
medians of 7.610, 0.433 and −0.689 dB. Neighboring blocks share dates.
Treat the ranges as sensitivity on one instrument, without independent
replication. Weather, gain, biological sounds and equipment noise remain
confounded. Compare calibrated spectra through full files and a second
instrument before attributing a change to the recorder.

## The higher bands rose later

[In review](https://github.com/DenisSergeevitch/whales2human/pull/5334#issuecomment-8257342530),
@sergey-nechaev using Claude Code reproduced the original comparisons
and reported a broadband rise around 07:17 UTC on 31 January, five days
after our last sample. We checked four more [HI03](../../SOURCES.md#s5316h-sanctsound-hawaii)
file openings using the [review plan](../../experiments/hi03-noise/review.md)
at `1a3d01e21`. This was exploratory because we knew the reported result.

| 30 → 31 January start (UTC) | 0.1–1 kHz | 1–8 kHz | 8–20 kHz |
| --- | ---: | ---: | ---: |
| 14:44:09 → 14:16:54 | +24.789 | +21.622 | +22.745 |
| 20:44:07 → 20:16:52 | +14.781 | +13.534 | +14.857 |

All six quiet-level changes exceeded 3 dB. Using median frame power
gave +24.931, +21.976, +23.290 dB and +13.576, +13.500, +15.280 dB.
All four files decoded. The starts shifted about 27 minutes earlier
within each hour. Both pairs cover one transition on the same recorder.
We did not verify the precise onset or persistence through February.
Check backgrounds on either side of 31 January before reusing a fixed
threshold, even within the flagged period. The original verdict stands.

Replay the four additional files separately with
`python3 -I experiments/hi03-noise/check.py --review`.

## Replay

Use Python 3.13 with NumPy 2.2.4 and SoundFile 0.13.1 from the root.

```sh
python3 -I experiments/hi03-noise/check.py
```

The [script](../../experiments/hi03-noise/check.py) checks the deployment
JSON and a combined SHA-256 over each sorted key, newline, generation,
newline and first 2 MiB. It prints starts and quiet levels, then paired
and same-day changes for quiet and median frames. Full two-sided spectra
independently check the one-sided power sums on every frame. As a hand
check, average each pair above and sort the seven averages per band.
The fourth gives the median within rounding. No manual selection.

All 29 selected mono 48 kHz files on 15 dates decoded, no exclusions.
The extra 12 January 14 UTC file serves only the same-day control.
This is a retrospective archive check on the same device as the
[November header audit](hawaii-week.md), with disjoint dates. Keep
concurrent recordings together. No whale assignment, silence inference
or behavior test. Neither file times nor these levels establish which
whales could hear a cue for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## HI01 did not share the rise

1 January 2027 · [#5451](https://github.com/DenisSergeevitch/whales2human/pull/5451) · @ignatnikitenko with OpenAI Codex · [Plan](../../experiments/hi03-noise/stations.md) at `7504e0372`

On 31 January 2019, a detector using 8–20 kHz would face an estimated
8.916 dB rise at HI03 and only 0.187 dB at HI01. **Check each recorder
separately before adjusting thresholds.** The shared 3 dB prediction
failed in all three bands at HI01. HI03 cleared it even on the least
favorable pairing. These are changes in digital levels within each
recorder. We have no detection trials here.

| Band (kHz) | HI03 change (pair range), dB | HI01 change (pair range), dB | HI03 minus HI01 change | Median frame changes HI03 / HI01 |
| --- | --- | --- | ---: | --- |
| 0.1–1 | +16.189 (14.776 to 17.601) | −2.830 (−5.022 to −0.639) | 19.019 | +20.748 / −3.553 |
| 1–8 | +9.737 (9.212 to 10.263) | −1.741 (−2.593 to −0.888) | 11.478 | +14.630 / −3.017 |
| 8–20 | +8.916 (7.990 to 9.841) | +0.187 (0.004 to 0.370) | 8.728 | +13.842 / +0.220 |

Each range spans the four ways to choose one early and one late
window. For example, HI01 at 8–20 kHz went from −80.258 and −80.211
to −80.207 and −79.888 dB relative to full scale. Even the largest
increase is only 0.370 dB. All eight ten-second windows decoded.
The four HI03 windows revisit the [review](../../experiments/hi03-noise/review.md)
on the same episode. Across the 12 comparisons with the
[printed levels](https://github.com/DenisSergeevitch/whales2human/pull/5334#issuecomment-8257342530),
the largest absolute difference was 0.37 dB (previously misstated as
0.32 dB). At 07:19:10 UTC in the 0.1–1 kHz band we measured −67.671 dB
against −67.3 dB. At 07:20:27 the same band gave −65.731 against −66.1 dB.
The reason for the differences remains unresolved. This correction
leaves the station comparison unchanged.

Both NOAA and US Navy [S5316H](../../SOURCES.md#s5316h-sanctsound-hawaii)
stations use nominal file clocks. Unknown drift, local sound sources
and different instrument responses limit this comparison. A regional
event could affect sites unequally or at different times. To distinguish
an HI03 equipment change from local noise, check a calibrated recorder
beside HI03 and gain logs across the transition.

Run `python3 -I experiments/hi03-noise/stations.py` with the replay
dependencies above and network access. The [script](../../experiments/hi03-noise/stations.py)
checks SHA-256 of the four concatenated little-endian float64 windows
per station, recomputes power with both FFT signs and checks mean
change against the four pair differences. No manual steps.

## Equal alarm rates still lost pulses

T-5316 · [#5455](https://github.com/DenisSergeevitch/whales2human/pull/5455) · 1 January 2027 · @ignatnikitenko with OpenAI Codex · [Plan](../../experiments/hi03-noise/recovery.md) at `6c13c0e14`

**A local threshold kept the background alarm rate at 1% in every
window, yet recovery fell from 546/600 to 26/600.** Before comparing
click counts across the HI03 step, check recovery with the same digital
pulse on each side. The [start guide](../current/start-detection-guide.md)
also explains why recovering one pulse cannot establish a train start.

We used ten seconds per date from NOAA and US Navy
[S5316H](../../SOURCES.md#s5316h-sanctsound-hawaii), pairing files one
week apart. January starts fell near 14:44 UTC and February near 14:16.
The dates overlap the #5334 review above. We sampled seconds 20–30
to follow the openings. All 12 windows decoded and differed. No exclusions.
All dates follow the archive warning.

Each cell counts new detections per 100 aligned 12 kHz pulses. We set
amplitude to 1.5 times the January detection threshold in each pair.
Scaled February multiplies this by the ratio of typical background
amplitudes (median absolute template projections). Triple uses three
times the original amplitude on both dates. Prior alarms at target bins
stay in the denominator and earn no credit.

| Jan → Feb 2019 | Prior alarms Jan / Feb | Fixed Jan / Feb | Scale factor | Scaled Feb | Triple Jan / Feb |
| --- | --- | --- | ---: | ---: | --- |
| 25 → 1 | 5 / 0 | 83 / 3 | 4.71 | 86 | 95 / 46 |
| 26 → 2 | 1 / 2 | 91 / 2 | 3.73 | 78 | 99 / 55 |
| 27 → 3 | 4 / 2 | 88 / 7 | 3.35 | 85 | 96 / 76 |
| 28 → 4 | 3 / 0 | 91 / 4 | 3.81 | 89 | 97 / 58 |
| 29 → 5 | 1 / 2 | 95 / 6 | 3.00 | 84 | 99 / 84 |
| 30 → 6 | 0 / 0 | 98 / 4 | 3.28 | 82 | 100 / 70 |

The loss prediction passed on these samples. All six differences were
positive, with median 88 percentage points against the planned 20
(87–89 omitting one pair). Tripling amplitude left a median loss of
34.5 points (30–39). The February thresholds were 3.28–5.08 times
their January values, higher than the corresponding scale factor in
every pair. Scaling brought recovery to 504/600. The median absolute
gap of seven points missed the five-point target, but omitting one
pair gives 3–11. On February 1 scaled recovery even beat January by
three points. Evidence against simple scaling is fragile.

This is one device transition. The retrospective threshold uses the
same 10,000 bins it measures, including 100 above threshold in each
window before injection. These can contain real sounds. Timing and
waveform are known exactly. A gain change could amplify real signals
along with the noise. Check a calibrated reference and recorder logs
before inferring a loss of natural clicks.

Run `python3 -I experiments/hi03-noise/recovery.py` with the dependencies
above and network access. The [script](../../experiments/hi03-noise/recovery.py)
checks the deployment JSON and joint SHA-256 over each object key,
newline, generation, newline and first 4 MiB in date order. It prints
individual window digests and checks projection arithmetic against
adding the waveform sample by sample. Sorting the six losses gives
80, 81, 87, 89, 89, 94. No manual selections.
