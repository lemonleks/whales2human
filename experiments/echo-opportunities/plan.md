# With the same number of steep fits, is a second delay still more likely?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

## A measurement audit, fixed before the new counts

[T-5195](../dual-echo-dive/results.md) found two incompatible increasing
echo fits 6 to 18 minutes after 25/73 selected codas and at 37/219 matched
moments. [@cheack](https://github.com/DenisSergeevitch/whales2human/pull/5195#issuecomment-8237308879)
observed that 7.82 vs 4.21 steep fits per window give different opportunities
to find a pair. Rematching on counts reduced the contrast. Keep **the very
same moments** instead. Would the excess survive a lottery retaining the same
number of steep fits on both sides of each comparison? More detectable fits
from a single path among background lines could explain part or all of it.

Exploratory. I know those results, the site table for [T-4386](../group-turns/details.md),
[T-4404](../../theories/current/echo-route.md), [#4755](../gulf-level-swim/plan.md)
and the coverage and date counts. I have not scored the lotteries or the
pair score on the older panel. No training, reserve or new recordings.
This can resolve sensitivity to opportunity counts. It cannot advance a
translation check. A selected coda midpoint on one bottom recorder is the
retrospective origin. The anonymous fitted delays may reflect repeated
minutes from the same train, multipath or unrelated activity. There is no
identified caller, recipient, order at an animal, direct-path validation,
depth trace, listening opportunity or test of response absence. No silence
assumed. See the [listener guide](../../theories/current/listener-summary.md).

## Inputs and construction

Use the six files and exact SHA-256 values in [T-5195](../dual-echo-dive/plan.md#frozen-inputs)
at 971c68309e60c84f57757a9465ce6bdea3a924f6. Also use the three files
under experiments/group-turns/known in that revision:

```text
f83497f2de8ebe8ef2c362d2660df09523bc133599b03c1ab36539629584cbed  encounters.csv
f4b3806c159a96df591a77e53f27b032fd5aaebfd4649815b17c991d5d0ef7de  moments.csv
372b7e8d91c32ec4e98d681df778a3c17b52fed0e1d1f1b623d0cdf7a2277285  pieces.csv
```

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI via NOAA NCEI. Use @Tenischev's derived tables. Check
hashes first. Use all 73 new encounters as primary. For a separate challenge
start with all 87 known. Require unique IDs per panel, no holes, known depth
and instrument, exactly one whole=1 row at each moment below. Use Unix UTC
clock, closed span [clock−4080,clock+4320] seconds. Stop on S9 reaching
2 April 2020 UTC [T-2700](../repeated-recordings.md), coverage or integrity
failure. Transitively join any shared UTC date across *both* panels. Remove
from known every component touching new. Expect 69 older encounters left.
Use UTC components within each resulting panel for uncertainty, keeping
the original 59 in new. These are different dates under the same acoustic
selection, locations and method. Neither animals nor selection are independent.

Repeat the [T-5195 comparison](../dual-echo-dive/plan.md#one-comparison-per-encounter).
In seconds from the call use m=0 and controls −2880 to −900 and 900 to
3240 inclusive in steps of 180. Over all fits with end t+30 in (m−900,m],
score (number with way ≥0.3 minus number ≤−0.3)/(count+3). Also count all
ends in (m−360,m]. Rank controls within encounter by sum of squared
differences from 0 in these features divided by their respective population
variances over the 73×26 **new controls**. Use those same scales for known.
Skip constants. Use exact fractions, break ties by smaller signed m, take
the closest three. Freeze across all deletions and resamples.

Keep centers t in (m+360,m+1080] with slope way ≥0.3 ms/s. For minute
f(x)=ms+way(x−t), x in [t−30,t+30], let L and U be its endpoint delays.
H is depth_m minus 10 m, with depth_m=685 for dep01_s6. Keep L−3>0,
U+3<2000H/1450, U−3>L+3 and 2H ln((U−3)/(L+3))>120/(1−2/1450).
This last level-swimming exclusion assumes one direct and surface path,
flat reflector, straight rays, 2 m/s and 3 ms allowances. It is separate
from the proposed 14 ms path tolerance. Intersect each unordered pair of
minutes and [m+360,m+1080]. Temporal edges require ≥30 s in common.
Incompatible edges additionally require one fit strictly >28 ms above
the other at both overlap ends. Use published decimals. Count rows, not
unique paths. Reproduce 571 and 921 retained fits, 260 and 213 incompatible
edges and both parent window counts or stop.

## Equal opportunity calculations

Give each of the three call/control comparisons in each encounter equal
weight. For each window make a graph on the n retained fits with the E
incompatible edges. Raw vote R=1 if E>0, otherwise 0. Take k as the smaller
of the two n. Retain a uniformly random subset of k vertices on each side.
Compute Q, the **exact probability** of an edge: 1 minus the number of
independent k-subsets divided by choose(n,k). Include k=0 or 1 as Q=0
on both sides. Use integer counts. Validate against enumeration through
five vertices and an independent calculation on these tables.

Write Δ for call minus control. Decompose mean ΔR on all slots into
(i) ΔR where k<2, (ii) ΔR−ΔQ where k≥2, (iii) ΔQ. Report denominators
and the mean ΔQ on k≥2 separately. Within (iii) also show how often
each side has at least one temporal edge after thinning. With its probability
T, set aside ΔQ if either T=0. Otherwise put h=Q/T. Split ΔQ exactly into
ΔT times mean h and Δh times mean T of the two sides. This is accounting,
not mediation. The second component can still depend on multiple overlaps.

Two secondary lotteries. (a) For k≥2 use exactly two fits per side,
Q=E/choose(n,2). (b) From each list of M temporal edges select uniformly
m* = min(M on each side) entries without replacement. Chance of any
incompatible edge = 1−choose(M−E,m*)/choose(M,m*), with impossible
numerators zero. Include zeros outside common support and give the
conditional contrast too. This second lottery counts pairs, even when they
share fits. As further checks apply the same fit lottery 18 to 6 minutes
*before* the reference (centers in (m−1080,m−360], clip there), and show
the post contrast restricting to original pairs with |m_control|≥1260 s
(average retained pairs, no replacements). Prior partly overlaps matching.

## Decision and reporting

Primary D = mean ΔQ in new, including zeros. Report date-group interval
as in T-5195: components ordered by minimum numeric ID, Python
random.Random(43864404), 20,000 samples of the original number of groups
with replacement using randrange per group, mean across sampled encounters
with multiplicities, linearly interpolated 2.5 and 97.5 percentiles at
indices p×19999. Report omissions of each date group, deployment, recorder
label and site (second underscore field). Keep matches fixed. Repeat
separately on disjoint known dates, restarting the generator. No pooling.

A residual excess passes on a panel only for D>0, lower limit >0 and
every omission positive. D≤0 fails the sample direction. Otherwise
inconclusive, also if there is no nonzero ΔQ or an empty omission.
Require both panels to pass for a consistent residual. Only this fit
lottery votes. Neither failure nor loss of support establishes that the
number of fits explains everything. Report the counterexamples and the
separate loss of opportunities. Show all encounter scores and matches.
Run `python3 -I -B experiments/echo-opportunities/audit.py` at repository
root. The next decisive observation would be synchronized bearings and
pressure on distinct sources throughout the fitted minutes.
