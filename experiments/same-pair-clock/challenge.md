# Why do fresh measurements beat old ones if exchanging minutes barely matters?

29 December 2026 after 96fec4458a. On 750 target minutes a current
companion beats the earliest admissible measurement by 16.12 points
in A and 16.81 in B. On the full panel, independent timing loses less
than .17 point. This extra check separates three changes in the question.
No decision in the plan changes. All rules are exploratory.

## Timing, membership, marginal distribution

Use exactly the 750 target minutes (1,266 weighted donor rows), the
303 fit rows and the matching and weights from the previous-only check
for each version, first with the earliest k, then with the latest.
Let f=bX be the current prediction and g=hO the older prediction, using
the same fit as in that check. Use this subset's D throughout.

* Within this subset and using its weights, independently reassign the
  joint vector (f,g) inside the same ordered pair, as for I. Averaging
  over every weighted assignment gives the part R of the gap that needs
  no minute alignment. Actual gap minus R measures the part depending
  on alignment. The joint reassignment preserves X and O distributions
  separately. Also give the min/max gap over any common reassignment by
  sorting f−g against Y and keeping the full term g²−f². The same
  forecast-time eligibility is still required, but the reassignment
  itself can see future data.
* Compute the original advantage against P in place of Y. Its change
  when B moves is exactly twice the weighted sum of (Y−P)(f−g),
  as a share of D. Give the same split after independent assignment.
  Report the fractions of weighted cases where X moved closer to P
  than O, and the lag m−k. Longer earlier windows have no extra vote.
* Replace h with b on the older measurements (apply b to
  both readings without refitting). This diagnostic removes slope
  differences. Also hold b fixed and predict the old measurement
  forward through a constant-speed continuation, O+60(m−k)r_A.
  Use the mean rate from its old observed bins in m/s, uncorrected for
  range in both versions. Require all contributing rate cells present.
  Do not clip. This checks a simple account of the moving dive.

## Can these observations improve a forecast given B's prior motion?

Use the same sample and weights above. Check the marginal value of O
and X conditional on B. In both versions predict the same centered Y
as before. Fit by weighted least squares on the 303 training rows
with no penalty. History predictors are a constant, P, mean rate r_B
from its own available prior bins in m/s, z (B's uncentered, unadjusted
prior mean depth divided by 500 m), min(z,.6), z², and z r_B. These are
the [earlier history controls](../forecast/depth.py). Fit history alone,
history plus O, history plus X, and history plus O and X. Keep all
columns including any redundant ones and use NumPy lstsq with rcond=None.
Check complete rate coverage, stop if missing. Report root mean squared
errors and improvements over history in points of its own error. Do the
same for each season. The models do not establish that B hears A.
Range smoothing and selection use later sound.

For the main gap, prior and change terms, residual after realignment,
and gains over own history, use the same fixed-fit block draws as in
the plan. Repeat **retraining** from 10,000 independent draws of training
and test blocks, default_rng(2104486), first the whole training matrix
of integer indices then the whole test matrix. Keep reference values,
curves and eligibility fixed. Use multiplicity weights, skip no draw,
report rank failures. This gauges a small training set's leverage, not
uncertainty about acoustic tracking. Preserve every negative check.
