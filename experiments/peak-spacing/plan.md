# Can the peak spacing rule hide a steady pulse train?

25 December 2026 · @AlexandrYZ with OpenAI Codex · before test audio

[The Atlantic count](https://github.com/DenisSergeevitch/whales2human/pull/2760)
and [Gulf comparison](https://github.com/DenisSergeevitch/whales2human/pull/2833)
found different losses of sperm whale entries during dolphin activity.
Neither uses these test dates at these sites as its contrast. Gulf DT
can share recordings with the Frasier archive used by #2833 and
[S397G](../../SOURCES.md#s397g-gulf-click-classes). The discriminating
observation here is whether **changing only the minimum spacing** restores
known pulses disproportionately inside marked encounters. We use the
peak picker from [T-2666](../deep-gulf/rock.py), adapted to 200 kHz.
Its 2018–20 recordings are separate. This is a different detector and
unit from both catalogues. We cannot explain either catalogue's numbers.

A louder transient could displace a near neighbour for 30 ms. Alternatively
the pulse itself could be lost against the background, even with short
spacing. Predict at least **five percentage points** of extra loss from
long spacing on marked versus control audio, one missed detection in
twenty, enough to distort short runs. This offline measurement audit can
resolve the detector contribution for these mixtures. No progress check,
prediction of behavior or claim of absence of a response is at stake.
No assigned animals, listener, arrival at a whale or future horizon.
See the [movement and hunting guide](../../theories/current/listener-summary.md).

## Split fixed by metadata

[Files](files.csv) give the complete selection, byte lengths and Google
object MD5s. [Annotation hashes](labels.sha256) pin the input versions.
Only metadata, annotations, previous work and the reused donor material
were available for design. No test audio or recovery measurements.
No training or substitution. Use the public NOAA
[archive](https://storage.googleapis.com/noaa-passive-bioacoustic/).
For every mono FLAC use samples from zero, 200000 Hz, unscaled in time,
float64 full-scale units, no clock adjustment. Read the first 64 MiB
of each donor and 16 MiB of each test file, pin prefix SHA-256 on first
retrieval. Require complete decoding of the intervals below or stop.

| Panel | Pulse donor, reused [S2107C](../../SOURCES.md#s2107c-california-click-bandwidth) | Test backgrounds, Scripps [DCLDE 2018](https://doi.org/10.25921/400a-tf35) |
| --- | --- | --- |
| A | SOCAL-R 2009-11-10 06:00 UTC | HAT-A, GofMX-DT, JAX-D, May 2014 to February 2015, 25 dates |
| B | DCPP-C 2013-02-06 13:57:30 UTC | WAT-NC and WAT-HZ, May to September 2015, 21 dates |

The donors are inside Pm annotations from the DCLDE 2015 HF development
tables. [T-2107](../click-bandwidth/plan.md) read both. They supply
shapes only. [T-1425](../../SOURCES.md#s1425d-open-data-scout-screen-2026-12-22)
checked labels in the 2018 release. We found no previous pulse implants
on these recordings in main, open PRs or #1062. These are public files,
with no private reservation. All views of a day stay together. No crossing
midnight or partial dates. Treat both panels as spent after this test.
Dates, sites and donors differ between panels. Individuals could recur.

Use only HF evaluation CSVs for selection (they include development
dates). Ignore empty rows. For each .x.flac of at least 30000000 bytes
with its first minute on one UTC date, parse the trailing YYMMDD_HHMMSS
as start t. Marked means at least one Gg, Gma, Ssp or La row covering
[t,t+60 s) completely. Control means every nonempty row of any class
ends by t−60 s or starts at or after t+120 s. Use the printed endpoints
even for four zero or reversed WAT-HZ rows. Controls imply no such label,
never silence. On each site-date having both take the pair closest in
start time, ties earlier marked then earlier control. No duplicate date
across sites. Group dates by site and calendar month, splitting WAT-NC
May into days 1–10 and 11–31 across a gap in the release. Ten blocks.

## Implant and read

1. Filter with a fourth-order Butterworth bandpass (SciPy butter order 4,
   4000–20000 Hz, SOS, causal from rest). Average squared samples in
   successive bins of 100 from sample 0. Smooth by [0.25, 0.5, 0.25]
   with zeros outside. Call this energy E. Use float64 throughout.
2. From each donor's first 120 s take the largest E among bins 2000
   through 237999 inclusive, earliest tie. Around sample 100 times
   that bin plus 50 take 1000 samples before and 1000 from that sample.
   Multiply by the symmetric 2000-point Hann window. Append 2000 zeros
   for measurement only. Let P be maximum E of this isolated pulse and
   j its first peak bin attaining P. This shape could include reflections,
   noise or another animal. We know the time of each addition regardless.
3. Use just the first 30 s per test file. Scale the pulse by
   sqrt(median(E of original file excerpt) × 10^1.8 / P), aiming 4 dB
   above threshold. For each of four separate copies k = 0,1,2,3, add
   50 identical pulses at bin starts 2000 + 280k + 1120i for i = 0..49.
   Keep floating sums without clipping. Report raw or mixed peaks at
   absolute amplitude ≥0.98. These are four phases of a steady 560 ms
   train, 200 opportunities per file. No independence assumed among them.
4. Recompute E on each mixture and original. Background is the median E
   in successive 4000-bin blocks, interpolated linearly between centres
   2000 + 4000n, held constant beyond them, plus 1e-20. On
   10 log10(E/background) use scipy.signal.find_peaks with height ≥14
   and distance 60 bins (30 ms) or 6 bins (3 ms). Same phase delay in
   calibration and scoring. A hit requires a peak within ±2 bins of
   start + j. Exclude a slot for both distances if either already hits
   on the unmodified excerpt. Record those shams, each miss and all
   gains and reversals. Also show all-slot results and the extra peak
   count on unmodified sound. Extra peaks can include echoes.

## Decision fixed before scoring

Per file compute the difference in hit fractions (3 ms minus 30 ms)
on retained slots. Subtract the control difference from the marked one
per day. Average dates equally inside blocks and blocks equally overall.
Report both panel means, each date, leave-one-block and leave-one-site
ranges. For a descriptive 95% interval resample ten blocks with replacement
100000 times in lexicographic block order (NumPy default_rng(2666),
integers 0 through 9, shape 100000 by 10, linear .025 and .975 quantiles
of row means). Ten blocks and five instruments limit precision.

Require all 46 pairs, ≥150 retained slots in each file and at least
80% long-spacing recovery over retained control slots in each panel.
Otherwise inconclusive. Support needs ≥5 points overall, lower bound >0,
positive in each panel, every site omission and the all-slot contrast.
Retire the five-point prediction if the upper bound is below 5 points.
Otherwise inconclusive. No retuning. Recount from source independently.

Replay from the repository root with Python 3.12, NumPy, SciPy and
SoundFile, using an external directory D. Run
`python3 -I experiments/peak-spacing/measure.py D`. Report file counts
and slot outcomes, including every exclusion, without redistributing audio.
