# A periodic source in a quiet interval

[T-5093](../../theories/current/quiet-interval.md) · [Retrospective plan](plan.md) · [PR](https://github.com/DenisSergeevitch/whales2human/pull/5093)

## Replay

From this directory, Python 3.12.16 with assertions enabled. The
first three checks need only the standard library and the supplied
[intervals](anchors.tsv) and [optional seventh-mark peaks](seventh.tsv).

```sh
python3 -IB quiet.py
python3 -IB tempo.py
python3 -IB bend.py
```

* [All grid periods](quiet.py). Below 19 periods there are eight
  candidate schedules before assigning paths and three after. The
  lower bound is two additional releases in the quiet interval.
  The channel 4 calculation alone starts with 14 and retains eight,
  also giving two. A 2 m spacing cap still gives two. The 30 m and
  faster-motion sensitivity checks give one.
* [Variable tempo](tempo.py). The three rejected caps are 1.706000,
  1.351450 and 1.015648. One, nine and 29 possible crossing placements
  reach the difference-constraint test.
* [Extra assumptions](bend.py). Counting omitted releases **anywhere**
  between the marks gives at least 15 under the stricter model below.
  Filling two sets of timing gaps leaves four schedules open in this
  particular check. This appendix is independent of the quiet-window
  argument.

For the [recording check](pressure.py) add NumPy 2.3.5, SciPy 1.18.1
and SoundFile 0.14.0. Use the original Sette FLAC from
[NOAA Pacific Islands Fisheries Science Center, HICEAS 2017 towed
array, DCLDE 2022 release](https://doi.org/10.25921/e12p-gj65),
checked 30 December 2026. [Archive, equipment and attribution](https://www.soest.hawaii.edu/ore/dclde/dataset/)
· [S08 credit and overlap](../../SOURCES.md#s08-hawaiian-array)
· [same file hash in #4218](../phantom-bottom/plan.md).
Follow archive terms. Keep the recording outside the repository.

```sh
python3 -IB pressure.py /data/1706_20170719_004046_861.flac
```

The SHA-256 must be
`d6aa4d1a59d6a85b56dd614fe906b9cfc8798fae9b5cea145563c48f79a0dbda`.
The program rebuilds all 48 envelopes and both separated peak sets
from supplied centres and audio, then prints the maximum for each
of 18 processing and channel combinations.

## Selection and pressure

The [catalogue](../hawaii-codas.csv) from [#1539](../hawaii-codas-card.md)
has line 428 at 2500.5256 s in the encounter. We used 54.5256 s
in the minute and the seven listed gaps as approximate locators.
The eight six-channel pressure centres in `anchors.tsv` are our
earlier analyst inputs in microseconds from sample zero. They are
conditional choices from a wider search. `radius` also covers a
competing alignment on marks 1 and 3. The second centre on 7 comes
from a separate timing choice with channel 5 at 55.270568 s.
The replay starts at these choices. It cannot certify them as emitted
clicks or recover the prior selection from the catalogue alone.

Read signed PCM16 at 500 kHz. Filter [54,56) s with 500 extra
samples on each end, a 1001-point Hann-window FIR at 2–18 kHz and
valid convolution. For each of 30 directed phone pairs compare
the 800-sample waveform centred on the first pick with all shifts
about that time on the second. Use cosine similarity. Within each
arm (0–2 or 3–5) retain the sign and search ±370 samples per link.
Across arms take absolute values and search ±15,000 samples.
Keep scores ≥0.50 and within 0.10 of that pair's maximum. Pool
by target phone with the original pick, its supplied radius and
the alternate where given. Fill the entire interval, even across
weak or absent alternatives. For the optional separated peaks on
mark 7, bridge consecutive retained samples at most eight ticks
apart within each search, then merge overlapping intervals.

The pressure test uses every native centre from 55.140 through
55.265 s inclusive. At 600 µs use samples [centre−150, centre+150).
Compute the square root of the mean square without subtracting
background and divide the largest by the value at mark 7 on the
same channel. No calibration across phones is needed.

| kHz | Gate, ms | Channel 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: |
| 2–18 | 0.6 | .448211 | .486773 | .427757 |
| 2–18, alternate centre | 0.6 | .499757 | .439888 | .377197 |
| 2–8 | 0.6 | .430872 | .454302 | .384102 |
| 9–18 | 0.6 | 2.110421 | 1.354009 | 1.703206 |
| 2–18 | 0.3 | .777747 | .560863 | .506045 |
| 2–18 | 1.2 | .486712 | .465469 | .441916 |
| 2–18 | 1.6 | .529930 | .519850 | .502553 |

## From paths to a bound

Times in the derivation are seconds. The scripts use µs.
Let C = 1450, V = 10 and W = 6 m/s, H = 20 m. D is the minimum
travel time with no route constraint and S the minimum requiring a
surface contact. They may coincide. For signed emission difference
E and arrival difference g on one moving receiver, appending source
and receiver endpoint segments gives

    C g ≤ C E + V |E| + W |g| + 2H I(D to S).

The extra vertical round trip can be omitted whenever the first
path already touches the surface or the second has no such requirement.
Reverse the endpoints for the other inequality. These comparisons
also work with infima by taking limits. The function Cg−W|g| is
increasing, so use the smallest allowed g in each direction. Within
one path class arrivals increase with emission time. For E positive
their increment is between (C−V)E/(C+W) and (C+V)E/(C−W). At one
emission S follows D by at most G = 2H/(C−W). The same path on
two receivers at simultaneous separation ≤1 m differs by at most
1/(C−W) seconds. These follow from the same endpoint argument.

Shrink each end of the quiet interval by 2101 µs and 1/(C−W)
seconds to obtain [a,b]. This includes a µs for nearest-sample
rounding. Both paths on channel 4 in [a,b] suffice. In particular
a D in [a,b−G] works. The first and last D bracket this interval.
Its width is 91,712.127 µs. Channel 4 alone gives a total emitted
span ≤861,410.578 µs, by using the widest endpoint difference and
allowing a switch from S to D. Over N≥19 periods even two successive
D increments together are ≤91,679.505 µs. So at least two lie in
the interval. No observed mark on 4 overlaps [a,b].

For N from 7 to 18, assign the increasing indices from 0 to N.
Every pair has a positive minimum emission difference. Intersect
all pair bounds divided by the index differences, first allowing
any switch, then for all 256 D/S strings per phone. Intersect
the unions of possible period intervals across phones. For each
missing tick propagate the signed bounds from every anchor on 4,
separately for D and S, over the whole period interval. Count a
tick only if both ranges lie inside [a,b]. For the channel 4 only
check split at 10 µs multiples, retaining **every value** between
successive cuts. The six-channel check needs no subdivision.

| Surviving tick indices, from zero | Forced missing ticks |
| --- | --- |
| 0 1 4 6 8 10 13 14 | 11 and 12 |
| 0 1 5 8 10 13 16 17 | 14 and 15 |
| 0 1 5 8 10 13 16 18 | 14 and 15 |

## Unequal gaps

Suppose at most k−1 releases have D and S in [a,b] on 4.
Mark 6 has D before a and mark 7 has S after b. Between those
indices the last D before a and the first S after b are separated
by at most k steps. Otherwise at least k intervening releases are
confined. By monotonicity extend that crossing to k steps, or to
the entire 6–7 span if shorter. Its duration is at least
L = (b−a−G)(C−W)/(C+V). If every step is in [s,Rs], s ≥ L/(kR).
A total span bound T thus gives N ≤ k + kR(T−L)/L. With eight
consecutive marks k=1 already suffices and N=7.

Enumerate placements using all pair bounds on s. Add the crossing
as D≤a and S≥b. For pairs of actual marks use the tighter endpoint
detour √((Wg)²+4H²) in place of W|g|+2H, by reflecting the second
receiver position. This bound is W-Lipschitz in g. Round the distance
up to a micrometre. The two one-sided crossing times retain the
looser bound. Without this tighter detour the compact check cannot
exclude 1.706 for consecutive marks.

For each placement and trial cap R, constraints on release times
are differences bounded by A+B s. Start with the smallest allowed
s. A negative cycle requires the sum over that cycle to be
nonnegative, so increase s to its exact zero or reject if impossible.
Otherwise Bellman–Ford gives compatible epochs. At a phone and mark
where neither path works, branch on both choices and repeat. If
any epochs survive, the script stops without asserting the bound.
These tests reject the three stated caps with rational arithmetic.
A feasible relaxation would not establish a realizable trajectory.

## Optional stronger motion and peak assumptions

This sensitivity check was developed before the quiet-window test.
It has additional assumptions and is not required by that result.
Use channels 1, 2 and 4, sound speed depending only on depth in
1450–1600 m/s, both velocity Lipschitz bounds 20 m/s² and a 1 m
simultaneous separation cap for 1 and 2. Keep the separated peaks on
those two phones for mark 7, again expanding by ±2100 µs.

Of 116,280 schedules with N≤21, 36 pass loose pair bounds and eight
permit a common period across path strings. Four remain after the
[three-mark curvature inequality](curvature.md) on same-path triples.
Use the lowest middle displacement and largest spans in that bound,
with √(1−(1450/1600)²) rounded up to .423. Three survive the peak
test. Each requires the same branch on 1 and 2 at mark 7 with
a gap ≥1194 µs, requiring ≥1.724136 m even with receiver motion.
Thus N≥22, at least 15 unmarked releases. Filling the peak gaps
keeps four schedules open including N=17. The simple certificate is
sensitive to peak choice. The original periodic test fills every gap.
