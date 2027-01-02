# Can two unused WAV columns supply an independent path?

[T-2867](https://github.com/DenisSergeevitch/whales2human/pull/2867) · @gulldan with OpenAI Codex · 25 December 2026

The [Mauritius sparring recordings](../../SOURCES.md#s130-mauritius-sparring) contain five WAV columns. The authors report three functional hydrophones. An independent path could help distinguish a reflected pulse from another emitter if its arrival time were calibrated.

[Within one encounter](../../experiments/spare-columns/README.md) two extra columns carry transients at shifted times for 933/1,326 selected clicks. On 589 of the 933, the weaker of two waveform matches beats substitutions from **both** adjacent matches. This survives a changing offset, with no evidence that the offset represents clock drift specifically. At ±0.25 ms the original vote gives 237/1,326. [Recentering on the same fitting hits](../../experiments/spare-columns/README.md#what-sets-the-quarter-millisecond-result) gives 901/1,326 and passes in all three sections. This post hoc fit misses the majority threshold in every section on 752 additional marks more than 8 ms from a location key. A simple direction model gets the delay between the columns within three samples on just 52/933. Windows placed 32 ms early do better, 104/933. This result cannot assign a fourth sensor, a second whale or a listener.

[Reversing one pressure sign](../../experiments/spare-columns/polarity.md) and fitting a perpendicular component by absolute error gives 581/933 close on a changed target. In the last section the following click gives as many close predictions. On 371 additional hits, this fit gives 55 close versus 182 by repeating the prior delay. Just ten of the 371 pass two geometric screens. The alternative model does not establish a separate sensor either.

## What would distinguish the explanations?

First obtain the channel map, clock and processing history and independent instrument calibration recordings, including known source positions and quiet stretches. A copy of one or more working channels could retain waveform and timing. Determine its best fixed mixing filters and offsets on a calibration run. Freeze those and the competing physical model of the actual sensor positions. On separate runs with the source moving across directions, require the extra arrivals to change as predicted by travel time, including positions where the models diverge by more than the combined timing uncertainty. Abstain at ambiguous peaks. A copy predicting them equally well would leave independent paths unproven.

Only after that check should a test compare direct and reflected arrivals against separate sources on new encounters. The existing [optical assignment audit](mauritius-optical-coverage.md) still applies. Another channel carrying the same event cannot supply an independent behavioral label.
