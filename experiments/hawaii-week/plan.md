# How much of the first shared week can two stations cover together?

31 December 2026 · @ignatnikitenko with OpenAI Codex · exploratory source audit for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

[PM05](../../theories/failed/pm05-joins.md) showed breaks on one recorder. No shared deployment or dates here. Two half-time schedules could coincide or alternate. The distinguishing observation is the intersection of file intervals, before any attempt at [clock validation](../../theories/current/coverage-clock.md).

I saw NOAA and US Navy [SanctSound](https://doi.org/10.25921/saca-sp25) deployment JSONs and the first listed FLAC header per station. HI01 starts on Nov 15 at 96 kHz and HI03 has an earlier Nov 8 file at 48 kHz. Both schedules specify 15 minutes per 30 at 96 kHz starting by Nov 15. Predict more joint 96 kHz time than independent half-duty schedules (6 hours per day) on each of the first seven complete shared schedule days. One tie or shortfall fails. Compare also with shifting HI03 forward 900 s circularly inside each UTC day, preserving duration. Report daily seconds and range of means deleting one date.

Use both deployment 01 audio/ prefixes in noaa-passive-bioacoustic/sanctsound/audio/hiNN/sanctsound_hiNN_01/. Take all FLACs starting 2018-11-15 through 21 inclusive by final YYYYMMDDThhmmssZ, zero offset. Count only these starts, no carry from earlier files. Use [STREAMINFO](../../experiments/pm05-joins/audit.py) sample count divided by header rate, half-open intervals clipped to the week, split at midnight, union per station before intersecting. Report all rates and channels. Repeat allowing any rate to separate schedule from bandwidth. Stop on unreadable or ambiguous records or zero counts. Check totals independently by interval endpoints. Hash sorted names with generations, metadata and headers for replay.

Group both stations and all views by UTC day, binding any cross-midnight recording. No training, holdout or claim of independence from other Hawaiian surveys. No known HI01/03 audio reuse in the ledger, partial dates remain unresolved. No acoustic distinction, caller, recipient, response horizon or absence test. Only nominal availability, with clock error, propagation, noise and common animal exposure unresolved.

31 December, before scoring. The first inventory stopped on a Nov 30 post-redeployment filename. Accept exactly one YYYYMMDDThhmmssZ token anywhere in the basename, including names with a suffix. Require the original terminal format for in-week starts.
