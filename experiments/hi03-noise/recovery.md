# Can a local threshold preserve sensitivity at HI03?

T-5316 · @ignatnikitenko with OpenAI Codex · 1 January 2027

[The #5334 review](https://github.com/DenisSergeevitch/whales2human/pull/5334#issuecomment-8257342530)
already measured louder openings on these dates. [#5451](../../theories/failed/hi03-noise.md#hi01-did-not-share-the-rise)
compared stations during the step. Here we ask whether a fixed digital
pulse becomes harder to recover on the same device, even controlling
the fraction of background bins over threshold. A change in transient
tails could matter even after scaling to typical noise. Unlike
[#5356](../../theories/current/train-loss.md) on HI01 we test single
pulses at known times, with an amplitude fixed across each pair.

## Reused dates, separate seconds

Exploratory instrument audit of NOAA and US Navy
[S5316H](../../SOURCES.md#s5316h-sanctsound-hawaii), HI03 deployment 01.
Keep the January 19 warning on both sides and split at the January 31
step per [known faults](../../tools/known-faults.csv). Take the unique
mono 48 kHz FLAC starting in UTC hour 14 by filename on January 25–30
2019 and exactly seven dates later (February 1–6), seconds [20,30)
from sample zero. These follow the 2–12 s openings in [#5334](check.py).
Assume any overlapping views belong together. No claim of unseen
encounters or clock alignment. All six pairs required. Stop on missing,
duplicate (including identical decoded windows), invalid or short input.
Pin names, generations and first 4 MiB by joint SHA-256 in date order.
Verify deployment JSON as in #5334. No annotations, caller, recipient,
behavior, prediction horizon, silence inference or progress check.

## One paired test

Make 10,000 consecutive 48-sample bins per window. Project float64
full-scale samples onto a unit Euclidean norm template proportional to
sin(2π·12000·t/48000) times exp(−0.5·(t/5)²), t = −24 through 23.
Use absolute projection strictly above the 9,900th smallest absolute
background projection in each file (one-based, report actual exceedances).
This retrospective threshold uses every clean-of-injection bin. It
matches alarm fractions up to ties and cannot serve as an online rule.

Plant one positive template at bins 50,150,…,9950 (zero-based, aligned,
linear addition without clipping). Count hits only where the original
bin did not exceed threshold. Divide by all 100 including pre-existing
alarms. For both dates use amplitude 1.5 times the January threshold,
giving a 50% margin in zero background. As control multiply February
amplitude by February / January median absolute background projection.
Stop on zero scales. Repeat with triple original amplitude on both dates
as a diagnostic of headroom. Check scores by explicit waveform addition.

Predict a median January minus February loss of at least 20 percentage
points (one in five targets) and positive loss in at least five pairs.
Otherwise reject. Call typical noise scaling sufficient here only if the
median absolute gap between January and scaled February is at most
five points. Report all pairs and leave-one-pair-out median ranges.
One transition, no independent trials across bins. A gain change could
scale actual sounds and background together. These injections test
digital sensitivity only. Replay with python3 -I experiments/hi03-noise/recovery.py.
