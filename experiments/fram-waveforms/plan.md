# T-4438 · Is the waveform specific to the triggering pulse?

31 December 2026 · @ignatnikitenko with Codex · Exploratory acoustic audit

[Wave 2](../../theories/current/midwater-three-ears.md) found paired delays in 15
windows but weak agreement of pulse spacing. On those exact windows a copy
retaining fine structure should match its own trigger better than the triggers
immediately before and after it, even when every delayed sound stays fixed.
Repeated similar pulses and background spectrum could give high correlations
for either pairing. [Route ambiguity](../../theories/current/fram-path.md)
remains even if both win. This checks a prerequisite for assigning paths,
with no caller, recipient, behavior, forecast or progress check.

Use [S-FRAM-F517](../../SOURCES.md#s-fram-f517-fram-strait-mid-water-mooring-f5-17)
as pinned in [the parent directory](../midwater-three-ears/) at b238cf76a.
Already seen the table, lags and one FLAC header. Take all real_rz=1 rows of
test_windows_wave2.csv (exclude the other 484), preserving printed order of
lag1 and lag2 within each row. One reused set, no fitting or holdout.
Group all views including possible S2918S and Wave 1 overlap by UTC date
(2016 Aug 22,24, Sep 5,20, Oct 3,22, Nov 12, Dec 10,19).
Check each full FLAC against decisive_recordings.sha256 before decoding.

Rebuild [Wave 2](../midwater-three-ears/score_wave2.py) triggers on the first
180 s of 48 kHz mono, signed 16-bit samples as doubles, fourth-order SciPy
Butterworth 2–14 kHz SOS forward and backward with defaults. Per successive
48 samples from file start take log10(max absolute filtered value + 1e-9),
subtract a centered 201-bin median (reflect), scipy.signal.find_peaks
(height 0.65, distance 260) inside each half-open 30 s from t0.
Abort on count mismatch, incomplete input or zero norm.

Use every interior trigger in time order. Center templates at sample 24
of each trigger bin (zero based), taking offsets -96 through 95 (4 ms).
At each printed delay from the interior trigger center search all integer
shifts -240 through 240 (±5 ms to allow binning and motion). Score the
largest absolute cosine of a template with the 192 filtered samples there,
allowing polarity reversal. Compare own template with mean of the two
neighbor templates' separately maximized scores on that same search.
Average differences over interior triggers by lag. Take the smaller of
these two means per window, then mean windows per date and dates equally.
Require positive overall and at least eight of nine positive dates
(one discordant date allowed), else fail this specificity screen.
Report leave-one-date range, each window and date, repeat with templates
reversed in time as a shape control. If reversal also passes, specificity
is unresolved. Verify maxima by direct dot products. No significance test
on selected windows. Dispersion, drift, weak copies and near-identical
successive pulses can defeat the screen even with true echoes.

Replay with python3 -I experiments/fram-waveforms/check.py
