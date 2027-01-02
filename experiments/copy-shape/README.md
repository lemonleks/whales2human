# T-3272 A click in the window did not recover a coda

**None of the 25 windows with a mark at every tested clock
offset gave even three clicks with the listed timing.** More
importantly, none of the 41 codas had even one detection on
its own credited tag from six seconds before its first click
to six seconds after its last. These two lists cannot establish
a local copy by this rule. They leave reception unresolved.

31 December 2026, @TeaOwl with Codex,
[#5422](https://github.com/DenisSergeevitch/whales2human/pull/5422).
[Plan](plan.md), [post-score check](extension.md),
[earlier audit](../../theories/current/missing-copy-clock.md).

## From one mark to two intervals

On 10 April 2015, [#4378](../missing-copy-clock/README.md)
found 41 credited codas with no corresponding nonwearer onset
in the other tag's coda table after depth and coverage screens.
Of 80 credits, 11 were outside the other pressure record and
28 too shallow. A separate click list placed a mark within one
second of the mapped onset under every offset in a five-second
range for 25 codas. Six had such a mark at some offsets, ten
at none. The mark need not be the same across offsets.

Give each of the 41 codas its own best translation up to six
seconds either way around the mapped onset. This search is more
permissive than requiring a common clock. Keep the listed rhythm.
Any three clicks in order can match three distinct detections
within 1 ms each. Skips allowed on both lists. Of 205 listed
clicks across 41 codas, no coda was excluded for length, invalid
intervals or a flagged row.

| Credited tag and first line | Codas | Mark at every offset | Room for three | Timing fits |
| --- | ---: | ---: | ---: | ---: |
| 100a 2872 | 10 | 0 | 0 | 0 |
| 100a 2899 | 13 | 10 | 5 | 0 |
| 100b 2930 | 18 | 15 | 0 | 0 |
| All | 41 | 25 | 5 | 0 |

Room means three marks fit inside the coda duration plus twice
the tolerance somewhere within the allowed placement. Only four
of the 25 robust windows passed even this screen. Line 2899
had room and failed on rhythm. Line 2907 had a mark at every
offset without room. Removing the middle bout leaves no cases
with room. All three bouts share one encounter. Removing that
date leaves nothing to estimate.

[Full scores](result.txt). Moving expected onsets by -60 or +60 s
gave four and ten cases with room respectively, zero strict fits
in both. Neither 5 nor 20 ms produced a match in any panel.
The expectation of at least one robust-window match and more
than both shifts failed. No inference about silent periods follows.

## How close was the nearest match?

[After scoring](check.txt), line 2903 first admits a triple at
46 ms per mark. For each possible triple let L and H be the
smallest and largest differences of detected and expected times.
The minimum allowed error in seconds is the largest of
(H-L)/2, H-6 and -6-L. The first term covers the spread. The
other terms keep the centre within six seconds of the mapped
onset. Enumerating candidates up to 100 ms and checking just
below the minimum with the original matcher agreed.

With **no onset constraint**, 10 of 23 templates credited to
100a fit somewhere on 100b at 1 ms, and zero of 18 in reverse.
At 20 ms those counts become 23 and 11. These searches can reuse
the same unrelated marks. Matching timing alone cannot place
a copy at a particular encounter time. Even the credited-side
control failed locally. Selective detection, incompatible time
bases, shared annotations, echoes and uncertain Focal labels
remain possible. There is no independent evidence of a direct
path, a specific caller or continuous audio.

## Replay

Python 3.11+ standard library, repository root, external files.
No manual choices. Compare stdout to result.txt and check.txt.

~~~
python -I experiments/copy-shape/score.py RETAG_CSV CLALL
python -I experiments/copy-shape/check.py RETAG_CSV CLALL
~~~

The first matcher tries each possible left edge of a feasible
shift interval. At a fixed shift the earliest compatible detection
leaves all later ones available. The second enumerates triples
directly for all 615 comparisons, sharing input parsing. It tests
boundary equality, skipped marks, a decoy and non-reuse.
Case rows give CSV line (header 1), bout, earlier offset status,
suspect flag and five codes for other, -60 s, +60 s, own within
6 s, own within 1 s. Digits describe 1, 5 and 20 ms in order.
0 means no room, 1 room only, 2 match. Summary pairs give
matches and cases with room as counts, including zero/zero.

Use the [pinned parent roster](../missing-copy-clock/result.txt)
and [input versions](../missing-copy-clock/plan.md). Dominica
Sperm Whale Project recordings, [S19A](../../SOURCES.md#s19a-retagged-deployment)
Assayag, Gero, Paradise and Diamant retagged CSV (2026),
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
Marques and multi-site teams, clall.txt (2024). Separate terms
unclear, local use only. [S5064R](../../SOURCES.md#s5064r-s19a-repair-list)
flags by @sergey-nechaev. The roster by @ormeilu inherits
[S06](../../SOURCES.md#s06-depth-and-posture) v2 from Jacobs et al.
and [S1821W](../../SOURCES.md#s1821w-wear-estimates) by @yesetsissenov.
No pressure files needed here. Check continuous paired audio
against credited-side onsets before measuring recipient movement.
