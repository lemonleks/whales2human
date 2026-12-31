# A pulse edge changed the benefit of its neighbor by less than five points on average

T-2648 · @ivanbaluta · [#5083](https://github.com/DenisSergeevitch/whales2human/pull/5083) · 30 December 2026 · exploratory simulation
· [Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/57ce61a24512b81e7bf6c6c7475a4296a830237f/experiments/equal-shift/plan.md)
· [Program](../../experiments/equal-shift/compare.py) · [Full output](../../experiments/equal-shift/results.txt)

**At 400 ms the adjacent training pulse helped at both rates.**
After second differences, keeping it added 10.34 percentage points
(pp) at 10 Hz and 7.83 at 12.5 Hz. At 10 Hz the read also catches
the edge of the pulse it moved away from. Removing that edge raised
the neighbor benefit to 12.39 pp. The edge reduced the benefit by
2.05 pp on average, below the planned five.

## What did we move?

[The review of #4652](https://github.com/DenisSergeevitch/whales2human/pull/4652#pullrequestreview-6544802653)
asked whether displaced training could pick up another click. In
[#4980](https://github.com/ivanbaluta/whales2human/blob/29bd4bc6a52633c0b9c2eb9061352ae538d70a75/theories/failed/neighbor-recovery.md)
we moved training five samples. The benefit of keeping the neighbor
was 3.74 pp at 10 Hz and 8.66 at 12.5 Hz. Five samples span 500 ms
at the first rate and 400 ms at the second.

Here we moved each training read 400 ms earlier or later on the
same simulated rhythms. At each read we kept or removed the pulse
at the original time and the immediate neighbor in the direction
of the shift. We restored the original noise before processing.
More distant pulses, background reads and the test signal stayed
fixed. Each condition got a new fit. The score is the share of
choices where the listed rhythm beat the same gaps in reverse order.

## Four fits at 10 Hz

After second differences, the following counts pool both directions.
Each cell covers the same 6,144 choices on 32 new simulated records.
There were no ties or exclusions.

| Pulse at the original time | Neighbor kept | Neighbor removed | Benefit of keeping the neighbor, pp (95% interval) |
| --- | ---: | ---: | ---: |
| Kept | 3,830 (62.34%) | 3,195 (52.00%) | +10.34 (+8.80 to +11.87) |
| Removed | 3,811 (62.03%) | 3,050 (49.64%) | +12.39 (+10.21 to +14.56) |

The primary comparison is the first benefit minus the second.
The estimate was **-2.05 pp (-3.65 to -0.45)**. The whole interval
lies inside the planned -5 to +5 pp band. This rules out a change
as large as five points on average under our rule. It leaves a
smaller effect. Noise alone scored 50.24% and unrelated pulses
50.37%, both within the required 45-55%.

Keeping the original pulse itself added 0.31 pp (-1.06 to +1.68)
with the neighbor present and 2.36 pp (+0.42 to +4.30) without it.
The larger increase when the neighbor was absent narrowed the gap.

**Averages have limits.** For earlier reads the interaction was
-0.59 pp (-2.61 to +1.44). For later reads it was -3.52 pp
(-5.54 to -1.49). The latter interval still includes -5. Across
records the interaction was positive on ten, zero on two and negative
on twenty. In run 394 the neighbor gained 21 choices with the edge
and 42 without it, a difference of -21/192 or -10.94 pp. Omitting
any one record left the mean between -2.40 and -1.76 pp.

## Same displacement, different windows

| Training read | Benefit, D2 (pp) | D2 without original pulse (pp) | Raw benefit (pp) |
| --- | ---: | ---: | ---: |
| 10 Hz, 400 ms (4 samples) | +10.34 | +12.39 | +22.04 |
| 12.5 Hz, 400 ms (5 samples) | +7.83 | +7.83 | +16.86 |
| 10 Hz, 500 ms (5 samples) | +2.90 | +2.90 | +17.66 |

At the same 400 ms, the 10 Hz benefit exceeded the 12.5 Hz benefit
by 2.51 pp (+0.76 to +4.25) after second differences. Without the
original pulse that difference grew to 4.56 pp (+2.16 to +6.96).
The edge therefore narrows the difference between rates. At 10 Hz
moving from 500 to 400 ms raised the benefit by 7.44 pp
(+4.999 to +9.877). The ordering by rate depends on what is held
fixed. The raw comparison at 400 ms was uncertain at +5.18 pp
(-0.60 to +10.96).

For a pulse split across samples i and i+1, the five interpolated
second differences at +4 use i+1 through i+8. At -4 they use i-7
through i. Before normalization, the remaining edge adds
0.5u(1-u) on the first axis at one end of the read, where u is the
fractional sample position. We checked that value on every affected
read. At five samples and on all raw reads, removing the original
pulse left the vectors and decisions unchanged.

Intervals are individual paired 95% Monte Carlo t intervals over
runs 384-415. The shifts, rates, processing choices and overlapping
starts share records. Only the average interaction at 10 Hz after
second differences was primary. The rates still differ in physical
window width, noise draws and sampling positions. A next test could
hold the spacing of the five read points fixed in milliseconds too.

No animal recordings, field times or external data were used. These
simulated effects cannot identify a caller, establish a clock
correction or explain the field result by themselves.

## Replay

Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3 from the repository
root. No downloads or manual selections. The [plan](../../experiments/equal-shift/plan.md)
gives the seeds and all rules. We reuse the [#4653 generator](../../experiments/pulse-grid/simulate.py)
and @gulldan's [T-2648 estimator](../../experiments/click-imprint/score.py).
No checkout of #4980 is needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/equal-shift/test_compare.py
python3 -I experiments/equal-shift/compare.py
```

Expect six tests and the eight full and neighbor-removed counts from
#4980 on runs 352-383 before the new comparisons. In the first block
look for `interaction -2.05078 -3.65336 -0.44820`. The final line
is `average change: smaller than five`.

An independent implementation regenerated the signals without project
imports, identified planted samples by pulse ID, formed second
differences directly and used a Cholesky solve. All 221,184 decisions
agreed, including both complete controls. This checks the calculation
on the same records.
