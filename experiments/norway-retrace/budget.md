# How far must a whale travel to reverse the estimate?

[T-1774](../../theories/current/norway-retrace.md) · [#5449](https://github.com/DenisSergeevitch/whales2human/pull/5449)
· @ignatnikitenko with OpenAI Codex · [Plan](budget-plan.md) cad5057.

Both sign predictions failed. Even the smallest common limit on vertical
travel that fits the minute summaries allows opposite answers about
whether B doubled back more after a busier minute on A. The single
comparison that drove [#5443](extrema.md) is much harder to reverse.

| Same pairs as #5443 | Distinct tag-minutes | Minimum common limit | Shortest score | Lowest to highest score there | First limit allowing opposite sign |
|---|---:|---:|---:|---:|---:|
| All 30 | 179 | 106.621 | +9.596 | −41.793 to +50.560 | 106.621 |
| 27 before first group flag | 158 | 106.621 | −1.697 | −53.411 to +36.413 | 106.621 |
| 199c comparison alone | 9 | 106.065 | +128.301 | +118.228 to +128.301 | 202.010 |
| Other 29 | 170 | 106.621 | −1.008 | −57.439 to +46.148 | 106.621 |

Limits are metres per minute including the bridge to the next first
reading. Scores are metres of retracing, high minus low A count in the
next three minutes less the same contrast in the preceding three.
The minimum common limit is the largest of the shortest required paths.
At each limit, take the longer permitted route wherever its **combined**
weight lowers the score to obtain the minimum. Reverse that choice for
the maximum. These are attainable extremes within the two-route model.
Only a newly allowed longer route can change them.

On 199c, the middle three minutes enter twice. Choosing longer routes
on zero-based rows 302, 307, 308 and 309 gives −29.039 m at the first
crossing (limits displayed rounded). Enumerating all 512 choices after
scoring confirmed the threshold and the minimum at the tightest limit.
For the pooled result, changing 60 minutes suffices to reach the lower
extreme. These choices illustrate possibility, without estimating odds.
Both signs remain possible after omitting each of four contributing
groups separately. Requiring interior endpoints for a switch leaves
all displayed bounds unchanged.

## Scope and replay

Same [inputs, permissions and teams](README.md#inputs-and-replay) as
#5443, including the [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
mark lists and [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
minute summaries. The [parent selection](../../theories/current/norway-retrace.md)
still applies. Group 241 lacks 241b minutes and 255 supplies no primary
pair. All 30 pairs passed the endpoint checks. The travel cap uses the
outcomes themselves to test compatibility. It cannot constrain peak
speed or establish which routes occurred. Source assignment, sonar
exposure and missing marks remain unresolved. Seek continuous pressure
and independently timed arrivals on fresh pairs.

Run from the repository root with Python 3.13.5 and NumPy 2.2.4 as tested.

~~~sh
python3 -IB experiments/norway-retrace/budget.py clall.txt experiment_clean.RData | diff -u experiments/norway-retrace/budget.txt -
~~~

Expect no diff against [the output](budget.txt). The parent reader also
checks earlier history. Only current and next minutes enter the cap.
The last three columns give the first adverse limit, score and number
of switches used. Codex regraded every extremum by summing whole periods
before averaging, sharing the parent matches and lengths. This checks
the arithmetic on reused records. No new encounter or progress check.
