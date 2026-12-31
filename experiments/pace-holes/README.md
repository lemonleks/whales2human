# The ten-second targets missing from T-5205

[T-5217 · Main result](../../theories/current/pace-holes.md) ·
[#5217](https://github.com/DenisSergeevitch/whales2human/pull/5217)
· 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

[Original plan](plan.md) · [Output](results.txt) ·
[Later challenge](challenge.md) · [Challenge output](wide.txt) ·
[Recount](check.txt)

**Verdict under the planned rule.** On 2,291 target moments, allowing
each of 131 internal gaps a pace between its neighbours gave a maximum
of about −0.009043. No deletion of a whole run reached +0.044. This is a
conditional limit on the fitted slope. The broader test on 2,603
moments allowed both signs. See [T-5205](../../theories/failed/pacific-pace-follow.md)
for the original four tests and their uncertainty.

**Precision check added after review.** Decimal limits in this report
and summaries are rounded. [Computing the ±25% test in integer
milliseconds](boundary.md) restores six boundary intervals, changes
three target rows and gives a maximum of about −0.008112. Even the
largest leave-one-run-out value remains below zero (−0.000372).
The original calculation below keeps the parent's rounding for comparison.

## Reproduce

From the repository root with Python 3.11 or later, assertions enabled.
The first two commands need only the standard library. The separate
recount uses NumPy (tested with Python 3.12.14 and NumPy 2.3.5).

```sh
python3 -I -B experiments/pace-holes/audit.py
python3 -I -B experiments/pace-holes/widen.py
python3 -I -B experiments/pace-holes/verify.py
```

Compare the outputs in order with [results.txt](results.txt),
[wide.txt](wide.txt) and [check.txt](check.txt). No downloads or
manual scoring. Both readings verify the [31 file hashes](../pacific-pace-follow/inputs.sha256).
The main calculation reuses the pinned [T-5205 verifier](../pacific-pace-follow/check.py)
for the bearing, shared-click and echo screens and a linear solver.
[verify.py](verify.py) rebuilds the rows separately with array operations,
uses a pseudoinverse on the full weighted design and fits the extreme
assignments directly. It checks the widening threshold at the kinks
of the upper slope and computes the minimum quadratic change by
fixing saturated coordinates. It also compares the main bounds function
with enumeration on 2,187 small synthetic problems. These are two
implementations by Codex on the same recordings.

[Plan commit](https://github.com/weals-theater/whales2human/commit/c53530c36db737c5274c21639ac1109bef83f93a)
before the new counts. No change to the scoring rules. We wrote the
[exploratory challenge](challenge.md) locally after seeing the primary
results and before calculating its thresholds. It was
[posted](https://github.com/weals-theater/whales2human/commit/8563aab0352535613bedbc5950fac3a2d0f98bd9)
after the calculation began. It has no vote in the decision.

## Where the records went

The 31 files have 410,270 kept click marks on 1,040 local tracks over
101 UTC dates, grouped into 45 runs, plus 3,123 marks labelled as repeats.
The 122,960 ordered pair cutoffs include all pairs within each stretch,
even at times with no recent clicks. Missing histories took out 116,900,
large prior steps another 624, bearings within 15° another 2,432.
No further pair was removed by the shared-click or echo screen. We apply
the prior step limits before the direction checks. T-5205 applied them
later, so the intermediate exclusion counts differ. The 3,004 eligible
pairs represent 2,603 targets.

| Regular intervals in target | Targets | Pair rows |
| --- | ---: | ---: |
| None, no assigned click | 105 | 121 |
| None, at least one assigned click | 119 | 140 |
| One | 97 | 111 |
| Two | 122 | 139 |
| Three | 134 | 162 |
| Four | 130 | 150 |
| At least five, step larger than 0.30 in magnitude | 83 | 92 |
| T-5205 retained | 1,813 | 2,089 |

Of the 264 short estimates, 48 needed clipping. Using only the first
three retained intervals on each original target changed its clipped
step by a median 0.02594 log units (90th percentile 0.10000).
For the last three these numbers were 0.02474 and 0.09427. These
subsets use the original regularity filter. They cannot mimic missing
clicks that double an apparent interval.

Of 443 targets with fewer than three regular intervals, four had no
next bin in the stretch, 306 lacked five regular intervals there and
two adjacent changes capped at 0.30 could not span the flanks in two
other cases. **131** gaps remained. One had no choice of value under
the bracket. At CQSH on 26 March 2024, stretch 18:50 UTC, target
track 3 at 280 s with companion 1 had zero regular intervals. Its
allowed step was −0.3000 to −0.0377. Even the sign there is imposed
by the two flanks and the step limit.

If every short estimate is instead treated as unknown, 244 of 707
gaps qualify. The slope on 2,140 targets can reach +0.03171, and about
+0.03858 at most across deletions. This changes the sign of the upper
bound but still misses the benchmark.

## Why the limits are attainable

On each retained target i with k companions, let r be the residual of
the companion's previous change x after weighted regression on a constant,
the target's previous change and its previous log interval. Each pair
has weight 1/k. The coefficient of x in the outcome regression is

```text
D = sum over all pairs of r² / k
c_i = (sum over companions of r / k) / D
slope = sum over targets of c_i times y_i
```

The denominator keeps the variation between companions. Each target
has a single outcome y_i. Choosing its upper endpoint if c_i is
positive and its lower endpoint otherwise maximizes the sum. Reversing
the choices gives the minimum. This is exact for the specified boxes
and fixed histories. It need not describe a trajectory that a tracker
would reconstruct from edited audio.

The wide calculation assigns any step of at most 0.30 in magnitude to
each of the 443 targets, subject to the interval limits in the plan.
The slope goes from −0.02590 at zero assigned change to a maximum of about
+0.35472. Relative to zero, the 21 largest possible gains fall short.
The top 22 suffice. A different question minimizes the root mean
square change over **all 443**. For a nonnegative multiplier λ each
step minimizing squared change minus twice λ times slope is λ times
its coefficient, clipped to its allowed limits. Raising λ until the
slope reaches +0.044 gives the least RMS change, **0.040270**.
Both constructions use the observed companion histories to choose
favourable signs.

## Checks against other explanations

**Timing control.** Moving each companion's recent change by half the
eligible sequence within that same ordered pair retained 1,355 targets
from 18 runs for the primary calculation. On those targets the actual
slope ranged from −0.07085 to −0.03011, the shifted slope from +0.00274
to +0.04155. The difference with the same outcomes in both fits ranged
from −0.10231 to −0.04294. In the wide calculation on 1,476 targets,
the difference spanned −0.48462 to +0.36175. A rotation can use later
observations and disturb trends. These are no tests of active avoidance.

**Paces outside the neighbouring range.** Among 1,322 measured targets
with eligible flanks, 708 lay outside the two neighbouring paces,
45 failed the second step cap, and 26 did both. Distance beyond the
neighbours had median 0.00390 and 90th percentile 0.06937 log units
including zeroes. Among the 708 outside, these were 0.03002 and 0.10536.

The [post-hoc calculation](wide.txt) keeps the same 131 gaps and widens
the bracket in both directions by q. It always limits the first change.
For example, if the neighbouring log paces are −0.50 and −0.40,
q=0.05 allows the middle one to range from −0.55 to −0.35.

| Second step ≤0.30 in magnitude | Maximum at q=0.06937 | Least q to reach +0.044 | Least q after any one run is dropped, range | Masked distances above the full-sample q |
| --- | ---: | ---: | ---: | ---: |
| Required | +0.01598 | 0.15537 | 0.12388 to 0.17812 | 19/1,322 |
| Unrestricted | +0.01980 | 0.13318 | 0.10989 to 0.15186 | 38/1,322 |

The displayed q=0.06937 is rounded. Both fits use the full percentile.
In the first row another 38 measured targets within that distance
failed the second cap. If the allowance can be as large as 0.30 but
only a subset of gaps may go outside, at least 39 must do so with
the second cap and 26 without it. The masked checks use measured
targets whose first steps already passed the parent screen. Their
distribution does not bound the actual errors in missing records.

## Credit and scope

Ocean Networks Canada Society, [S-ONC-BOX](../../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays),
CC BY 4.0, 16 hydrophone DOIs there. We used @abarsegov's
[T-4259](../pacific-boxes/README.md) 2024 click and direction tables for
BACNH, CQSH, CBCH and KEMFH, shared with T-4368 and T-5205. The
[original screen](../pacific-boxes/refill.py) lost some crowded files.
All observations are reused. Unknown propagation delays, reflections,
common dive conditions and unfinished source assignment leave the
[listener question](../../theories/current/listener-summary.md) open.
No raw sound or new source rows distributed.
