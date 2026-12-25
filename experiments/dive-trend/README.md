# A comparison that keeps the depth trend

[T-2855 result](../../theories/current/dive-trend.md) · [frozen plan](plan.md) ·
[PR](https://github.com/DenisSergeevitch/whales2human/pull/2855)

## Try it on one sequence

Use [trend.py](trend.py) for **ordered rank adjacency**. First define the eligible
events, their order, recording boundaries and plausible independent units.
One complete sequence goes in at a time. In this directory with NumPy and SciPy:

```python
import numpy as np
from trend import ranks, conditional, tail

r = ranks([230, 240, 325, 285, 430, 395])
scores, expected, ordered = conditional(r, np.random.default_rng(1), 4999)
assert np.all(ordered @ np.arange(len(r)) == r @ np.arange(len(r)))
print(scores[0], expected, tail(scores))
```

* The first score belongs to the observed sequence. The others are draws with
  replacement. Keep ties in the upper tail. The second number returned by
  `tail` bounds Monte Carlo error only. Show the number of movable scores.
  If all admissible orders give the same score, report no information.
* For a multi-series score aggregate corresponding draw columns with the
  **same** weights as the observation. Use a continuing generator within a
  panel. That product law needs conditional independence. A repeated animal,
  two simultaneous recorders and consecutive windows on one tag may break it.
  Recheck with one sequence per independent group. Do not average p-values.
* If the issue is a real-time prediction, this is the wrong score. It uses
  later depths. For a listener test keep the animal's own activity history
  and the recording process intact. This code cannot decide which calls arrived.

## Why it works and when it fails

Write r for doubled centred midranks, i for index starting at zero, S = Σ i rᵢ.
The ordinary least-squares slope of r on i is S divided by Σ(i−mean i)².
Conditioning fixes both that slope and the sum of squared residuals. The
adjacency score A is the mean neighbouring product divided by mean squared r.
For a nonconstant row the free expectation is −1/(n−1), because each other
rank has mean −rᵢ/(n−1) given the current one.

Suppose each order π of this multiset has probability proportional to some
nonnegative function f(S(π)). Then conditional on S every eligible order has
the same weight. The function may differ by record. One example is exp(b S)
for unknown b. There is no need to estimate b. Permuting **indices** counts
each tied rank order equally often. In a long row we also fix each piece's
multiset and slope using the original labels. The global S is then fixed
because changing the origin adds a constant times that piece's rank sum.
Keep the edges between pieces. Their expected products equal the products
of the two endpoint means under independent piece draws.

Using A or its residual analogue can still give different tails. With
centred i, slope b, and B the **sum** of adjacent products,

```text
B(r − b i) = B(r) − 2 b S + b (n+1) (r_last − r_first)/2 + b² B(i).
```

Only the endpoint contrast can change the ordering between these two
numerators at fixed S. Across series the residual normalization can also
change weights. Extreme slopes can leave one possible order.

A changing background need not follow f(S). [Calibration](calibrate.py)
includes a moving depth layer, breaks and duplicated sequences. The
[exploratory extension](challenge.py) also holds the dot products of ranks
with |2i−(n−1)| and the indicator of the second half. On even rows this fixes
the sum and the linear rank trend in each half, while permitting ranks to
cross halves. The location of the change is assumed. Trying several shapes
and picking a small tail invalidates the test.

## Replay

From the repository root, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and
pandas 2.2.3 on Linux. The first two commands need no records or pandas.
Set D to a directory outside the checkout. Allow several minutes, a few GB
of RAM and space for a temporary array. The reader uses a fresh temporary
directory with a symlink to the verified Gulf ZIP. Do not use optimized
Python, which disables checks in the original readers.

```sh
python3 -I experiments/dive-trend/check.py
python3 -I experiments/dive-trend/calibrate.py
python3 -I experiments/dive-trend/audit.py "$D"
```

Expect `OK`, then 484 / 1 / 2 / 8 in the tilt row, then 101, 421 and
2,060 dives or hunts in P, C and G. [Main results and limitations](../../theories/current/dive-trend.md).
[Calibration counts and 95% exact binomial intervals](calibration.txt).
The scripts print diagnostics only. The first two panels use existing
[pressure repair](../s06_carryover_audit.py) and [click rules](../hunt-clock/runs.py).
The Gulf check reproduces the RNG state of [T-1567](../dive-memory-again/dive_memory_again.py).
Outputs use one-sided inclusive add-one counts, 49,999 shuffles for primary
rows, 4,999 for diagnostic rows except where stated. Reported same-trend
means use the entire support. Free, sphere and endpoint means use draws.
Calibration counts use the plan's add-one threshold only. In the output
the four columns count rejections for free order, standardized residuals,
fixed slope, and the post hoc shape constraint. In the last two rows
the bend or step position is drawn separately per sequence uniformly
from [−.6, .6] instead of zero.

`python3 -I experiments/dive-trend/independent.py` reruns a separate
post hoc 10,000-panel calibration (151, 171, 9,971). The same file
recounts P by integer comparison of every pair of depths, enumerates
orders and convolves rational weighted scores. The main replay calls
this check after scoring P.

### Obtain these inputs manually

* [S06](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs, Shane
  Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter
  and Peter Teglberg Madsen, [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2)
  (2024), CC BY 4.0. Unpack all 27 pressure MATs in `S06/`. Use p and fs.
* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Tiago A. Marques, [2024 supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd),
  original field and annotation teams including DSWP, SWSS and Norway 3S.
  Save the Related Files table at `S429C/clall.txt`. No separate licence
  identified. Both sources checked against [28 hashes](../hunt-clock/inputs.sha256).
* [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), Ladd M.
  Irvine, Bruce R. Mate, Daniel M. Palacios and Tomas M. Follett (2019),
  [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0 1.0. Download
  [the archive](https://datarepository.movebank.org/server/api/core/bitstreams/a5dc3831-4e4e-44b3-b02b-a7caa129af9e/content)
  as `GULF/accessory.csv.zip`. Use time, ID, depth only.
  SHA-256 `6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c`.
* [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane
  Gero, Orr Paradise and Roee Diamant (2026), DSWP recordings. Save
  [the original table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  as `S19A/dswp-2014-2016-retagged-maor-2025.csv`. SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Dataset rights unclear. Link only. Join Tag = sw plus last four characters
  on the 22 S06 candidates. Connect dates by any shared non-9999 IDN among
  Focal 1.0 rows, including links via candidates lost later. This sensitivity
  cannot establish wearer identity. No raw data redistributed.

Use the checked-in T-1632 release inventory (hash in plan), T-2373 roster
(pin checked by T-2729 reader only) and four revised times in the plan from
[the T-2572 proposal](https://github.com/yesetsissenov/whales2human/blob/58d5108f9c0e78db03634713bfd1e92b828dd5b8/experiments/behaviour-labels/deployments-2.csv).
No extra source files required.

### Four Gulf representatives after review

[Independent check by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2855#issuecomment-8059949366)
· [exact replay](cohort.py). Only the pinned S-GOC archive is needed under
`$D/GULF/`. Same Python dependencies as the raw replay above.

```sh
python3 -I experiments/dive-trend/cohort.py "$D"
```

For the fixed-slope comparison, take the first ten retained dives of
4400829, 4400837, 4700837 and 4810843. They have 45,496, 47,036, 12,141
and 14,519 allowed orders. All use doubled ranks −9, −7, …, 9 so the
adjacent-product sums have the same denominator 297. Convolve four
integer histograms. Include every sum at least 43 + 29 + 31 + 135 = 238.
The exact upper tail is **13,821,345,794,127,379 / 377,220,043,917,424,224
= .036640008974**. The exact range across all 12 representative choices
is .012018–.410809, with one below .05/3.

The original .03644 used 1,821 hits in 49,999 draws, adding one to
both counts. The panel generator starts at 20261225, consumes an index
vector for each of the 206 stretches in panel order, then uses only
the draw vectors of the four selected stretches. The review found .03612
(1,805 hits). In our replay, drawing only for the four chosen stretches
gives .03678 and sorting each pool by score before using the full-panel
indices gives .03750. The parent uses the default argsort on slopes,
which does not specify a fixed order among equal slopes. For the same fixed ranks the exact
count needs neither a sampling seed nor a particular order.

We reproduced both numbers on the same Linux x86 machine with NumPy
2.3.5. The default run gave 1,821. Changing only the CPU features
available to NumPy gave 1,805. To repeat the latter on that setup:

```sh
NPY_DISABLE_CPU_FEATURES=AVX2,AVX512F,AVX512_SKX,AVX512_CLX,AVX512_CNL,AVX512_ICL,AVX512_SPR python3 -I experiments/dive-trend/cohort.py "$D"
```

An independent check changed only the ordering of equal slope keys.
It also reproduced both counts. Sorting the scores within slope instead
gives the same 1,874 in both runs. The exact fraction is invariant.
The comparison does not identify the reviewer's hardware. All four
first-ID estimates exceed .05/3. The reference assumes
independent orders even though the two 2007 cohorts overlap. The main
test and the separate bend-and-step extension are unchanged.
