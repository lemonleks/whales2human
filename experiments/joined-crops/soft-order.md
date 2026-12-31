# Why can the softer detector fit every early mark?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**A faster sequence of peaks can supply the required matches.**
In the five early winning channels, the stronger peaks are typically
42.125–43.125 ms apart. Align a 14-mark target with the softer peaks,
then assign each hit to the nearest stronger peak in time. Across
all 184 perfect placements found on the grid below, the primary peak
indices advance by **4, eleven steps of 2, then 3**. The middle of
the match skips every other stronger peak. Only 3 to 10 of the 14
hits survive the stronger threshold in these placements.

This is a **post hoc** explanation on the eight channel and component
pairs selected by the soft search in [the original results](results.txt).
We knew the scores and inspected the repeated index pattern before
checking all grid placements. The 184 placements reduce to 13 distinct
peak assignments in five channels. They do not represent 184 events.
No mechanism, recording date, animal or sound path is assigned.

## How selective are those scores?

The union of ±2 ms intervals around soft peaks covers 24.8–36.0% of
the eight selected channels compared with a median of 5.73% across
all 1,789. Each candidate channel is among the 65 most covered.
Extra peaks between matches cost nothing.

| S19A line | At least | Gap rotations reaching this count | Shuffled orders reaching it |
| ---: | ---: | ---: | ---: |
| 2163 | 14/14 | 12/12 | 506/999 |
| 2451 | 14/14 | 12/12 | 702/999 |
| 2166 | 14/15 | 0/13 | 220/999 |
| 2453 | 13/15 | 12/13 | 829/999 |

Each count requires the nominated mark. Keep all gaps and their sum,
move their order, then search all eight selected channels. Restart the
same random seed for each row. These are **lower bounds** on how many
of these controls could match in the full search. The counts describe
selected recordings and correlated controls. They are not probabilities
that particular assignments are wrong. At ±1 ms on this grid no
original, rotation or first 199 shuffles met these thresholds.

**Shared late peaks.** In channel 1 of component 518 both late
templates can reach the scores above with the same first peak and
at least 12 identical ordinal-to-peak assignments. Only two matched
peaks for 2166 and one for 2453 survive the primary threshold. The
first peak misses it in both. Preserve the pair of gaps at each
ordinal and shuffle the pairs together. Of 999 orders in this one
channel, 97 attain both individual counts and 5 also attain that
shared pattern. No nonzero paired rotation attains both. This more
demanding coincidence merits caution. We chose it after seeing 518
win and have no independent clock or source metadata. It cannot
authenticate this clip.

## Method and replay

Use the same [S07](../../SOURCES.md#s07-wham-clips) clips, joins,
[S19A](../../SOURCES.md#s19a-retagged-deployment) rows and exclusions
as in the [main plan](plan.md). Credit the Dominica Sperm Whale
Project, Paradise et al. for WhAM and Assayag et al. for the
retagged table. Source files stay local.

Search only integer native starting frames and rates from −4,000
to +4,000 ppm at 1,000 ppm intervals. This recovers all nine
reported row and winning channel combinations. A failure of this
restricted search is inconclusive. All predictions must lie inside
the component. Endpoints count. A bit per possible start tracks
whether each mark can be matched. All eight channels are at 48 kHz,
so both tolerance widths are integers in frames. Between consecutive
frames peak membership is constant. Use separate masks for frames
and their open intervals, update bitsets for zero through two misses
and check the required hit separately. Recheck individual solutions
used for the step and paired tests by searching the original peak
positions. Spacing precludes reusing a peak.

[Code](soft_order.py) · [Counts](soft_order.txt). With Python 3.12
and NumPy 2.3.5, use the same local arguments as for recover.py.
The script alone runs 180 synthetic comparisons against exhaustive
enumeration. The full replay took about 106 s on the test machine,
including joins and both detectors.

```sh
E=experiments/joined-crops
set -- "$D/S19A.csv" experiments/s19a-rows/rows.csv "$D/S07"
python3 -IB "$E/soft_order.py"
python3 -IB "$E/soft_order.py" "$@" | diff -u "$E/soft_order.txt" -
```
