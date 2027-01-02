# Additional replay chosen after May failed, before scoring March

On 1 January 2027 after seeing May, use the [same rule](PLAN.md)
on a third previously studied date, 2 March 2015. No revision of May.
Fit pooled May on all eligible rows per endpoint. Measure March only
where both channels pass, then evaluate separately on channel 0 and 1.
Compare full against four and controls on switch log loss, require lower
on both channels for a descriptive improvement. Also show delay and rhythm
among switches. No tuning. A positive result cannot rescue the May test.

Use [T-748](../../theories/current/caller-audio.md) sequence map
(audio_ipi.sequence_map) and the 220 stereo-caller-label.sha256 pins.
[WhAM S07](../../SOURCES.md#s07-wham-clips) 1204–1422, sorted by
REC first appearance, numeric Whale and line in the first 218 rows of
[S19A](../../SOURCES.md#s19a-retagged-deployment). Skip the one extra
clip by length (Duration plus one second, tolerance two samples).
Use 0.5 seconds plus cumulative ICI for audio, TsTo plus cumulative ICI
for ordering and delay. Keep adjacent starts on this tag within the same
nonempty Bout. Drop endpoints and history with missing binary Focal or
Whale, listed in s19a-rows/rows.csv or either side of a S19A pair in
tools/shared-clicks.csv or tools/coda-pairs.csv. Never bridge exclusions.
Use earlier completed rows in that bout for history. Keep original Focal
roles. This is a different recorder and one encounter with dependent views.
No inference of listener, independence from S01, or validated identity.
