# Independent check of the joined S07 search

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

I read the [plan](plan.md) and the T-5235 peak rule, then wrote
[inverse.py](inverse.py) before inspecting the other implementation or its
output. This checks the primary joined channels and the linked versus other
component calibration on the same inputs. It does not independently rerun
the sensitivity settings, gap rotations or single-file searches. See the
[complete transcript](inverse.txt) for per-channel histograms, locators
and every calibration score.

With Python 3.12.14 and NumPy 2.3.5, pass the original S19A file, the
T-4592 exclusions and one or more S07 directories. The script checks all
three input digests, requires ordinary assertions and reads no network
resources. With no arguments it runs only synthetic checks.

```sh
python -I experiments/joined-crops/inverse.py S19A.csv experiments/s19a-rows/rows.csv S07
```

## Check by a different route

* At each native rate and channel count, index a 24-frame word every
  half of the minimum overlap length (round down to full frames). Search
  all phases of that grid in the prefix of every other file. Even at the
  lowest rate, the next grid point and all 24 frames lie in any overlap
  of at least 50 ms. Require 16 distinct first-channel values in the
  intersection and byte equality everywhere in it. Recheck every full
  member after assembly. Reject inconsistent shifts or uncovered frames.
* For each possible required peak, bound the other candidate marks by
  their distance from the required mark. Allow twice the tolerance in
  this preliminary bound. For any feasible matching at fixed scale,
  translate all predictions earlier until one touches the start of
  the file or the lower edge of its allowed peak window. This move
  preserves the selected hits. On each such boundary, all constraints
  reduce to closed intervals of scale. Intersect the required window
  and recording bounds, then count the most overlapping intervals of
  the remaining hits, including ties at endpoints. All operations after
  peak extraction use integer ticks and exact rational bounds. Peak and
  mark spacing both strictly exceed 4 ms, so votes cannot share a mark
  or peak and their order is preserved.
* Compare small random searches against explicit ordered subsets, with
  all pairs of upper and lower translation bounds enforced. Other checks
  include containment, exact 50 ms overlaps, one altered stereo sample,
  silence, asymmetric impulses, misses and contacts at rate limits.

## Results

599 overlaps produced 1,029 components and 1,789 individual channels.
The placement digest was
`685016e7f5336786908af954a0435438f16ff76b99f82ad49acac6bd6a7bc95e`.
This is SHA-256 over ASCII lines in ascending clip order, one space
between decimal integers and LF after every line. Fields are minimum
clip ID in the component, clip ID, zero-based offset in native frames
from the earliest start, frame count of that clip, hertz and channels.

The detector found 34,408 peaks. Of 230,658,269 assembled scalar samples,
8,433 were at the limits of signed 16-bit PCM. The longest component
spans 466,333 frames at 48 kHz, under 9.72 s. Both required separations
exceed 12.75 s even allowing the smallest scale and errors at both ends.

| S19A line | Marks | Channel 1 maximum | Channel 2 maximum | Components attaining overall maximum |
|---:|---:|---:|---:|---:|
| 2163 | 14 | 11 | 10 | 1 |
| 2166 | 15 | 11 | 11 | 2 |
| 2451 | 14 | 12 | 11 | 1 |
| 2453 | 15 | 10 | 10 | 4 |

Every maximum is below 12 except line 2451 on channel 1 of file 1480.
Neither pair passes even before control margins. In the 2 March
calibration the linked component matched all marks in every query.
For rows 123 and 124, another component also reached 14/14, so these
ties failed the strict comparison. That leaves 12/14 groups, and
11/13 or 12/13 after deleting one. The separately flagged 52 and 129
each won in both tests. Success on this reused tag day cannot establish
transfer to the target recording.
