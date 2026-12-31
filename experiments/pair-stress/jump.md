# What would it take to keep the first click?

T-5051 · 30 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**One change in clock correction can rescue the first match.**
But if we require the whole 15-click series to correspond in order,
at 20 m it must fall in the **152.65 ms between the first two B
marks** and add at least **193.706665 ms** (rounded). Starting
with the second A mark still works with one constant offset.
The calculation cannot establish whether a change happened.

[Single-anchor plan](https://github.com/weals-theater/whales2human/blob/6405b5352242c8459d91eb6a640fbc8d1b703955/experiments/pair-stress/jump-plan.md)
· [All-mark plan after that score](https://github.com/weals-theater/whales2human/blob/a9603ebede40dacbef61ed7cc2b615e54ed77eb1/experiments/pair-stress/order-plan.md)
· [Original offset screen](offset.md) · [Earlier excerpts](offset_early.md)

## Two different questions

Use the 16 A marks on S19A line 2164 and 15 B marks on 2452, indexed
from zero. Remove A lines 2164 and 2165 and every part of B line 2452
from calibration. Require each of 43 other B rows to have at least one
possible marked A partner, allowing reuse. These are weak conditions.
We do not know that any particular background row shares a direct
arrival. Both repairs describe the same encounter on 31 March 2015.

Keep the [direct-path bound and clock error](offset.md#a-necessary-condition-independent-of-the-disputed-rows).
The primary screen uses 20 m, 50 ppm drift and 0.5 ms error per
recorded mark. For a printed B time y, let the correction taking it
to A time be u + g(y) on the B0 side and v + g(y) across a single
cut. The smooth part g vanishes at B0 and changes by at most r
times the elapsed time. Cut only between distinct printed times.
Allow a change of either sign up to 500 ms without requiring time
order after correction. We assume timing uncertainty does not change
segment membership. A reset that loses acquisition order, as in
[T-5119](https://github.com/DenisSergeevitch/whales2human/pull/5119),
can lie outside this model.

| What must match in addition to the 43 rows? | Any internal cut, feasible / tested | No row split, feasible / tested | Least absolute change, ms |
| --- | ---: | ---: | ---: |
| A1/B0 alone | 301 / 301 | 27 / 27 | 0 |
| A0/B0 alone | 166 / 301 | 11 / 27 | 183.706363 |
| All 15, leaving A0 out | 301 / 301 | 27 / 27 | 0 |
| All 15, leaving A1 out | 1 / 301 | 0 / 27 | 193.706665 |
| All 15, leaving any one of A2…15 out | 0 / 301 each | 0 / 27 each | Infeasible |

All counts use closed intervals. A zero change also works without
a cut. A cut is a gap in the ordered list of distinct B times.
Counting gaps gives no probability of a clock fault. For the last
three rows we restrict attention to all order-preserving matches
of the 15 B marks to 15 of those 16 A marks. Other missing marks,
off-row partners, exchanges of order and extra sources are outside
this comparison.

## Why the full series pins down the gap

This short check was derived **after** enumeration. Write h =
20,000/1,495 + (2 + r)/2 ms, with r = 50/1,000,000. For an edge
(x, y) the permitted correction at y is within h of x − y.
With A0/B0 and A2/B1 the required centers differ by 222.4702 ms.
The first B gap is 152.65 ms. The correction change across it
therefore needs at least

    222.4702 − 2h − r × 152.65 = 23167317093 / 119600000 ms.

The full screen attains this bound. Take u = 1,449,468.777951421 ms
and v = 1,449,662.484616079 ms (rounded), cut after B0 and use
g(y) = r(y − y0). The resulting clock preserves order. Direct
substitution of the [exact values](order.txt) passes all 15 edges
and all 43 row tests with this **one common slope**. At the same
offsets, zero and −50 ppm each pass only 13 of the 15. With two
constants refitted, +193.714347 ms suffices.

If A2 or a later mark is omitted, the first center change is
69.8202 ms and the next is at least 68.9667 ms. Both exceed the
two half-widths plus allowed drift even at 40 m. One change cannot
bridge both gaps. If A0 is omitted, the [earlier constant solution](offset.md)
passes everything. The leftmost projected offset at 50 ppm for this
omission need not admit a common slope. The zero-drift solution is
the witness.

## How the conclusion changes

| Spacing | Drift ppm | No-step rows with A0/B0 | A0/B0 alone, least ms | All 15, omit A1, least ms | Feasible omissions allowing a split |
| --- | ---: | ---: | ---: | ---: | --- |
| 20 m | 0 | 30 | 187.975347 | 193.714347 | A0, A1 |
| 20 m | 50 | 37 | 183.706363 | 193.706665 | A0, A1 |
| 20 m | 200 | 39 | 177.279082 | 193.683617 | A0, A1 |
| 40 m | 50 | 41 | 156.950510 | 166.950812 | A0, A1 |
| 100 m | 50 | 43 | 0 | 86.683253 | A0…15 |
| 20 m, neighbour veto | 50 | 36 | 183.706363 | 193.706665 | A0, A1 |

Both repairs agree. Keeping all rows intact leaves only omission
of A0 in the full-series comparison at **every** setting, including
100 m. The earlier 100 m tie concerns **one** target edge. The veto
removes calibration marks within 1 ms of another row on the same
tag. Its cut counts are in the [single-anchor output](jump.txt).
With A1/B0 alone all 43 are possible without a change on the grid.

For the single A0/B0 anchor, the primary projected minimum can be
attained with a cut 35.2598184 to 38.7915 s after B0 without
splitting any row. Requiring the entire target removes that option.
Even granting unlimited change and every row across the cut a free
vote, a cut before B0 allows at most 37 at primary settings. After
B0 this ceiling is 43. Two changes isolating B0 also allow all 43,
using a correction of 1,449,454.4 ms on B0 and 1,449,662.633774 ms
elsewhere. The two adjacent corrected gaps stay positive. This
last control tests a single target anchor.

## Method and limits

For each possible cut form row unions of the projected [intervals](offset.md)
in u and v separately. Partition the allowed u interval at all
contacts, including singleton endpoints. On each piece intersect the
v unions for all rows missing on the u side. Require every assigned
target edge on its respective side. The distance between the two
remaining sets is the smallest absolute step for that piece. At
the ends of an open piece the votes can only increase. The separate
endpoint check uses bit sets of admissible contacts on the two axes.
For a fixed choice of contacts the feasible region before the step
limit is a closed rectangle. Its closest approach to the diagonal
is attained at endpoints or on the diagonal itself.

Except where a slope or constants are checked, counts at nonzero
drift are upper bounds on support and minima are lower bounds on
required change. Even a successful linear clock checks timing
inequalities only. No path, source assignment, hearing or response
is established. In particular, an offset jump is an alternative
explanation, not evidence of a recorder failure.

**A way to distinguish the explanations.** Check sample continuity,
independent time anchors and direct peaks on the native channels of
sw15_090a and sw15_090b, especially between B0 and B1. For a holder
of the recordings, useful windows on the separate TsTo clocks are
[29068, 29088) and [27618, 27638) seconds respectively, including
neighbouring rows. Check the sample-to-TsTo mapping before extraction.
The [S06 v2 file listing](https://data.mendeley.com/datasets/msvscjgtfp/2)
has posture files for these tags. Its 30 WAV filenames date to
13 April 2018. We found no independent waveform for these target
marks in the checked catalogues. This does not establish absence
from other archives.

## Replay

Use Python 3.12 and the standard library. From the [private input
instructions and credits](README.md#replay), only S19A, S01 and
the two T-4592 repair files are needed. All three programs use
[offset_check.py](offset_check.py) to verify the four digests and
construct the same inputs. The [second implementation](jump_verify.py)
checks [all single-anchor cases](jump_verify.txt) and the
[full series at 20 m, 0 and 50 ppm](order_verify.txt) without the
veto. This is a computational cross-check on reused inputs.

```bash
set -eo pipefail
E=experiments/pair-stress
for test in jump order jump_verify; do
    python3 -IB "$E/$test.py" "$D" | diff -u "$E/$test.txt" -
done
python3 -IB "$E/jump_verify.py" "$D" order | diff -u "$E/order_verify.txt" -
```

Expect no differences. [Single-anchor program](jump.py) ·
[Full-series program](order.py). The outputs give exact offsets
and cut indices (number of times to the left, zero for no cut in
the full-series program). The independent count lists internal
cuts only when the no-change solution already exists.
