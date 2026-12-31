# A single pair breaks two geometric explanations

T-5051 · 30 December 2026 · @weals-theater with OpenAI Codex  
[Plan](plan.md#can-a-newly-admitted-pair-defeat-three-different-acoustic-models)
· [All inequalities](world.txt) · [Checked examples](world_fit.txt)

**Both split clocks exclude the two earlier models with all 237 pairs.**
That still holds after any one omission of indices 14 to 21.
Omitting 13 alone restores *feasibility*. Reusing the old receiver
paths fails even then. New rational paths work, including the
separate third-source test. This is an outcome-selected comparison
on one reused encounter. It does not validate deleting a pair or
identify an animal, a ray, a call or a response.

## What changes

In each row count unordered comparisons between two retained pairs.
D counts disjoint one-source emission intervals under
[T-3461](../direct-worlds/plan.md) at 0.5 and 1 ms per reading.
S counts fixed-ray contradictions under
[T-3379](../smooth-source/plan.md) at 5 and 10 m/s, with 0.5 ms per
reading. Switch allows the source to stay stationary and either
receiver to change rays. The models differ in clocks and motion.

| Selection | Pairs / series | D 0.5 / 1 | S 5 / 10 | Switch 5 / 10 | T-3461 direct floor / allowing echoes, m |
| --- | ---: | ---: | ---: | ---: | ---: |
| First control | 156 / 34 | 3 / 0 | 3 / 3 | 0 / 0 | 6.71 / 0 |
| Second original | 226 / 42 | 10 / 2 | 19 / 9 | 0 / 0 | 18.50 / 13.78 |
| Click repair | 228 / 42 | 10 / 2 | 19 / 9 | 0 / 0 | 18.50 / 13.78 |
| Full, either clock | 237 / 44 | 94 / 86 | 143 / 93 | 124 / 84 | 318.55 / 315.45 |
| Omit 13, either | 236 / 43 | 10 / 2 | 19 / 9 | 0 / 0 | 18.50 / 13.78 |
| Omit any one of 14–21 | 236 / 44 | 93 / 85 | 142 / 92 | 123 / 83 | 318.55 / 315.45 |
| Omit all nine, either | 228 / 42 | 10 / 2 | 19 / 9 | 0 / 0 | 18.50 / 13.78 |

All masks act after selection and veto. Indices in [world.txt](world.txt)
are zero-based on each original panel. `drop all` means all pairs kept,
`drop nine` means 13–21 omitted. `whole` counts additional one-series
omissions leaving at least one D contradiction. `same` counts
within-series contradictions. `two` indicates whether the series
graph allows two labels before and after adding the parent's strict
two-receiver span overlaps. These lines give D counts and largest
gaps in ms. S gives counts, maximum positive excess in ms and the
first maximizing indices and A-side file lines. The switch value
is a lower bound on that excess. Displayed bounds are truncated
down at six places. The two split clocks were computed separately.

## Why one pair is enough for T-3461

Keep the published affine B clock. On every local time interval,
multiply the corrected increment by a factor between 1495/1505
and 1505/1495, accounting for both signs. A common emission
increment for a single moving direct source has to lie in both
intervals. The original second excerpt's maximum gap at 0.5 ms is
2.1625 ms. It becomes 181.0854 ms with accumulated starts and
181.0814 ms with S01 starts. Removing 13 restores 2.1625 ms.
The integer sign test agrees on every conflicting index and gap
with the [parent envelope](../direct-worlds/sample.py).

On either full list, all 44 whole-link deletions leave at least one
one-source conflict at each tolerance. The same is true of all
43 at 0.5 ms after removing 13, and 41 of 43 at 1 ms. No conflict
is internal to a series. With 13 retained the graph already fails
two-colouring at 0.5 ms. At 1 ms it permits two labels until the
required span overlaps are included. Removing 13 admits two labels
in both versions. Colouring alone gives no geometry.

The stronger obstruction uses only the two marks of pair 13.
Let Δ be the absolute corrected arrival difference reduced by the
timing allowances, floored at zero. A direct model needs simultaneous
receiver separation at least (1500−5)Δ, in consistent units. Even if
each emission can have a different origin, a reflection can add
at most twice the later receiver's depth to its range. A reflection
at the earlier receiver only reduces the signed difference. Subtract
twice the later depth cap from that floor and clip at zero. The cap
uses the nearest local pressure sample, 1 m allowance and movement
at the speed limit through the time to that sample plus 0.5 ms,
multiplying B time by its positive clock slope. At 0.5 ms the
result above 315 m rules out even the secondary 40 m limit. This
holds for direct and reflected paths regardless of source count.

## Why ray changes do not rescue T-3379

Recompute the midpoint of the observed B−A range after each mask.
With 13 present it shifts by +105.8574 ms relative to the original
second excerpt. With 13 absent it returns to the old value. This
is a clock with no drift. A fixed offset cancels in the difference
tests and still matters when constructing actual trajectories.

For each local signed increment T use the nearest pressure caps
Z at both endpoints, now with that model's own speed and clock.
A stationary source sees distance change bounded by the receiver's
displacement. With a ray switch reflect one receiver endpoint
instead. The squared displacement increases by four times the
product of endpoint depths. Thus in mm and ms an upper bound is

```text
M = sqrt( V² (|T| + 1)² + 4 Z_i Z_j ).
```

If 1500 (|T_A − T_B| − 2) exceeds M_A + M_B, no assignment
works. This includes both common-ray choices. Round depth caps
upward at a resolution of 1 nm or finer. Compare by squaring with
a sign check and independently bound each square root by adjacent
integers. Fixed-ray counts and maxima also agree with
[the archived calculation](../smooth-source/verify.py).
With all 237 pairs, the maximum switch excess at 10 m/s is at
least 179.1300 ms for accumulated starts and 179.1260 ms for S01.
Even omitting 14 leaves a contradiction above 178 ms at indices
13 and 15. The separate T-3444 test further allows source motion.

## What does fit after omitting 13?

[Certificates](world_fit.txt) use all 156 or 226 original pairs,
then 228 and each 236. The two full repairs with nine omissions
are checked to equal the 228 selection exactly. Both original
readers verify their input pins. Each retained series is keyed by
the A-side line. The [shared selector](panels.py) compares the
transport of both endpoints with their lineage. Map each original
reflection to its corresponding mark and check that the pressure
windows computed on new marks coincide with the old slices.

On the two extra marks of click repair, direct paths on both tags
work with every old trajectory. The eight additional readings
on each tag in the 236 versions fail on the old tracks. We tried
both direct emitters and all four direct/reflected combinations
of the one-source example per new pair. The certificate log counts
individual compatible new pairs before any joint checks. No such
local count is used as a feasibility certificate.

We therefore generated fresh rational receiver controls separately
for the two 236 versions. Keep sources, quartet assignments,
earlier ray choices and bisector rules, with both new arrivals
direct for every new pair. The new series takes the first source.
We used the published linear proposal routines and verified the
resulting rounded controls. Solver success alone never counts.

* **T-3461.** The earlier three-account example and the separate
  five-account example both pass on each 236 list. For each
  construction the single-source model with reflections and the
  direct ABAB and ABBA assignments have equal ranges throughout all
  allowed arrival intervals. In the five-account construction the
  two extra assignments place the five pairs on A line 2184 at
  the third source. Verify equality using every relevant spline
  control, since squared range differences are affine in receiver
  position. This transfers the same distinct rational emissions
  and strict bisected arrivals to every assignment. Check each
  direct assignment's overlap, order and non-interleaving separately.
  Source separation, depth, range, pressure, motion and 20 m receiver
  separation are checked by the [parent primitives](../direct-worlds/proof.py).
* **T-3379.** Both the 14- and 15-reflection models have new
  rational controls. Each passed the [full verifier](../smooth-source/verify.py)
  at 5 m/s and 2 m/s², which also meets 10 m/s and 10 m/s². As in
  the parent, opposite fixed radii in plan view realize distinct
  azimuths. This model imposes no simultaneous separation cap.

## Replay

Start from the same private input folder D as the other modules,
with [the selectors](panels.py) and the two [source](../direct-worlds/README.md#external-inputs)
[sets](../smooth-source/README.md#inputs) in place. Copy the
repository's `experiments/direct-worlds` and `experiments/smooth-source`
under D/experiments too. The scripts verify the two sample readers,
both verifiers, all six archived JSON proposals and both search
programs. The [inequality run](world.py) needs no solver.
[The fit run](world_fit.py) regenerates fresh proposals using SciPy
HiGHS. The reference run used Python 3.12.16, NumPy 2.3.5 and
SciPy 1.17.0. Different solver builds can propose different paths.
A failed fit leaves that construction open. Neither the search
nor its numerical tolerances enter any exclusion.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=experiments/pair-stress
python3 -IB "$p/world.py" "$D" | diff -u "$p/world.txt" -
python3 -IB "$p/world_fit.py" "$D" | diff -u "$p/world_fit.txt" -
```
