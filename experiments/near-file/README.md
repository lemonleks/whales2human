# T-5321 · Locate both examples and test coda boundaries

31 December 2026 · [#5321](https://github.com/DenisSergeevitch/whales2human/pull/5321)
Performed by: @weals-theater (with OpenAI Codex)

[Source audit and follow-ups](plan.md) · [23 May plan](transfer-plan.md) · [20 May output](check.txt) · [23 May summary](../../theories/current/near-file.md#what-changed-on-23-may)

[What if all marked times were known?](limits.md) The follow-up
checks exact membership across both May dates and the remote sheets.
It supplies an upper bound for every common gap, including choices
made after reading the answers.

## Reproduce

Use Python 3.12 with NumPy 2.3.5, SciPy 1.16.2, SoundFile 0.13.1 and
xlrd 2.0.1. Run from the repository root. Supply local files outside Git.
`MAY` holds all 30 [S04 audio files](../../SOURCES.md#s04-may-recordings)
and the original worksheets. If split across directories, list each
directory after the required file arguments. Only the single matched
worksheet and the nine sw143a sheets are read. Obtain the full
[near-field FLAC](https://github.com/Project-CETI/Coda-detector/blob/9974e04c0ababe93086583cfce512c27beac28d9/Data/Near-field/Near_field_audioclip.flac)
from [S506E](../../SOURCES.md#s506e-public-audio-examples).

```sh
python -IB experiments/near-file/check.py Near_field_audioclip.flac MAY/sw140b_Coda_26.xls MAY
python -IB experiments/near-file/transfer.py MAY
```

The two programs above check the original files against SHA-256 pins, run small
synthetic checks, read local data only and print to standard output.
They also check the T-2584 [detector code](../blind-clip-edges/continuous.py)
and the [audio](../may-audio.sha256), [extra files](../sensor-shape.sha256)
and [worksheet](../inputs.sha256) inventories. CRLF is normalized for
repository text only. File names in output are public archive identifiers.

## What the code counts

1. Decode signed 16-bit PCM, mono at 60 kHz. Search the complete query
   in every recording at all sample-aligned starts, with no gain,
   time or resampling adjustment. Search the reversed query and a copy
   with its central sample's low bit toggled. Require unique containment
   and no control hits. Recompare the complete array directly.
2. Read the first sheet, checking the first and fifth column headings
   after stripping whitespace. Require the declared number of finite,
   strictly increasing ToA values in columns five onward without extra
   marks. On 23 May also require times from zero up to but excluding
   the file duration. No rows were dropped. On 20 May count marks in
   the half-open matched interval and repeat after moving both limits
   one sample each way.
3. Follow T-2584 on the first 30 s of the example, omitting the last
   sample as in the original. On 23 May use whole files. The energy
   detector subtracts the mean and applies a third-order Butterworth
   filter at 1.8–16 kHz forwards and backwards. Smooth squared amplitude
   over 30 samples. Require peaks at least 12 dB above median power
   and within 28 dB of peak power, spacing ≥18 ms. For the example
   also reuse T-2584's slope detector and run the T-5235 primary
   detector on all 1,800,001 samples.
4. Match marks to peaks by maximum one-to-one assignment. Pool the
   picked peaks or the worksheet marks, split after gaps **greater**
   than the chosen threshold, keep at least three marks and require
   both outer marks at least that threshold from the file edges. Match
   a candidate to one row only if both endpoints agree within 5 ms.
   Maximize the number of such pairs without reuse. Allow 10⁻⁷ of
   a sample for floating-point roundoff on comparisons to tolerance.
   Endpoint agreement alone does not require exact interior membership.
5. For the separate exact-membership diagnostic on the example,
   enumerate every possible pooled gap partition. Independently
   intersect the constraints on each contiguous row, including its
   largest internal spacing and excluding adjacent external spacings.
   Count the maximum number of rows a common threshold can recover.
   No count or edge constraints enter this optimistic ceiling.

## Reading the 23 May table

The script generates the detailed table locally. We provide aggregate
results in the report. There is one line per complete file. Sizes in frames, peak and row counts in
integers. `matched`, `minus50` and `plus50` are numbers of worksheet
marks with a distinct partner within 5 ms after shifting worksheet times
by 0, −50 and +50 ms. Divide by `marks` for recall. `repeat` counts
duplicate mark times beyond their first occurrence. For each input
(energy peaks or sheet times) and threshold in ms, `groups` counts
retained candidate groups. Divide `all` by `rows`, `inside` by
`interior` and `covered` by `covered` in the leading columns. Each
subset is matched separately. The interior requires three marks and
a 600 ms margin. Coverage requires a distinct energy peak within 5 ms
for every mark **within each row**, with no competition across rows for
this diagnostic. The primary mark score and the endpoint scores do
enforce competition. The last column tests the three fixed conditions.
The final lines give sums and median file recalls with and without file 8.
`transfer` is a local descriptive threshold on one date, with no change
to the project's evidence levels.

## Data and limits

[Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025)](https://doi.org/10.1038/s41598-025-97009-z)
describe the method and field work. Credit the Dominica Sperm Whale
Project, Shane Gero and the crews for collection and curation,
Mevorach for CETI collection and manual annotation, Gubnitsky for
processing, and Gubnitsky and Project CETI for the example release.
See [S04](../../SOURCES.md#s04-may-recordings) for the file inventory.
Use authorized local copies of the worksheets and audio.
Separate reuse terms for these files remain unclear. No sounds or
worksheets are redistributed. The audit locates repeated digital
content. It cannot tell which file was cut first or verify a caller,
a physical arrival or a listener's response.

## Far-field excerpt, post hoc

[Source check](far-notes.md) · [Code](far.py) · [Output](far.txt)

Supply the [original far-field WAV](https://github.com/Project-CETI/Coda-detector/blob/9974e04c0ababe93086583cfce512c27beac28d9/Data/Far-field/Far_field_audioclip.wav)
from [S2586F](../../SOURCES.md#s2586f-far-example) and the
[S62R](../../SOURCES.md#s62r-remote-codas) Remote folder containing
`CETI22-027.WAV`, `CETI22-027.xls` and the other 32 worksheets. No
other parent audio is needed. Use the same environment as above.

```sh
python -IB experiments/near-file/far.py Far_field_audioclip.wav Remote --survey
```

Omit `--survey` to check the link and groups using only the excerpt
and the two files with the CETI22-027 stem. Verify against the
[paired-opening manifest](../paired-opening.sha256). Each remote
first sheet starts in A1. Every nonempty value in a row is a time in
seconds. In the optional search, use the entire excerpt including the
final sample. Allow any single translation and pair picks and marks
one-to-one within 5 ms. Merge overlapping windows around worksheet
times, then for each peak shift those intervals by the negative of
its time. Count the largest number overlapping at any translation.
Closed bounds use exact arithmetic on stored values. No mark can
match two peaks since the picker separates peaks by more than 10 ms.
Retain a candidate at ≥20 hits and ≥10 above every reversal maximum.

The chosen recording is checked separately. Search the complete PCM16
excerpt in each interleaved channel. Read the origination date field
at offset 320 of the parent WAV's `bext` chunk and the track list
from `iXML`. Compare sheet marks using the exact PCM offset, without
timing adjustment. Follow T-2584 on the first 30 s for comparison to
the near example. Allow 10⁻¹² s roundoff at the timing tolerance.

Credit Gubnitsky and Project CETI for the example, Project CETI and
the Dominica Sperm Whale Project for the collection and the University
of Haifa team for the annotations. Use authorized local
copies of the S62R worksheets and the native parent WAV.
No separate reuse terms identified. No audio or worksheet is included.
