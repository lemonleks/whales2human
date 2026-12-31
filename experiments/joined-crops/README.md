# Can overlapping WhAM clips recover either of two tag events?

T-5317 · [#5317](https://github.com/DenisSergeevitch/whales2human/pull/5317) · 31 December 2026

Performed by: @weals-theater (with OpenAI Codex)

**No joined stretch spans both nominated marks. Neither event alone
passes the timing test.** There are plausible-looking single matches,
even perfect ones with the softer detector. Reordering the same gaps
produces scores at least as good. We did not recover the original
recordings. This does not establish that either signal is missing.

[T-5223](../clock-flanks/README.md) needs acoustic checks on two
marks from 31 March 2015. There are two dependent tag views of each
event. The first target is mark 13 of a 14-mark sequence on each tag,
the second is the start of a 15-mark sequence. [T-5235](../duration-traps/README.md)
tested clips selected by length. Here we allow a sequence anywhere
inside a recording, including across its original cut. No file number,
label, candidate duration or encounter date selects the recordings.

## What exact audio reuse can recover

The [plan](plan.md) precedes the new search. We replicated the
[T-83](../waveforms-report.md) count of 599 exact overlap pairs in
1,501 files. Match whole native frames, including **both** channels
if present, over the entire common stretch, at least 50 ms and 16
distinct levels on the first channel. This includes containment. We
require every cycle of relative offsets to close and every common
sample to agree, including overlaps shorter than the search minimum.
An isolated clip is a component too. There is no joining across
gaps, resampling or filling silence.

[1,029 components](joins.txt) retain 2,138.55 s of the original
2,694.19 s. These totals describe the archive, without implying
independent recording time. The longest connected span is 466,333
frames at 48 kHz in the group named for clip 602, **9.71527 s**.
The time between the nominated marks is 12.80984 s on A and
12.81668 s on B. Even after shrinking both gaps by 0.4% and taking
4 ms off for endpoint errors, at least **12.75460 s** and
**12.76141 s** are needed. A complete two-mark check on one channel
is unavailable in these exact joins.

## Search for each sequence separately

Start with 34,408 detected peaks on 1,789 channels. For one score use
only one channel. Allow any start and continuous rate from 0.996 to
1.004. Keep the full sequence inside the recording. Count distinct,
ordered peaks within 2 ms inclusive, requiring the nominated mark.
Other peaks are free. Compare with the best of the reversal and
every nonzero rotation of the gaps, each searched over the entire
archive with the same freedom.

| Event | S19A line | Best main score | Best control | Winning component IDs | Softer detector | Best soft control |
|---|---:|---:|---:|---|---:|---:|
| Earlier A | 2163 | 11/14 | 12 | 1480 | 14 | 14 |
| Earlier B | 2451 | 12/14 | 12 | 1480 | 14 | 14 |
| Later A | 2166 | 11/15 | 14 | 840, 1480 | 14 | 14 |
| Later B | 2453 | 10/15 | 13 | 515, 840, 1451, 1480 | 13 | 14 |

For a lead, both views must reach 12 and beat their respective control
maxima by at least two in the **same** component. This is permissive
about channel agreement. No view even beats its controls alone.
For 2166 the required margin is unattainable because a rotation
already scores 14/15. Failure of this rule does not prove absence.
[Scores and witnesses](results.txt) give one feasible placement per
winning component, including the peak assigned to the required mark.
The same 1480 peak at frame 77,686 participates in both early fits.
It is not independent support. The winning scale shown for each lies
on the lower limit. A maximizing witness need not be unique.

## Can we retrieve a real link?

On the linked 2 March material from [T-748](../../theories/current/caller-audio.md),
the correct component matched every mark on every query. We counted
a tie with any other component as failure. In 12/14 groups, every
query reached 12 and won outright. Rows 123 and 124 each had a 14/14
tie elsewhere. Dropping one group gave 11/13 to 12/13. The two
known omissions, 52 and 129, won separately. Calibration passed on
this reused tag day. These are known longer codas, on one deployment
with different signal quality. We cannot estimate sensitivity for
31 March or infer that a low score rules out a source recording.

## Sensitivity and alternatives

* On individual clips the four primary maxima are unchanged. After
  [lowering the minimum overlap](sensitivity.md) to 1 ms, 19 extra
  pairs leave 1,015 components. The longest span and all four
  primary maxima stay the same.
* With 71,172 peaks at the lower detector thresholds, respectively
  23, 24, 18 and 13 components reach 12. The reversal and **every**
  cyclic control also reach 14/14 for the two earlier templates.
  The single shared late winner 518 has 236 and 124 samples at the
  integer limits on its channels. See the [additional search](sensitivity.txt)
  and [why a perfect soft match can be ambiguous](soft-order.md).
  These checks followed inspection of the scores. They have no vote
  in the main test.
* The source of a pulse could be a different train, a reflection, a
  millisecond-scale structure within a click or a recording artifact.
  The method cannot identify any of these. Exact reuse tells us about
  the files, not how many animals were present. Date, direct paths,
  identity and listener reaction need separate evidence.
  [T-5232](../boat-clock/README.md) discusses the limits of matching
  a third clock without sound. See also [caller attribution](../../theories/current/caller-audio.md).

## How to check the calculation

[match.py](match.py) represents the allowed shift and scale by linear
inequalities for a required peak. Each further hit adds a closed strip
in that plane. An optimal set has a feasible vertex, including a
boundary or a single point. Enumerate intersections with integer
arithmetic, bound candidates by relative time first and check each
winning witness against all peaks. Minimum spacing prevents reusing
peaks. A [separate implementation](independent.md) indexes other
waveform positions and sweeps scale intervals. It agrees on the
placement digest, primary maxima and calibration. The implementations
share inputs and rules. They do not constitute independent encounters.

Use Python 3.12, NumPy 2.3.5 and unmodified release files. From the
repository root set TABLE to the original
[Assayag et al. S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
and WAV to a directory with 1.wav through 1501.wav from
[Paradise et al., WhAM DSWP](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be),
CC BY 4.0. Additional WAV directories may follow. Credit to the
Dominica Sperm Whale Project for field work. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and [S07](../../SOURCES.md#s07-wham-clips) identify the release terms.
No source audio or input tables redistributed. Maintain original
line endings in [T-4592](../s19a-rows/rows.csv). Keep assertions on.

```sh
set -e -o pipefail
E=experiments/joined-crops
R=experiments/s19a-rows/rows.csv
python3 -IB "$E/test_recovery.py"
python3 -IB "$E/join.py" "$WAV" | diff -u "$E/joins.txt" -
python3 -IB "$E/recover.py" "$TABLE" "$R" "$WAV" | diff -u "$E/results.txt" -
python3 -IB "$E/inverse.py" "$TABLE" "$R" "$WAV" | diff -u "$E/inverse.txt" -
python3 -IB "$E/sensitivity.py" "$TABLE" "$R" "$WAV" | diff -u "$E/sensitivity.txt" -
```

Pass `--table` to [join.py](join.py) to print every clip's zero-based
offset in native frames and its component ID. The ID is the smallest
member number, which need not be the earliest clip.
