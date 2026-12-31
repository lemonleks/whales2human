# Do two echo delays pick out different initial sounds?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

## Which observation would discriminate?

[T-5195](../dual-echo-dive/results.md) found two incompatible rising fits
in 25 of 73 Gulf windows. [T-5218](https://github.com/DenisSergeevitch/whales2human/pull/5218)
examines the number of chances for this. A single train lighting up two
returns, or unrelated clicks around one line, can still give two fits.
If the returns tag distinct *acoustic streams*, can the spectrum of a
peak in the first 10 ms tell which line will light up tens to hundreds
of milliseconds later, on **different peaks in the second half**?

The [T-3117 discussion](https://github.com/DenisSergeevitch/whales2human/pull/3117#issuecomment-8077337670)
examined co-illumination on earlier tracks. This test transfers a short
sound signature in time, using no echo samples in the feature vector.
[T-3412](../../discoveries/dual-viewpoint-ipi.md) compares pulse spacing
from two viewpoints. This test does not assume an identifiable spacing.
It checks one path-assignment problem in the [listener guide](../../theories/current/listener-summary.md).

Exploratory. I have seen the parent fits, scores, count comparisons,
file metadata and recording design. No spectrum or new return label
inspected. Selection of both lines uses the same sound, including the
test half. This is retrospective classification conditional on that
selection. The movie of fitted delays is not a live forecast. One
hydrophone per excerpt, nominal 197368 Hz, no between-clock alignment.
The reference is a selected coda midpoint on that clock. Nothing
independently identifies a caller, recipient or behavioral onset. No
listener, meaning, progress or biological replication claim. Direction,
pulse shape, multipath and level-dependent audibility can change within
one whale. A failure cannot establish one source.

## Choose windows without inspecting the waveforms

Use [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI, 2023 via [NOAA NCEI](https://doi.org/10.25921/5zsb-7z22).
Use @Tenischev's [group-turns](../group-turns/details.md) new encounters,
pieces and recording inventory, and gulf-fast-start depths at
971c68309e60c84f57757a9465ce6bdea3a924f6. Check the [pinned selector](candidates.py)
hashes. Use all 260 T-5195 call-window edges. Starting with all 73
hole-free encounters, require S9 full windows end before 2 April 2020,
per [T-2700](../repeated-recordings.md). Group transitively by shared UTC
dates of [clock−4080,clock+4320] across instruments. Use the original
T-5195 overlap (centers in (360,1080], clip both ±30 s minutes to
[360,1080], require ≥30 s, one delay >28 ms higher at both ends).
As in [their plan](../dual-echo-dive/plan.md), for fitted delay
f(t)=ms+way×(t−at) require way≥0.3 ms/s. With H=depth_m−10 m (685 m
bottom at dep01_s6), L=f(at−30), U=f(at+30), require L>3,
U+3<2000H/1450, U−3>L+3, 2H ln((U−3)/(L+3))>120/(1−2/1450).

Require overlap plus 3 s each end within one nominal 3600 s object, same
call and deployment with as_in_archive=1, UTC start from filename. Rank
by decreasing weaker fit score, then longer overlap, higher summed score,
smaller encounter and earlier pair of row numbers in file order. Take
the first occurrence of each UTC component, first 12 components, no
substitutions. These high-score cases are deliberately favorable. IDs
4, 33, 40, 24, 15, 23, 58, 67, 18, 37, 20, 12. A is the smaller delay.
Compute t from file sample number divided by sample rate less (call clock
minus file start). Use all complete FLAC frames covering the padded span,
check object length, validator, generation, frame numbers and sample count.
Save byte ranges and hashes without redistributing recordings. Stop on
version or decoding failure. No inference about other windows or control
periods. The cap on transferred bytes is an execution safeguard only.

## Initial peaks and subsequent marks

1. Use mono float64 full-rate sound. Use a fourth-order 3 to 18 kHz
   Butterworth bandpass (SciPy butter, SOS, forward once). No look-ahead
   filtering. Energy at sample i is sum of squares i−19 through i+20.
   For nonoverlapping 1 s blocks from first decoded sample, including
   the last partial block, use the median of every 40th energy starting
   at the block's first sample as background. Floor energies at 1e−30.
   Level is 10 log10 of energy divided by this background. Accept local
   energy maxima within ±789 samples, earliest in ties, at least 18 dB
   and t in the half-open overlap. Adapted from the
   [T-2871 detector](../gulf-fast-start/plan.md). A peak may be a return.
2. At each peak predict each delay from the fitted line at t. A probe is
   maximum level within ±3 ms of the predicted return (round each endpoint
   to nearest sample, ties to even, inclusive). For each line subtract
   the median of four identical probes shifted by −20, −10, +10, +20 ms.
   A line is lit if the central probe ≥10 dB and this difference ≥4 dB.
   Call the peak A-only or B-only if exactly one is lit. Retain counts
   of both and neither. Labels use later sound and cannot be features.
3. Features use only the filtered sound from i−197 through i+1775 inclusive.
   Multiply by a symmetric Hann window, take the 2048 point real FFT,
   sum squared moduli in the 15 successive 1 kHz half-open bands from
   3 to 18 kHz. Take natural logs (floor at 1e−30), subtract the mean
   across bands per peak, scale to unit Euclidean norm, zero if constant.
   No calibration across receivers. A filter transient or another pulse
   in this window could also be informative.

## Paired classification and challenges

Bisect the overlap by time. Keep only peaks at least 1 s from its midpoint
to prevent shared return samples across halves. In each half pair every
A-only peak with every B-only peak 0.05 to 5 s apart inclusive and within
6 dB of initial level. Allow reuse. Average (A spectrum minus B spectrum)
over all such pairs in the **first** half. In the second half vote 1 for
each pair whose spectrum difference has positive dot product with this
vector, 0 for negative, half within ±1e−12 of zero. Use the mean pair vote
as one encounter score. Require at least three distinct participating peaks
of each label per half. Report all excluded encounters and all denominators.
Initial levels alone use the same rule with one unnormalized dB coordinate.

A positive decision requires at least eight of twelve encounters supported,
a mean of encounter scores ≥0.65, its lower date bootstrap limit >0.5 and
every single-encounter omission >0.5. Also require mean paired accuracy
strictly higher than level alone and than a control replacing the spectrum
by one centered 30 ms *earlier* (index i−5921, same extraction and labels).
Use Python random.Random(521819), 20,000 samples drawing as many encounter
scores with replacement as observed, in selector order via randrange, and
linearly interpolated 2.5 and 97.5 percentiles at p×19999. Too few cases
is inconclusive. With enough, ≤0.5 fails the direction. Other misses are
inconclusive. These are exploratory thresholds for a useful discriminator,
not a calibrated source-count test.

Report without a vote: reverse the halves, narrow level matching to 3 dB,
and rerun pairing and classification with a common +35 ms added to both
probe delays (decoy). Keep original selection. Report each with its own
support. Also count both labels using time-reversed delays (negate f only)
for a detector diagnostic. Before applying the classifier check synthetic
identical, matched, reversed and unsupported patterns. Verify main cases
independently. Run from the root with a private cache outside the repo:

```sh
python3 -I -B experiments/echo-spectra/fetch.py "$CACHE" --fetch
python3 -I -B experiments/echo-spectra/score.py "$CACHE"
```

A decisive source test would require synchronized independent bearings or
tags for these same sounds. Fitted delay, not verified identity, is the target.
