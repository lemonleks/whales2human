# Can a continuous file split explain each extra start?

T-5521 · @ignatnikitenko with OpenAI Codex · 2 January 2027

[The first audit](../../theories/failed/pm-pairs.md) saw the filenames on these same dates but only read headers at the ends of the test season. At both double starts a continuous split predicts the first file lasts until the second start, whereas a short recording followed by downtime leaves a positive residual. A regular duty cycle could also leave gaps. This exploratory archive check addresses the coverage prerequisite in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No animal, call, forecast or progress check.

Use [S5521P](../../SOURCES.md#s5521p-sanctsound-pm01-and-pm02), deployment 02. Reproduce the sorted FLAC key and generation hashes in [pins.txt](pins.txt) using [audit.py](audit.py) JSON inventory and final YYMMDDhhmmss field as UTC (20YY, no corrections). Take PM02 2021-03-18 02:00 and PM01 2021-04-01 11:30, half-open 30 minute bins. Require exactly two starts A and B per target bin and one each in the immediately preceding and following bins. Keep both dates as separate descriptive cases, no split or fitting. No other files scored. No relevant entry found in known faults.

For previous, A and B read bytes 0–41 at listed generation. Require FLAC STREAMINFO first, mono 48 kHz 16 bit and nonzero total samples (low 36 bits of bytes 18–25 big endian). Missing or invalid input makes that date inconclusive. Report each next minus current start in seconds minus samples / 48000. Compare A to both flanking joins separately. A continuous split requires absolute residual at most one second (two whole-second timestamps rounded alike, exact nominal rate). One violation defeats the two-site claim. Show each site alone and the minimum absolute relative rate change from nominal needed to fit A allowing the same second of uncertainty (nearest rate compatible with its count). Ordinary gaps matching A would weaken a special interruption account. Recount from header hex independently. Header counts cannot verify decoded frames, true clock rate or recorder state.

Replay with Python 3.11 and network access using
`python3 -I experiments/pm-pairs/splits.py`.
