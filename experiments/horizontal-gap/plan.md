# Did the horizontal gap change between the two tagged whales?

T-401 follow-up by @ivanbaluta, 28 December 2026. Exploratory audit.
One encounter off Norway, sw19_241a (A) and sw19_241b (B), 29-30
August 2019. Keep all views, including the night, together.

On this same pair [#4406](https://github.com/DenisSergeevitch/whales2human/pull/4406)
held the horizontal component fixed while varying depth. If the
horizontal distance also changed, the two mapped tracks might rule
out **every** common distance across sessions without fitting any
whale click delays. [T-401](../../theories/failed/norway-pair-separation.md)
found growing lower bounds (0.52, 1.12, 2.04 km) from ship distances.
Changing lower bounds alone cannot rule out a large constant gap.
See also [#3861](https://github.com/DenisSergeevitch/whales2human/pull/3861)
and the [listener guide](../../theories/current/listener-summary.md).

I have seen the six maps, their axes and red palette, the dive
midpoint times and field coverage, and the earlier timing results.
No numerical pairing of the two tracks yet. This tests the geometry
of published reconstructions. Neither GPS accuracy nor independence
from sonar ranging is established. No prediction time, caller,
recipient, behavior, time of flight, training or held-out encounter.
No translation check can pass here.

## Three pairs of maps

Use Kvadsheim et al., FFI 21/00688, section 2.5, the experiment list
and Appendix B.1 (PDF pages 17, 19, 37), and the separate [S300F
plots](../../SOURCES.md#s300f-norwegian-depth-plots). Verify the
appendix SHA-256
`2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19`.
No redistribution. B.1 ties red to the end of exposure. Take all
three common sessions in order, whale-only maps to exclude the
vessel. Check the UTC axes on the following pages match each other.
There is an hour of context on each side. Do not turn hue into a
clock or use the magenta start symbol.

Render RGB with PyMuPDF 1.26.7 at two pixels per PDF point, no alpha.
Map the following frame lines to the outer labeled ticks by separate
linear scales. Pixel indices start at zero at top left. The last four
columns are ticks in thousandths of a degree relative to a common
local origin (leftmost longitude tick on page 192 and bottom latitude
tick on page 186). This avoids printing track coordinates.

| Session | Page | Left | Right | Top | Bottom | W | E | N | S |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 A | 186 | 154 | 878 | 112 | 1344 | 470 | 570 | 60 | 0 |
| 1 B | 199 | 124 | 863 | 278 | 1178 | 460 | 600 | 60 | 0 |
| 2 A | 189 | 130 | 903 | 270 | 1186 | 360 | 480 | 100 | 50 |
| 2 B | 202 | 130 | 903 | 177 | 1278 | 360 | 480 | 110 | 50 |
| 3 A | 192 | 130 | 903 | 490 | 965 | 0 | 140 | 230 | 200 |
| 3 B | 205 | 124 | 863 | 463 | 992 | 40 | 160 | 225 | 195 |

For all distances use a local plane, 111200 m per degree latitude
and that times cos(69.45 degrees) per degree longitude. Within each
frame inclusive take **all** pixels with R >= 100, G <= 20, B <= 20.
Enclose them in an axis-aligned rectangle, padding each extreme by
two pixels for frame reading. Require at least 20 pixels per map or
abstain on this test. Report counts, widths, heights and distance
between box centers. A center is a descriptive proxy only.

Allow any point in A's box to pair with any point in B's. Get the
minimum by the gaps on each axis (zero if overlapping) and maximum
by farthest corners. For each map allow an additional radial error
e. Subtract 2e from the minimum (floor at zero) and add 2e to the
maximum. This includes any mismatching of times inside the red bands
provided both end positions are inside the expanded boxes.

**Primary test.** At e = 100 m per whale, is the third lower bound
strictly above the first upper bound? Use this scale as in the
[ship timing challenge](../click-imprint/pings.md), not as a known
accuracy. A miss retires this directional rule. Also compare all
three intervals with the 556.879 and 683.362 m fits in #4406.
Report the positive part of largest lower minus smallest upper
(minimum spread), the smallest e admitting a common constant at
zero initial allowance (unexpanded spread / 4), and the result
after dropping each session. Repeat at e = 0, 250 and 500 m.
At 100 m repeat with R >= 120 and G,B <= 5, then R >= 80 and
G,B <= 60 with five pixels of padding for the latter. Keep the
20-pixel rule. Do not treat pixels as independent observations.

## Can a separate table resolve changes between the maps?

Use Burslem, Miller and Isojunno, [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
v1, CC BY 4.0. Verify SHA-256
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
Use the [T-3847 reader](../tagged-course/norway/table.py) on dtab
at byte 684560657 after gzip decompression. Read Deploy, mid_time,
Startcue_UTC, Endcue_UTC, Lat, Lon and latlon_class. Keep every
finite midpoint position on these tags, in UTC order, requiring
distinct times within tag and midpoint within 0.001 s of the mean
of the endpoints. Report exclusions and class codes. Treat Lat and
Lon as estimated positions at mid_time, never as verified fixes.
Cross-check A against mtab_all (byte 177151528, same Deploy, linear
interpolation of finite Lat and Lon at datetime bracketing mid_time,
exact hit allowed, gap at most 61 s). Give coverage, median and
maximum distance. Check B coverage too.

For every A and B midpoint pair a,b with horizontal distance D use
[D - v|a-b| - 2e, D + v|a-b| + 2e], lower truncated at zero.
This covers simultaneous distance at any time between them if
each animal can move at most v m/s and position errors are <= e.
Use v = 3 m/s per whale (the 6 m/s relative scenario in #3861)
and e = 100 m per position. Check each tag against itself first:
if any two positions are farther apart than v times elapsed seconds
plus 2e, flag this scenario as internally inconsistent and abstain
from interpreting its spread. Also run v = 2, 3, 5 m/s crossed with
e = 0, 100, 250, 500 m. These are stress tests.

Report pair count, strongest lower and upper constraints, their
one-based time ranks and time gaps, minimum spread as above and
sensitivity to removing each single midpoint at the nominal setting.
Require two usable points on each tag. A zero spread means only
that these inequalities do not exclude a constant. No interpolation
between dives for this test. The two products may share processing.
Neither can rescue the other's failure. Independently recalculate
the map distances and the table constraints. Publish no tracks.

Python 3.12, NumPy 2.2.6 and PyMuPDF 1.26.7. From the repository root:

```sh
python -I experiments/horizontal-gap/test_method.py &&
python -I experiments/horizontal-gap/run.py "$APPENDIX" "$ARCHIVE"
```
