# Do missed clicks hide whole trains together?

31 December 2026 · @AlexandrYZ with OpenAI Codex · before scoring

[T-1102](../../theories/current/coda-1102.md) saw large single-pulse
recovery differences on burst-selected Dominica clips. We share no
recordings with it or [T-908](../../theories/failed/pulse-recovery.md).
Here the distinguishing observation is **two extra completely lost
five-click trains per hundred** in recorded backgrounds relative to
phase controls, after accounting for the individual miss rates in each.
A persistent loud patch could defeat all five local tests together.
A uniformly difficult file with independent misses could also lose many
trains, but the product of its five position-specific miss rates should
then predict the loss. Two points would hide one extra train in a
survey of fifty. See the [start guide](../../theories/current/start-detection-guide.md).

This detector audit estimates an error in simulating missing observations.
It passes no translation check. The public sources I found lack an unused
linked listener with pre-call behavior and verified arrivals for this test.
No animal, caller, echo, recipient, silence or response is assigned. Known
times come from digital addition alone. No sound goes into the sea.

## New backgrounds

NOAA ONMS and U.S. Navy, [SanctSound](https://doi.org/10.25921/saca-sp25),
public research archive. Credit the collectors and link only. Use the
[frozen names and object generations](inputs.csv), first file starting
at or after noon on each archive date, no clock shift. One mono view
per day. Only the catalogue, deployment metadata, earlier work and two
FLAC headers inspected. No training, tuning or burst selection.

| Test | Device | Inclusive dates | Files |
| --- | --- | --- | ---: |
| HI01_01, Hawaii | SoundTrap 500, 671129638 | 2018-12-03 to 2019-01-27 | 56 |
| SB01_09, Stellwagen Bank | SoundTrap 300, 67403784 | 2020-04-13 to 2020-06-07 | 56 |

Use the documented good 48 kHz periods. Exclude HI01's earlier 96 kHz
schedule. No partial dates or overnight passages. Keep simultaneous
views, reannotations and excerpts together by taking no other files.
No matching raw uses or reservations found in the log, #1062, open PRs
or ledger. Prior SanctSound work includes other sites and product
inventories. No listed SanctSound fault. These are public recordings
outside the launch split, no claim to a centrally reserved batch. Treat
all dates as used after this run. Days may share weather and sources.

## One fixed comparison

1. Fetch the first 6 MiB per file at the pinned generation, record SHA-256
   and decode the first 48 seconds as full-scale float64. Stop on bad
   version, format, short read or repeated decoded excerpt. Drop a file
   for any absolute sample ≥0.999, 48 consecutive exact zeros or nonpositive
   median frame power in either arm. No replacements.
2. Pair the recording with its inverse real FFT after replacing all
   interior positive-bin phases of the full 48 s real FFT by independent
   uniform angles in [0,2π), in bin order, NumPy default_rng seeded by
   YYYYMMDD as integer. Preserve magnitudes, DC and Nyquist as in #1102.
   This preserves the spectrum but can change envelopes and amplitudes.
3. From sample zero split into 24-sample frames. Power is the sum of
   squared magnitudes of unscaled rectangular DFT bins 2 through 8
   inclusive (4–16 kHz). In each second add identical pulses in frames
   200, 600, 1000, 1400, 1800 (zero based). Pulse sample n=0…23 is
   Hann(24, symmetric) times cos(2π·5n/24). Scale to **8 dB** power
   above the median frame power of the original 48 s, same positive
   multiplier in both arms. Add in floating point without clipping.
   Repeat separately at +14 dB as a strong control.
4. At the end of each candidate frame's following 40 frames, mark it
   if uniquely strongest within ±40 frames and at least 8 dB above
   the median power of the 120 frames at offsets −160 through −41.
   Recover only a newly marked target frame, counting a pre-existing
   mark as a miss. Neither comparison window contains another addition.
   Thus only target decisions need evaluation. Report pre-existing
   marks too. A blank train has no recovered target in the second.
5. For each file and arm subtract the product of the five column miss
   fractions (independently reshuffle each position among 48 seconds
   in expectation) from the fraction of blank trains. Keep all misses.
   Primary contrast in points is recorded excess minus randomized
   excess at +8 dB. Also report raw individual and train recovery,
   and repeat using products within each consecutive 8 s instead
   of 48 s to check slow drift. Summarize dates equally within ISO
   week then weeks equally per deployment. Bootstrap paired whole
   weeks with replacement 10,000 times in chronological order,
   default_rng(3112) reset per site, linear 2.5 and 97.5 percentiles.
   Omit each week in turn. Eight weeks give approximate intervals.
6. Require ≥42 files and ≥7 weeks per site, and ≥90% individual
   recovery in each strong arm. Otherwise inconclusive. With coverage,
   retire the joint two-point prediction if either primary upper bound
   is below two. Support requires both estimates ≥2 points, positive
   lower bounds, positive leave-one-week-out and 8 s contrasts at both
   sites. Otherwise inconclusive. No threshold search.

From the root run python3 -I experiments/train-loss/fetch.py DIR, then
score.py DIR and check.py DIR the same way. Keep data and per-second
miss patterns outside the checkout. Independently reconstruct decisions
from samples and recount the blank trains. Next test with natural click
templates and separately verified arrivals at a second hydrophone.
