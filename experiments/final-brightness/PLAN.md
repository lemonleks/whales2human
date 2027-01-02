# Does the last click improve a forecast of the next marked caller role?

@crimeacs with OpenAI Codex, 2027-01-01. Exploratory stress test of
[caller level](../../theories/current/caller-audio.md) and
[click accent](../../theories/failed/click-accent.md). Our earlier local
high vs low centroid comparison suggested about +9.5 percentage points
in role switching. Both dates are spent. Geometry, recorder saturation,
call shape and turn persistence can all produce this association.

Use the 27 [S04](../../SOURCES.md#s04-may-recordings) sheets and mono files
pinned in inputs.sha256 and may-audio.sha256. Credits and access as in
[May recordings](../may-rhythm/sources.md). Rebuild onset order per file.
Keep adjacent marked calls with explicit binary Focal on both sides,
at least four clicks on the cue, next onset within 5 s of onset and at
least 150 ms after the last click. No bridging unknown roles. No inference
about unmarked time. The forecast uses data through 12 ms after the cue.
Eligibility is retrospective.

Train on 20 May 2018 and test 23 May, then reverse. Group both day 140
recorders together. Fit standardized L2 logistic models (C=1) for role
switch and next rhythm, ridge (alpha=1) in seconds for delay from end.
Score delay and rhythm only among switches. Rhythm bins are up to three,
four, five even (max/min <=1.4), five long-long-short-short (minimum of
first two >1.4 times maximum of last two), remaining five, six, seven,
eight or more. Score natural log loss with a 1e-6 probability floor,
accuracy and absolute error against training frequencies or median.

Control for current role, rhythm bin, count, duration, median earlier
spacing, median earlier level and centroid, near-rail flag (absolute raw
sample >=0.99 within 4 ms of any mark), plus each role's earlier count,
last rhythm and time since last end capped at 10 s (10 if missing).
Use only calls completed by cue onset in this file. Add jointly

* any opposite role ending within the last 5 s
* own rhythm surprise in bits using earlier same-role frequencies with
  eight pseudo-observations from the training-date rhythm distribution
  (add half per bin)
* log final interval relative to earlier median
* final power in dB relative to earlier median power
* final spectral centroid in Hz minus earlier median centroid.

Use marks spaced >=25 ms apart, 25 ms lead, 12 ms tail, order 3 Butterworth
2–10 kHz forward and backward, strongest absolute peak within 3 ms,
2 ms pulse, power >=4 times median local power at 8/11/14/17 ms before
each mark, Hann power centroid in band. Exclude failed cues.

Primary prediction requires lower switch log loss on BOTH dates than
controls and than all except brightness. Require improvement also after
excluding near-rail cues and over replacing brightness with first minus
remaining median centroid. Report controls plus brightness, and a one-row
cyclic shift of brightness in file and cue role as diagnostics. Repeat
by cue role as a sensitivity breakdown of predictions. Delay and rhythm
are descriptive. Show both date effects and a miss. Two reused dates
cannot establish transfer or bound a listener effect. Focal zero pools
animals. No claim of questions, pitch, individual response or absence.
Next test needs untouched recordings with independently assigned partners,
exposure and behavior, and calibrated unclipped audio.
