# How to check a possible receiver turn

[Result](../theories/current/rotation.md) · [Assumptions](rotation-plan.md)
· [Implementation](rotation_gram.py) · [Synthetic checks](rotation_test.py).

Use one unit vector per fixed incoming direction and one for the
receiver axis at each observed time. The signed delay in seconds
is the projection of a source vector on the axis multiplied by
the sensor spacing and divided by sound speed. Each measurement
therefore gives lower and upper limits on one inner product.

## Why a matrix can settle the three-dimensional question

Put these vectors' inner products into a symmetric matrix G.
Its diagonal is one and it is positive semidefinite because
every quadratic form is a squared length. Between successive
observations require the corresponding entry to be at least
cos(min(π, ω Δt)), with ω in radians per second.

Conversely, any such matrix admits a vector representation,
possibly in many dimensions. Keep the span of the two sources.
It has dimension at most two. Decompose every receiver vector
into a part in that span and a perpendicular remainder. Replace
all the remainders by vectors of the same lengths pointing along
one common perpendicular ray. This fits in **three dimensions**.
Norms and projections onto the sources are unchanged. The old
inner product of any two remainders was at most the product of
their lengths. After replacement it equals that product. Thus
no turn becomes longer. Shortest great-circle arcs between the
axes fill the gaps at an allowed speed. The model permits sudden
changes of turn direction.

This argument works for at most two source directions. More
generally it needs their span to have dimension at most two.
It would not justify the same reduction with a required
**minimum** turn angle or an acceleration constraint.

## Why solver status is insufficient

The [solver](https://clarabel.org/stable/examples/example_sdp/)
only suggests answers. The checker uses integer and rational
arithmetic. For a turn smaller than π, bound π between two
consecutive decimals at 20 places, use monotonicity of cosine,
and enclose the alternating series through powers 30 and 28.
The tail terms decrease throughout [0, π]. Round the bounds
outward. Exact contact can leave a numerical search undecided.

A fit supplies a list of nonzero integer triples. Normalize each
by its length. Compare their signed dot products to the **upper**
bound on the required minimum, checking signs before squaring.
For a fit the floating-point search and its dimension are irrelevant.

For an exclusion, write each inequality as sign × Gᵢⱼ ≥ b.
Use the **lower** bound on b. Choose nonnegative integer weights
w for those inequalities and integers y for the diagonal. Form
M with diagonal 2y and subtract sign × w from each symmetric
off-diagonal position for its inequality. The checker requires

1. M is positive definite, tested by exact leading principal minors.
2. The sum of w b strictly exceeds the sum of y.

For any feasible G the trace of M G must be nonnegative. Yet
it is at most twice the sum of y minus twice the sum of w b,
strictly negative. This is a contradiction. Positive definiteness
is sufficient. Requiring it can leave an exclusion uncertified.
Missing either kind of certificate means **unknown**.

## A test that must fail jointly

At seconds 0, 1, 2, 3, 4 use A, B, A, B, A. Their projections
are +½, +½, −½, −½, +½ with tolerance .001. Each path on its
own fits at 30°/s. Together they are excluded even at 36°/s and
fit at 37°/s. The script checks both kinds of certificate and
rejects damaged versions.

For intuition, set the tolerance to zero and the cap to 30°/s.
The angle to A must go from 60° to 120° and back in four seconds.
Both legs exhaust the speed budget, forcing the receiver to retrace
one meridian. At seconds one and three its axis must be identical.
But B's projections have opposite signs. The finite-tolerance
test above uses the stronger matrix check.

A second control uses two fixed directions 25° either side of
broadside, a sinusoidal turn of amplitude one degree at four
periods and 360 starting phases per period. The first numerical
search gave 1,433 fits and seven abstentions. In our local synthetic checks, before applying the
geometry to the field cases, we added a least-squares refinement of proposed
vectors, with the same acceptance criterion. All 1,440 then
had checked fits. None was declared impossible. The code also
checks 500 synthetic higher-dimensional foldings. These controls
start at the projection stage. They do not test waveform picking.

## Input credits

These are the same source IDs as in the linked timing studies. The full
entries are in the ledger under [S279A](../SOURCES.md#s279a-california-current-audio),
[S279R](../SOURCES.md#s279r-california-current-field-methods),
[S285A](../SOURCES.md#s285a-adrift-markers) and [S2BM](../SOURCES.md#s2bm-bombyx).
We use their file selection, detector versions and assignments.
No raw samples, location or per-pulse tables are redistributed.

- **S279A** · NOAA Southwest Fisheries Science Center (2025),
  [California Current Ecosystems Survey, passive acoustics raw audio](https://doi.org/10.25921/dyh7-sb91),
  NOAA NCEI. The [distribution terms and disclaimer](https://data.noaa.gov/waf/NOAA/NESDIS/NGDC/MGG/passive_acoustic/iso/xml/SWFSC-CCES_Raw_Audio.xml)
  apply. Use the 21 test rows in the [2018 manifest](https://github.com/GusevV1987/whales2human/blob/651d4bdb6da000fa6e4b4da74685c94671bdd3f0/experiments/cc-pace-files.tsv)
  with their object generations and digests. Recalculate the paired
  delay marks from local FLACs at the published analysis rate.
- **S279R** · A. E. Simonis, J. S. Trickey, J. Barlow, S. Rankin,
  J. Urbán, L. Rojas-Bracho and J. E. Moore (2020),
  [Passive Acoustic Survey of Deep-Diving Odontocetes in the
  California Current Ecosystem 2018](https://doi.org/10.25923/w5xx-jz73).
  Instrument spacing from the report, especially Table 2. Citation
  only. **S285A** · S. Rankin, K. Burger, C. Hom-Weaver, K. Palmer,
  T. Sakai and A. Simonis (2024), [Adrift survey and companion
  records](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9),
  CC0 1.0. The original study selected files from the [pinned
  marker table](../SOURCES.md#s285a-adrift-markers).
  Here we reuse its manifest, without fitting an annotation clock.
- **S2BM** · M. Poupard, M. Ferrari, P. Best and H. Glotin (2022),
  [Passive acoustic monitoring of sperm whales and anthropogenic
  noise using stereophonic recordings in the Mediterranean Sea,
  North West Pelagos Sanctuary](https://doi.org/10.1038/s41598-022-05917-1).
  Article CC BY 4.0. No separate WAV license assumed. Glotin
  designed the sonobuoy and protocol. Osean supplied the recorders.
  Ferrari, Best and Poupard performed the original detection and
  annotation. The [second WAV and checksum](https://github.com/GusevV1987/whales2human/blob/74a816a5ab58989705cf8c7de4f4c90315479b3a/experiments/bombyx-plan.md)
  supply the 50 kHz example. We apply our earlier wide detector.
