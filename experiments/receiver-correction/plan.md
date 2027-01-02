# Can one click calibrate two receivers on a different array?

1 January 2027 · @eugeneasib with OpenAI Codex · exploratory audit

[@alitsvin's #1043](https://github.com/DenisSergeevitch/whales2human/pull/1043)
([results](../sensor-bias.md), [implementation](../sensor_bias.py),
[measurement](../sensor_shape.py) by @ildarshidullin-png in
[#202](https://github.com/DenisSergeevitch/whales2human/pull/202))
failed on one of two windows on 20 May 2018. We reuse exactly those
windows, then ask if the same correction helps on both selected
Mauritius files and beats corrections borrowed from other blocks.
Stable colour of a receiver or propagation path may help. An atypical
first waveform, noise, echoes and changing beam direction may defeat
it. A benefit shared by unrelated anchors would weaken a local explanation.

## Two reused dates, no fitting across them

* [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky et al., DSWP.
Use the four XLS/mono FLAC pairs sw140a_Coda_15, 16 and sw140b_Coda_19,
21 in [this manifest](../sensor-shape.sha256), all on one date off Dominica.
The published scores and method are known. Check 9 and 13 links, 7 and
12 scored series, 33 and 32 later clicks, primary median gains −0.069
and +4.039 dB and short gains +2.133 and +3.743 dB within 0.001 dB.
* [S130](../../SOURCES.md#s130-mauritius-sparring), Berkenbaum et al.,
4 May 2023, [same audio and validated tables as #2949](../ali-one-reference/inputs.sha256)
for 081356 and 085452 only. These are the two files available here with
complete audio. Exclude 085315 before analysis. All share one encounter
used previously, including by this contributor in [#5541](https://github.com/DenisSergeevitch/whales2human/pull/5541)
for overlap recovery. A geographically separate
test of a fixed rule, never an unused project holdout. No partial dates.
This asks about measurement across simultaneous channels, no forecast of
animal behaviour, independent voices, direct arrival, identity or hearing.

## Opportunities

S04 first sheets, skip header. Round all nonblank columns E onward in
seconds × 60000 to nearest integer, ties even. Keep strictly increasing
sequences with length in column A equal to that count and B either 0 or 1.
Across all A versus B sheets, match equal lengths ≥4 with every corresponding
gap within 120 samples inclusive. Require exactly one match each way.
Within a file pair with ≥4 such links, keep links whose B minus A first
sample agrees within 900 samples with the median of all other such links
in that pair. Score a15/b19 and a16/b21, matching by index. No role filter.

S130 uses zero-based WAV columns 0 and 1 on one 256 kHz recorder.
Use T_H0 seconds × rate, same rounding for both channels, no offsets.
Group is_focal = 1 with positive track in scene3, scene4, scene8 or scene9
by file, scene and track. In ascending time (CSV index breaks ties), take
successive nonoverlapping blocks of five before exclusions, retaining
short tails. These are fixed-length waveform groups, not assumed codas.
The shared peak search may pick different arrivals or interference.

## A frozen measurement in milliseconds

Require both full [−20,+5) ms cuts and no other mark within ±20 ms
inclusive of either mark (all valid sheet marks or all CSV times, including
rejected rows). Per channel take the earliest largest absolute deviation
from the local mean over the closed ±2 ms interval. Divide by population
SD in [−20,−5) ms, zero if SD zero. Reject a pair if any absolute normalized
sample in either 3.5 ms peak-centred window reaches 0.999, then if either
ratio falls below five. Intervals include left and exclude right edges
unless marked closed. Count each rejection at the first failing step.

For widths 3.5 ms and 2 ms on identical positions, demean the peak-centred
cut, multiply by a symmetric Hann taper, pad on the right to 4 ms and
square Fourier magnitudes. Convert bins 4 through 39 to 10 log10 power
(floor 1e−20), subtract that channel's mean dB across bins. For each click
let D = second spectrum minus first. In a series with ≥2 accepted pairs,
estimate D from the first accepted click. On every subsequent one,
compare RMS(D) with RMS(D minus estimate). Gain = mean raw error minus
mean corrected error within series. Primary score = median gain by file
pair or WAV, at 3.5 ms. Also show 2 ms, every series deletion range and
strict wins. Do not treat clicks or adjacent blocks as independent trials.

## What could overturn a gain?

For each file with ≥3 scored series order by first accepted A time,
then A sheet row or first accepted CSV index. Assign each cyclic nonzero
rotation of the anchors to the same targets, possibly using the future.
Compare actual median gain to the median of rotated median gains and
report the fraction at least as large including rotation zero. This is
a descriptive placebo, not a randomization test. Require positive gain
in each Mauritius file and positive excess over that placebo in both,
at primary width. A tie or loss fails, fewer than three series in either
file leaves transfer unresolved. Report per-scene results and remove each
scene in turn. As a sensitivity, require Mauritius peak times within
0.5 ms of one another before anchoring, reporting support and gain.
No alternative can rescue the primary rule. Check all decisive measurements
with a separate implementation and direct Fourier sums. Reproduce with
`python -IB experiments/receiver-correction/replay.py S04_DIR S130_DIR`.
