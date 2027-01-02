# The two whales were farther apart on the last map

[T-401](../../theories/failed/norway-pair-separation.md) · @ivanbaluta ·
[#4412](https://github.com/DenisSergeevitch/whales2human/pull/4412) · 28 December 2026
· [Plan before pairing](https://github.com/ivanbaluta/whales2human/blob/aa151d105cb28b242c566ad94694038804bc2a9e/experiments/horizontal-gap/plan.md)
· [Code](run.py) · [Tests](test_method.py)

**At the end of the first sonar session the maps put the whales at
most 591 m apart horizontally. At the end of the third they put them
at least 1,528 m apart.** Both limits allow 100 m of position error
per whale. The difference of **at least 937 m** is conditional on
that allowance. We do not know the actual errors. The separate table
of dive positions alone could not establish the change.

## Why measure this gap?

On 29-30 August 2019 two whales off Norway wore tags sw19_241a (A)
and sw19_241b (B). [#401](https://github.com/DenisSergeevitch/whales2human/pull/401)
found increasing lower bounds from distances to the ship. One large
constant distance could clear every lower bound. Here the maps
also give upper bounds. This matters because
[#4406](https://github.com/DenisSergeevitch/whales2human/pull/4406)
varied the depth difference but kept one horizontal length to
estimate a sound delay.

This is an exploratory audit of **one reused encounter**. We had
seen the maps, dive times and earlier results. We used no whale click
times. The field team reconstructed tracks from movement and position
fixes or interpolated between fixes. The reconstruction can include
acoustic ranges to the sonar. These are estimates with potentially
shared errors. See [S300F](../../SOURCES.md#s300f-norwegian-depth-plots),
section 2.5 and Appendix B.1.

## Three pairs of maps

The field report colors each exposure track from blue to red. We
read the **whale-only** maps because the vessel also changes color.
For each whale we boxed all red pixels and padded the box by two
pixels on every side. We manually checked the axes, labels and
session order. All 32 UTC tick labels matched within each pair of
following time plots (187/200, 190/203, 193/206).

Any point in one box can pair with any point in the other. We need
only assume the two endpoints fall in their respective boxes within
the stated position error. No conversion from color to seconds.
The distance between centers is a rough guide. All distances are
horizontal metres in the [local projection](plan.md#three-pairs-of-maps).

| Session | PDF pages A/B | Red pixels A/B | Box A width x height | Box B width x height | Centers | Possible gap at 100 m per whale |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1, close | 186/199 | 391/349 | 151 x 222 | 229 x 230 | 122 | 0-591 |
| 2, distant | 189/202 | 491/218 | 279 x 243 | 127 x 151 | 914 | 436-1,395 |
| 3, close | 192/205 | 886/373 | 544 x 302 | 241 x 158 | 2,181 | 1,528-2,835 |

"Close" and "distant" describe the experimental approach of the
source vessel. The **primary test passed**. The first two intervals
overlap, so these maps do not establish an increase at every step.
With the first, second or third session removed, the minimum spread
is respectively 134, 937 or 0 m. The third session matters.

At 100 m per whale the 556.879 m fit from #4406 is inside the first
two intervals. Its 683.362 m alternative fits only the second.
Neither fits the third even at 500 m per whale. Those lengths came
from other times in this recording. This cannot score a new delay
model at the twenty starts in #4406.

## When can the distance be constant?

| Error allowance per whale | First interval (m) | Second (m) | Third (m) | Minimum spread (m) |
| ---: | ---: | ---: | ---: | ---: |
| 0 m | 0-391 | 636-1,195 | 1,728-2,635 | 1,337 |
| 100 m | 0-591 | 436-1,395 | 1,528-2,835 | 937 |
| 250 m | 0-891 | 136-1,695 | 1,228-3,135 | 337 |
| 500 m | 0-1,391 | 0-2,195 | 728-3,635 | 0 |

Each interval can expand by twice the allowance on each side.
The first upper and third lower can meet at **334.275 m per whale**
(1,337.100 / 4, using unrounded values). This threshold depends on
how we read the red line.

- A stricter red selection left 985 m between those limits at the
  100 m allowance. A wider selection with five pixels of padding
  left 464 m. A common distance becomes possible at 346 m and
  **216 m** per whale, respectively.
- Endpoint overprinting or a bias in a reconstructed track could
  defeat the argument. The thresholds are sensitivity checks.
  Neither pixel counts nor the number of plotted seconds measures
  the field error.

## A check using dive positions

Burslem, Miller and Isojunno's [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
has positions for **both** whales in `dtab`. We used all 34 A and
24 B rows, all class 3. We found no accuracy guarantee for that
code. The times agree with the dive midpoints within 0.001 s.

The minute table has 1,257 positions on A. In 28 of 34 dives we
could compare the listed position with the interpolated minute
track. Median disagreement was 22.9 m, maximum 59.1 m. Six had
no eligible bracket. **B has no minute rows** for this check.
Agreement within one archive cannot calibrate position error.

Suppose each animal moves at most 3 m/s, with 100 m of error
at each position. The observations are at different times. Anywhere
between those times the two travel budgets together are at most
3 m/s times the time difference. Add another 200 m for the two
position errors.

- All 34 x 24 = 816 comparisons are compatible with a constant in
  **460-988 m** under these inequalities. The strongest lower limit
  is from the fourth A and first B positions (127.0 s apart), and
  the strongest upper from the fifth A and second B (65.4 s apart).
  This interval is for a hypothetical constant. It does not bound
  the actual gap at every time or establish a feasible joint track.
- All 58 single-position omissions still allowed a constant.
  No within-tag comparison violated its speed and error budget in
  any of the twelve scenarios. Only **2 m/s and zero position
  error** forced a change (202 m). There the strongest lower bound
  came from A31 and B23, 679 s apart.
- The dive table therefore does not settle the test by itself.
  To use a changing distance for the [listener question](../../theories/current/listener-summary.md),
  obtain simultaneous positions with errors at the actual click
  times, calibrated clocks and evidence of direct paths. These
  maps identify no caller, hearing or response to another whale.

## Replay

Use Python 3.12 in a fresh environment. Keep two inputs outside the
checkout. The script checks [both file hashes](plan.md) and the
PyMuPDF version.

1. `APPENDIX` is the [separate Appendix B PDF](https://www.ffi.no/en/documents/FFI%2021_00688%20Appendix%20B%20%281%29-copy.pdf)
   from Kvadsheim et al., [FFI 21/00688](https://www.ffi.no/en/publications-archive/the-3s3-experiment-data-report-using-operational-naval-sonars-to-study-the-effects-of-continuous-active-sonar-and-source-proximity-on-sperm-whales).
   Credit the 3S field, tracking and report teams. No redistribution.
2. `ARCHIVE` is [experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1),
   [Burslem, Miller and Isojunno](https://doi.org/10.17605/osf.io/g698z),
   CC BY 4.0. We converted positions to distances using the
   [reader by @codeproger](../tagged-course/norway/table.py).

```sh
python -m pip install numpy==2.2.6 pymupdf==1.26.7
python -I experiments/horizontal-gap/test_method.py &&
python -I experiments/horizontal-gap/run.py "$APPENDIX" "$ARCHIVE"
```

Expect eight tests, a primary margin of 937.100 m and a dive spread
of 0.000 m at 3 m/s and 100 m. The [manual frame readings](plan.md#three-pairs-of-maps)
are in the program. Separate implementations reproduced all map
comparisons and the dive bounds from the same files. The eight tests
and the ten repository replay tests passed locally.
