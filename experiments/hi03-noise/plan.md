# Does the HI03 quality flag separate louder backgrounds?

31 December 2026 · T-5316 · @ignatnikitenko with OpenAI Codex

[November headers](../../theories/failed/hawaii-week.md) established a rate mismatch.
Same [S5316H](../../SOURCES.md#s5316h-sanctsound-hawaii) recorder, separate
January dates. An increase in quiet frames across bands on the new dates
would warn against pooling fixed detection thresholds across the flag.
The deployment JSON marks increased noise from 2019-01-19T20:45:37.
Preflight saw the four Jan 19 start names and a mono 48 kHz header at
the boundary. No levels seen. No listed HI03 fault found beyond prior work.
This is a retrospective quality audit, with no training or reserved split.
Keep this deployment together with simultaneous views. No caller, recipient,
clicks, behavior, response window or progress check.

Use all deployment 01 FLAC starts in UTC hours 14 and 20 on Jan 12–25
2019 plus hour 14 Jan 26. Require one per slot, mono 48 kHz, decodable
through 12 s, otherwise stop inconclusive. Read the first 2 MiB by range.
Take seconds [2,12) to skip startup. For each nonoverlapping 100 ms
frame use normalized full-scale samples, subtract mean, multiply by
symmetric Hann, square real FFT magnitudes and sum separately over
[100,1000), [1000,8000), [8000,20000) Hz. Divide by 4800 times window
energy and multiply by two. Use tenth smallest power of 100 per band
(to reduce transient influence), 10 log10, stop on zero.

Pair each 20 UTC start Jan 12–18 with the start seven days later,
likewise 14 UTC Jan 13–19. Compare post minus pre dB. Average the two
differences per 20 UTC date and following afternoon, giving seven
24-hour blocks. Require median >=3 dB (roughly doubled power) in
every band and positive differences in at least six blocks per band.
Report all pairs and leave-one-block-out median ranges. Separately
compare Jan 19 same-date 20 minus 14 against all 13 other such changes
Jan 12–25. Only call the step exceptional if strictly largest in
each band. Check frame medians (mean of middle two powers) as sensitivity.
Persistent weather, gain or a change in the sound field could mimic
recorder noise. These short prefixes cannot date onset within files
or justify discarding every later observation. Replay with
`python3 -I experiments/hi03-noise/check.py` (NumPy and SoundFile).
