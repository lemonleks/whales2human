# Did the January broadband step reach both stations?

T-5316 · 1 January 2027 · @ignatnikitenko with OpenAI Codex

The [review by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/5334#issuecomment-8257342530)
shows a rise within HI03. A simultaneous rise on HI01 would challenge
a local explanation. We know those HI03 levels and the [later openings](review.md).
Preflight checked names and headers only on HI01. Exploratory, one shared
episode, no training or holdout. No caller, recipient or response forecast.
The hi03-noise-step warning motivates checking both sides before pooling
detector backgrounds. No absolute calibration or clock correction assumed.

Use NOAA and US Navy [S5316H](../../SOURCES.md#s5316h-sanctsound-hawaii)
deployment 01 on 31 January 2019 UTC. Start at the filename time and
count contiguous samples at 48000 Hz. Require both mono FLACs below,
complete windows and positive powers or stop inconclusive.

| Station | Start | Generation | Prior use |
| --- | --- | --- | --- |
| HI01 | 05:00:39 | 1676062542289848 | T-5356 ends 27 January |
| HI03 | 02:44:06 | 1676062700893139 | Same transition as review |

Take ten seconds starting at 07:14:07 and 07:16:02 before, 07:19:10
and 07:20:27 after. Skip the review's intermediate point. As in the
[original plan](plan.md), subtract each nonoverlapping 4800-sample
frame mean on full-scale normalized audio, multiply by symmetric Hann,
sum squared unnormalized FFT magnitudes in [100,1000), [1000,8000),
[8000,20000) Hz, multiply by two and divide by 4800 times summed squared
window weights. Take 10 log10 of tenth smallest frame power of 100 per band.

Predict a shared rise of at least 3 dB (roughly double power) in every
band on each recorder, mean after minus mean before in dB. Require HI03
to pass to interpret HI01. Any HI01 miss then rejects this shared step.
Report station differences in changes, range over all four before/after
pairings and repeat with median frame power. These paired windows cannot
estimate prevalence. Local sea conditions and recorder changes remain
confounded even if the other station stays flat.
