# T-1774 | Does vertical retracing follow a busier minute on another tag?

**Inconclusive.** Continuous pressure gave 54 matched comparisons
on five Dominica deployments. Only two of four recording blocks reached
ten comparisons. The [plan](../../experiments/partner-retrace/plan.md)
required three such blocks. Average change was +0.314 m against a
prediction of at least +1 m.

The [original test](vertical-retrace.md) used depths near listed clicks
on four other dates. It found -1.00 m with limited coverage. Here we
use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
for marks and [S06](../../SOURCES.md#s06-depth-and-posture) for depth
even during gaps. These dates were used in [#3849](../../experiments/clicks-and-rise/plan.md)
for longer rises. This exploratory transfer changes measurement,
eligibility and dates together.

## What moved?

A 10 m descent followed by a 10 m ascent retraces 10 m. Take the
smaller of total ascent and descent over three 20 s steps. Compare two
minutes in the same two click bouts with similar depth, net movement
and B count but at least ten more marks on A in one minute.
Subtract the quieter case from the busier one. The score is the next
minute's contrast minus the contrast already present during counting.

| Deployment | Complete / positive | B bouts | Current m | Next m | Score m | With future marks |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 7 / 3 | 5 | 1.332 | 2.175 | +0.843 | 7 |
| 2015-03-02 | 13 / 4 | 7 | -1.259 | 0.491 | +1.749 | 9 |
| 2015-03-19 | 7 / 2 | 4 | -1.474 | -4.122 | -2.648 | 7 |
| 2015-03-31 | 16 / 9 | 9 | -0.955 | -1.423 | -0.468 | 11 |
| 2015-04-01 | 11 / 7 | 9 | -1.353 | 0.739 | +2.092 | 9 |

With equal date weights B actually retraced **1.934 m after the
busier minute versus 2.362 m after the quieter one**. The positive
score reflects a narrowing deficit, from -0.742 to -0.428 m.
The contrast a minute before counting was -0.921 m. On March 19,
B tag 078a at seconds 16440 versus 16560 had zero concurrent
difference and then retraced 18.49 m less after the busier minute.

## What would disappear without continuous pressure?

Of 2,100 directed grid times, 601 met the history, pressure and depth
screens. Possible copies removed 41, leaving 560 issues. Of those, 450
remained unpaired. One of 55 matches lacked complete follow-up on the
lower-count side on April 1. Only 43 of the remaining 54 had recent
B marks at every future tick on both sides. Conditioning on those
43 raises the score to +0.617 m. On March 2 the nine retained matches
gave +3.34 m and the four excluded gave -1.83 m. This diagnostic uses
future information and cannot establish why a mark is missing.

## Checks and unresolved question

* Group March 31 with April 1 across midnight. Giving each block equal
  weight gives +0.189 m. Omit one block at a time and the equal-date
  score ranges from -0.045 to +1.054 m. Seven of 16 block sign changes
  including the observed configuration reached the observed sum.
  This assumes symmetry for illustration. Whales and prey can recur.
* Adding -60 or +60 s to A and rematching gave +0.156 and -1.172 m.
  Displacing A by -300 or +300 s gave -2.934 and -0.098 m.
  Retaining rapid runs gave +0.266 m. A wider copy screen gave +0.232 m.
* List counts cannot distinguish increased production from better
  detection. Some 119b dives have [missing clicks](../../experiments/click-gaps/README.md).
  No silence is inferred. Echoes, shared marks and shared dive stage
  remain plausible. Timing precision in the files cannot resolve drift,
  direct paths, propagation delay or what B heard.

Can verified arrivals precede a new turn when the same matched test
has enough independent blocks? Seek fresh synchronized pressure and
dual audio, verify attachments and check for turns before the earliest
possible arrival. [Replay and credit](../../experiments/partner-retrace/README.md)
and [full results including all 29 nonpositive cases](../../experiments/partner-retrace/results.txt).
