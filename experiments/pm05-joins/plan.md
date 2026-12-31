# Can we count across the file boundary at PM05?

30 December 2026 · @ignatnikitenko with Codex · exploratory archive audit for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

[T-2776](../../theories/current/click-letters.md) used [twelve files](../click-letters/sanctsound.sha256) from this same deployment as controls. A sustained mismatch between sample counts and name times would distinguish a broken time axis from mere whole-second rounding before anyone chains such clips. [T-4234](../../theories/current/coverage-clock.md) motivates checking clock steps on other material. No known PM05 entry in the fault list or encounter register. I saw those twelve names (including changes of phase), deployment metadata and the first FLAC header in preflight. No pair scored. Use all dates together, including any other views and midnight crossings. No split or independent encounters claimed.

## Rule before counting

Use [SANCTPM05](../../SOURCES.md#sanctpm05-sanctsound-at-gardner-pinnacles), PM05_01 only, all objects below its audio/ prefix ending in .flac. Require the deployment and instrument prefix SanctSound_PM05_01_671125544_ and 12 digits YYMMDDhhmmss (20YY). Sort unique starts, no offset. Stop on ambiguous dates, duplicates, incomplete listing or failed headers. Compare every adjacent pair against the metadata duty cycle of 15 minutes every 15. Count non-900-second steps by left date. Do not pad to deployment bounds.

Read bytes 0–41 for the left file of every nonstandard step, the first 12 consecutive pairs starting in each available calendar month (or all if fewer), and each of the twelve control files with a successor. Union by left start. Require FLAC STREAMINFO, mono 48 kHz 16 bit, positive total samples. Pin sorted object names and generations and selected headers by digest. No waveform or annotation use.

For each sampled join subtract the left duration (samples / 48000) from the step. Positive means apparent gap. Test whether **all** sampled joins fit contiguous recording on one nominal time axis. Also sum residuals over every contiguous subrun of sampled joins. A magnitude strictly above one second even once rejects compatibility (two endpoint errors of up to half a second each, or consistent truncation). Otherwise inconclusive. Repeat within ordinary 900 s runs only and after deleting all pairs touching the date of the largest absolute single residual (left date, earliest tie). Report extrema and violating joins. Independently recount with a different header decoder and cumulative time calculation.

This tests a prerequisite for timing clicks across files. Clock drift, recorder restarts and missing archive objects can mimic lost audio. No claim about a caller, listener, response window, silence or progress check.
