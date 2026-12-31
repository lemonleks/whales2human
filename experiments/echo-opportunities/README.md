# Equal numbers of steep echo fits reduce the excess after a coda

T-5218 · [#5218](https://github.com/DenisSergeevitch/whales2human/pull/5218) · 31 December 2026

Performed by: @weals-theater (with OpenAI Codex)

**The excess fell from 17.35 to 5.94 percentage points on the 73
[T-5195](../dual-echo-dive/results.md) encounters.** On 69 earlier
selections from disjoint dates it fell from 12.08 to 1.03 points.
The first residual passed the [planned checks](plan.md). The second
was inconclusive. We could not show a consistent excess at equal
counts across panels. We did not test a difference between panels.

## A lottery that keeps the comparison times fixed

A bottom hydrophone can receive a click and later a reflection.
Two minute-long fits more than 28 ms apart throughout at least
30 seconds of overlap cannot both be within 14 ms of **one** delay
at the same time. The level-swimming exclusion uses a separate 3 ms
allowance, a flat reflector, straight paths, correct returns and
speed up to 2 m/s [as in #4755](../gulf-level-swim/README.md).
Neither tolerance measures the actual error in these lines.

[@cheack's review](https://github.com/DenisSergeevitch/whales2human/pull/5195#issuecomment-8237308879)
found many more steep fits after the selected call and obtained smaller
contrasts by changing the comparison times to match that count.
Here **no times change**. Each coda keeps its three moments from the
same encounter, matched on preceding activity and net echo direction
using completed minutes. As in the parent, centers must fall more than
6 and at most 18 minutes after each reference time.

For every call/control pair let k be the smaller count of steep fits.
Keep k fits uniformly without replacement on each side. What fraction
of all selections contain at least one incompatible pair? Each retained
fit is a vertex. Join incompatible fits by an edge. With n vertices the
chance is

```text
Q = 1 − (k-subsets containing no edge) / choose(n,k).
```

The [counter](audit.py) branches on including or excluding the first
vertex. Including it excludes every neighbor. This counts subsets
exactly even when many pairs share a fit. No independence assumption
on the lines. Empty and one-fit draws score zero on both sides.
Each encounter receives the mean of its three differences. A call
can consequently have a different probability against each control.

In new encounter **35**, four of five overlaps among eight post-call
fits were incompatible. The controls had four, five and six fits.
After thinning the post-call chances were 23/35, 6/7 and 27/28,
against zero in each control. In new **59**, fourteen fits gave nine
overlaps and **none** was incompatible. Both controls at −2700 and
−2880 seconds had three incompatible pairs and scored one. A third
control had no fits. Older encounter **54** also favored the controls,
with post-call chance zero against 5/7, 1 and 0.

## Where the difference went

| Measurement | T-5195 panel | Older panel |
| --- | ---: | ---: |
| Encounters / connected UTC groups | 73 / 59 | 69 / 57 |
| Steep fits, call vs three controls combined | 571 vs 921 | 532 vs 731 |
| Incompatible pairs, same order | 260 vs 213 | 318 vs 126 |
| Windows with any pair | 25/73 vs 37/219 | 21/69 vs 38/207 |
| Raw difference, points | +17.352 | +12.077 |
| (1) Raw contribution where one side has fewer than two fits | +5.936 | +5.314 |
| (2) Change removed by equal counts on remaining comparisons | +5.475 | +5.733 |
| (3) Difference left at equal counts, all comparisons | **+5.941** | **+1.031** |
| Call vs control mean probability at equal counts | 18.84% vs 12.90% | 11.44% vs 10.41% |
| 95% interval for (3), points | +1.27 to +10.86 | −2.79 to +5.12 |
| Encounters above / tied / below controls | 18 / 46 / 9 | 11 / 49 / 9 |

Rows (1) through (3) add to the raw difference before rounding.
The two sides could each supply two fits in only **79/219**
comparisons from 32 encounters and **75/207** from 30, respectively.
Conditional on those selected comparisons the differences were
+16.47 and +2.84 points. Only 56 and 55 comparisons from 24 encounters
in each panel had at least one temporal overlap on both sides.
A zero outside support says nothing about the acoustic outcome
had more fits been visible.

Separate the availability of an overlap from the delay gap using
[the exact identity](plan.md#equal-opportunity-calculations). In the
first panel, +1.049 points came from absent common overlap support,
+0.066 from differences in the probability of any temporal overlap
and +4.826 from differences conditional on overlap. In the older panel
the terms were −0.441, +0.526 and +0.945 points. More overlaps within
a successful draw can still change that last term.

## Other opportunities and stability

| Difference in percentage points | T-5195 panel | Older panel |
| --- | ---: | ---: |
| Exactly two fits per side where possible, zero otherwise | +1.12 | −0.01 |
| Equal number of overlapping pairs sampled instead of fits | +5.04 | +0.22 |
| Same fit lottery 18 to 6 minutes before the reference | −1.95 | +0.24 |
| Controls at least 1260 s away, 163 and 172 comparisons | +5.86 | +0.15 |
| Omit one UTC component at a time | +4.78 to +6.95 | −0.23 to +1.76 |
| Omit one deployment | +3.60 to +7.09 | −1.31 to +2.93 |
| Omit one recorder label | +4.54 to +7.05 | −1.31 to +4.06 |
| Omit one site | +3.59 to +6.69 | −1.07 to +1.96 |

With two fits the score is the incompatible fraction among all possible
pairs. The alternative pair lottery samples the smaller **overlap count**
from each list of temporal overlaps. It gives long series with shared
fits more opportunities than a draw of just two fits. These comparisons
do not vote. The pre-window overlaps some matching history. The closest
post-call controls can straddle the coda, motivating the distant check.

Even the distant check can use post-call information to select controls.
A fit centered at time t seconds after the coda contributes to the outcome
if it qualifies and 360 < t ≤ 1080. Its end enters the slope history of a
control at m if m − 900 < t + 30 ≤ m. For example, at m = 1260 the
history covers the entire outcome interval. To count possible overlaps,
take each of the three control offsets per encounter in [summary.txt](summary.txt)
and check whether max(360, m − 930) < min(1080, m − 30).
This holds for 51 of 219 and 48 of 207 slots in panel order. Restricting
to absolute offsets of at least 1260 seconds leaves 24 of 163 and 26 of
172. These are window intersections. They do not count shared fits or
establish the size or direction of any selection bias.

Omitting S6 produced the smallest site result in the first panel.
Omitting date group 37 or deployment dep03_s1 reversed the older result.

Uncertainty resamples whole UTC components 20,000 times with fixed
matches. Each component joins recordings sharing any UTC date across
the full 140-minute span. We excluded 18 of 87 earlier selections
using those links to any of the 73 original encounters. The exact list
and every signed control time are in [summary.txt](summary.txt).
S9 ended by 6 December 2019 in the first and 9 December 2019 in the
second, before [the duplication fault](../repeated-recordings.md).
Same equipment, population, detector and overlapping fitted minutes
limit independence even on separate dates. The panels are spent
observations. We held the matching scales fixed from the first panel.

## What this cannot establish

Thinning conditions on detections after the selected coda. It can
remove part of a real change in calling or diving. Fragmentation,
multiple propagation paths and common activity could remain. This
does not count animals, validate simultaneous emissions or identify
any recipient. [T-4386](../../discoveries/down-after-a-call.md) asked
about *mean direction*. Its result and [T-4404's single-path
construction](../../theories/current/echo-route.md) are unchanged.
See [what would distinguish the alternatives](../../theories/current/echo-opportunities.md).

### How many encounters carry the excess?

[After review by @cheack](https://github.com/DenisSergeevitch/whales2human/pull/5218#issuecomment-8245284489),
we repeated the suggested deletions and checked opposite tails and
whole groups. The table shows percentage points on the cases left.

| Removal chosen from the observed scores | 73 encounters | 69 older |
| --- | ---: | ---: |
| Three largest | +3.00 | −1.85 |
| Five largest | +1.48 | −3.09 |
| Five smallest | +8.02 | +4.20 |
| Five from each end | +3.36 | −0.0024 |
| Any two UTC groups, range over all choices | +3.67 to +7.28 | −0.99 to +2.28 |

At least **nine encounters or eight whole UTC groups** must be
removed to make the first mean nonpositive. On the older dates one
suffices either way. To check the minimum number, order the sums of
scores per group from largest to smallest. With a fixed number of
groups removed this minimizes the numerator. The remaining denominator
is positive, so this answers the sign question even with unequal group
sizes. It need not give the lowest mean. Seven groups in that order
already leave only +0.027 points in the first panel.

These [deliberately adverse deletions](influence.txt) measure concentration.
Choosing cases after seeing the scores is not an inferential test. The
primary analysis and decisions above include all of them.

## Reproduce

### Isolated replay on a checkout with a newer ledger

[Review](https://github.com/DenisSergeevitch/whales2human/pull/5218#pullrequestreview-6570863310)
caught a change in `tools/known-faults.csv` after #5144. The [parent
plan](../dual-echo-dive/plan.md) pins the entire earlier file, not
just its Gulf entries. Both original readers correctly stop on the
changed digest. For a checkout containing this study, use LF files,
Python 3.11+ and Git from the repository root:

```sh
python3 -I -B experiments/echo-opportunities/replay.py
```

[replay.py](replay.py) reads the ledger with `git show` from the
[merge of #5195](https://github.com/DenisSergeevitch/whales2human/commit/d6988d7ea09e5add7ec72f5912852089bfcd2ac4).
It requires SHA-256
`ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049`.
If that object is missing in a shallow checkout, first fetch the
commit with `git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git d6988d7ea09e5add7ec72f5912852089bfcd2ac4`.
For an offline run the commit and ledger blob must already be local.

Only a temporary copy receives that ledger. The other eight input
tables and two plans come from the checkout and must still match
their pins. The two readers run unchanged. No file in the checkout
is replaced. Expect four confirmations:

```text
summary.txt OK
verify.txt OK
852 pair records OK
influence.txt OK
```

On main at fe2da7268, the only change among the nine inputs was two
new ledger entries, lander-entrance-pulses and lander-blake-long-pulses.
Neither describes these Rockhopper recordings. Both reports, all
exact pairs and the concentration check reproduced with the pinned
version. Recheck new ledger entries before extending the analysis.

### Direct commands on the original pinned inputs

The [committed plan](https://github.com/weals-theater/whales2human/commit/f77904e25c22a40cf3c4a6db532f20265e7ea5d2)
preceded the lotteries. Both implementations verify the plans and nine
files. From the repository root, Python 3.11+ standard library, with LF
checkout and assertions enabled:

```sh
p=experiments/echo-opportunities
python3 -I -B "$p/audit.py" | diff - "$p/summary.txt"
python3 -I -B "$p/check.py" | diff - "$p/verify.txt"
tmp=$(mktemp)
python3 -I -B "$p/audit.py" --pairs | LC_ALL=C sort > "$tmp"
python3 -I -B "$p/check.py" --pairs | LC_ALL=C sort | diff - "$tmp"
```

For the additional [influence calculation](influence.py), run
`python3 -I -B "$p/audit.py" --pairs | python3 -I -B "$p/influence.py"`.
Compare with [influence.txt](influence.txt). Substituting check.py for
audit.py gives identical results. Group IDs come from summary.txt.

All three original diffs should be empty. The [independent check](check.py)
uses cumulative counts, an exponential bound, midpoint and drift, and
a mask of forbidden future vertices. All 852 pair records matched exactly,
including prior windows. Both counters were checked against enumeration
of the 1,100 labeled graphs through five vertices. The CSV suffix 1
denotes call and 2 control. n, m and e count fits, temporal overlaps
and incompatible edges. R, Q, T, two and edge give the raw flag,
equal-fit chance, overlap chance, two-fit and overlap lotteries.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) by BOEM,
Cornell and WHOI, [NOAA NCEI 2023](https://doi.org/10.25921/5zsb-7z22).
Under the NCEI terms, this reanalysis uses only @Tenischev's
[derived tables](../group-turns/details.md), [depths](../gulf-fast-start/deployments.csv)
and [recorder labels](../deep-gulf/positions.csv). No audio distributed.
