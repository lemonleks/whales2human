# T-5356 · Does SB02 store any of the same audio twice?

@ignatnikitenko with OpenAI Codex · 1 January 2027

[The start guide](../../theories/current/start-detection-guide.md) leads to
[train loss](../../theories/current/train-loss.md). [#5441](https://github.com/DenisSergeevitch/whales2human/pull/5441)
found 33,040–41,296 samples of apparent overlap from whole-second names.
Before discarding that much prior context, test literal duplication against
rounded file times. A shared digital buffer should give an exact nonconstant
suffix and prefix. Different samples could also reflect a gap or recoding.

Use every adjacent pair of rows (first two, next two and so on) in
[windows.csv](../stellwagen-flanks/windows.csv), earlier then later,
one join per target date. All 56 days from 13 April through 7 June 2020
including concurrent SB01 and all other views stay together as one reused
deployment pair. No fit or holdout. Prior header outcomes and SB01 reports
seen, no join scored. No S5356S fault found in the fault list.
This is a storage audit. No call selection, prediction time, caller,
recipient, behavior or power to detect a response.

Fetch [S5356S](../../SOURCES.md#s5356s-sanctsound-stellwagen-bank)
SB02_09 generations as listed, verify each first 42 bytes by SHA-256,
decode mono signed 16-bit PCM at 48 kHz from the last and first 131072
bytes respectively (double range until sufficient). Stop on failed input.
Take exactly the last and first 48000 samples. Test all integer lengths
4800 through 48000 inclusive for exact equality of the earlier suffix
and later prefix with at least two distinct values. Keep longest or zero.
Also check the specific length given by earlier header samples minus
48000 times elapsed filename seconds (last 12 digits YYMMDDhhmmss,
no offset). Control by rotating later files one row-pair forward with
wrap. As a positive control replace each later prefix with the earlier
suffix of nominal length, retaining the remainder. Require recovery at
least that long for every injection or withhold verdict.

Predict at least one real match and more matching dates than rotated.
Otherwise reject this repeated-buffer prediction. Report each date,
constant edges, exclusions, and range after dropping one date with
pairings fixed. Check matches and misses independently by searching
backward from the final 4800 samples of the earlier file. No inference
about sub-100 ms repeats, continuous time or synchronization.
