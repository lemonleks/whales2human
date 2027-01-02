# Plan · Compare coda duration at matched depths on opposite dive legs

T-1339 follow-up · @SeiOkami · 2026-12-22 · exploratory reuse

[T-1339](../../theories/current/pressure-tempo.md) found an inconclusive
average depth slope and a positive post hoc slope for `1+1+3`. Diving
behavior changes with depth. If the same wearer's marked `1+1+3` codas
differ in duration between descent and ascent at nearly the same depth
and absolute vertical speed, a common static depth effect is insufficient
for that contrast. We have no directional prediction about which leg is
longer. [#1155](../../theories/current/matched-phase.md) matched depth
for spectral labels and found only two pairs. The present endpoint is
the timing of the five clicks. [W02](../../discoveries/dive.md) predicts
dive duration, a different endpoint.

## Recordings and eligibility

Use the `Focal = 1` five-click `1+1+3` marks, times and durations
from the same [S19A](../../SOURCES.md#s19a-retagged-deployment) revision
as T-1339 (SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).
Apply its disputed-wearer exclusion with the full mark table before
subsetting. Use [S06 v2](../../SOURCES.md#s06-depth-and-posture)
`p` and `fs`, verifying the [sensor hashes](../dive-depth.sha256).
The fixed panel is the 12 locally available overlapping tags from
[#1353](../../theories/failed/turn-allocation.md):

| Date | Tag | Date | Tag |
| --- | --- | --- | --- |
| 2014-04-16 | sw106a | 2015-03-31 | sw090b |
| 2014-04-24 | sw114b | 2015-04-07 | sw097a |
| 2014-04-29 | sw119b | 2015-04-10 | sw100b |
| 2015-03-02 | sw061b | 2016-04-12 | sw103a |
| 2015-03-19 | sw078a | 2016-04-24 | sw115b |
| 2015-03-26 | sw085a | 2016-05-13 | sw134a |

The T-1339 primary dates 2015-04-01 and 2016-05-12 are outside this
panel. Our panel includes 2014-04-29 and 2016-04-24, which were absent
from the T-1339 primary strata. All views of one date stay together. There is no
reserve or second dataset. The published T-1339 slopes, tag and rhythm
counts, and prior reports of limited opposite-leg overlap were known
before this plan. Matched durations had not been compared. The open
ending and motion, dive initiation, descent speed and vowel studies
(#1404, #1442, #1405, #356 and #597) address different endpoints.

Truncate pressure at [W02](../dive.py)'s suspected release flags
minus 30 s for tags with flags. A usable dive is the interval between
runs of at least 30 s at depth at most 5 m, with maximum depth at least
30 m and complete qualifying surface runs on both ends. Exclude
incomplete coverage, malformed marks, disputed wearer copies and
calls ending outside coverage. Depth is the trailing five-sample median
at `floor(fs * TsTo)`, in [5, 100] m. Label descent or ascent when
the 10 s and 30 s prior net depth rates are both at least +0.10 m/s
or both at most −0.10 m/s, respectively. Abstain otherwise. Use the
whole pressure trace only to establish an observational grouping into
dives. The motion features come from at or before the first click.
The last click makes duration available. This has zero forecast
horizon and measures a caller association. No recipient is identified
and no arrival-time inference is made.

## Comparison and decision

A candidate pair contains one mark per direction, from one tag and
dive, within 2 m of onset depth and 0.25 m/s in absolute 10 s vertical
speed. Use disjoint pairs, maximizing the number and then minimizing
the sum of depth gap divided by 2 m plus speed gap divided by 0.25 m/s.
Sort by input row for deterministic ties. Durations never enter pairing.
The pair score is ascent minus descent in log duration, relative to
the equal-duration prediction at matched depth. Average pairs within
each represented dive, dives within date and then dates equally.
Give the 95% t interval across dates and the leave-largest-date-out
mean (largest by matched pair count, earliest date breaks ties).

Require at least 20 pairs on at least four dates for a primary duration
verdict. Below either floor report a support gap and both leg marginals,
dive counts, and disjoint pair capacity before matching depth, after
matching depth and after matching both features. Report all date scores
and preserve row-level exclusions and pair membership for private
verification. With enough support, an interval entirely above +ln(1.05)
or below −ln(1.05) and the same sign without the largest date supports a
material difference. An interval wholly within these bounds counts
against a material difference in this panel. Other outcomes are
inconclusive. A surviving contrast does not determine whether caller
activity, acoustic production or marking caused it. Tag pressure is a
proxy for depth and is not a measurement of the air in the head.

## Replay

From the checkout, with the original inputs stored externally and one
numerical thread, run the scorer and independent support checker.

```sh
python3 -IB experiments/matched-dive-tempo/score.py "$D/S19A.csv" "$D/S06" "$D/matched-dive-tempo"
python3 -IB experiments/matched-dive-tempo/check.py "$D/S19A.csv" "$D/S06" "$D/matched-dive-tempo"
```

Only aggregates enter the contribution. The marks and private row
audit are held separately under the original source terms.
