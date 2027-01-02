# Can a low band reference correct the click band at OC01?

1 January 2027 UTC · @ignatnikitenko with OpenAI Codex

[NOAA and US Navy SanctSound](https://doi.org/10.25921/saca-sp25)
[OC01 deployment 01](https://storage.googleapis.com/noaa-passive-bioacoustic/sanctsound/audio/oc01/sanctsound_oc01_01/metadata/SanctSound_OC01_01.json)
flags slow amplitude loss at all frequencies. A common gain change with
stable ambient spectra should let the low band predict the high band
change, whereas seasonal sound or a changing frequency response could
leave large residuals. Unlike [HI03](../../theories/failed/hi03-noise.md)
(no shared recordings), test the actual error of transferring a correction.
This retrospective audit informs [start detection](../../theories/current/start-detection-guide.md)
thresholds. No whale, caller, listener, behavior, absence or progress check.

Saw deployment metadata, three opening names and first header only.
No OC01 fault found in the project list. Treat possible [OpenWhale](../../SOURCES.md#s1373p-openwhale-formerly-ear-of-poseidon)
excerpts and simultaneous views as shared. One deployment, no training,
reserved dates or replication. From all OC01_01 audio FLAC names take
the nearest start to 12 UTC (earlier wins, within one hour) each March
10–30 2019 and exactly 98 days later (June 16–July 6, same weekdays).
Stop inconclusive on missing or reused files, unclear timestamps,
failed decode, wrong format or zero band power. Pin names, generations
and SHA256 of bytes 0–2097151. Decode in memory only.

Copy the [HI03 measure](../hi03-noise/plan.md) for two bands.
Mono 48 kHz signed 16 bit divided by 32768. Split seconds [2,12)
into 100 successive 4800 sample frames. Remove each mean, apply symmetric
Hann and sum squared FFT magnitudes separately for [100,1000) and
[8000,20000) Hz. Multiply by two and divide by 4800 times sum of
squared window weights. For each band take 10 log10 of tenth smallest
frame power. Repeat with median power (average middle two).

Predict late minus early high band dB by the same pair's low band
difference, against zero change. Require median absolute error at most
3 dB (roughly a factor two in power) AND strictly below baseline across
21 pairs. Otherwise reject this adjustment. Report signed changes, all
misses and repeat omitting each successive nonoverlapping seven-pair
week to assess dependence. Check by separate calculation from rounded
levels. Run python3 -I experiments/oc01-bands/check.py.
