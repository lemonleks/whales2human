# Can peak extraction recover pairs that B, R and S all miss?

2026-12-31 · @eugeneasib with OpenAI Codex · synthetic methods

**Yes for paired recovery. H400 still fails the coverage requirement.**
At 202 ms the smallest improvement over an answer-key choice of the
previous readers was 8.25 percentage points (paired 95% limits 5.25 to
9.75) across the four planned challenges. With the same absolute floor
the minimum advantage over B was 3.75 points. Neither changing the floor
alone nor masking isolated spikes alone explains the result.

## Why compare peak lists?

[T-5172](https://github.com/DenisSergeevitch/whales2human/pull/5172)
found that changing readers could leave one direction almost entirely
unreported. Even an answer-key choice had only 136 burst P5 pairs on its
240 groups. We knew those counts. The new comparison shares the model
and reference methods, with entirely new synthetic backgrounds and no
shared recordings. A new front end could recover a weak peak missing from
every reader. Lowering a threshold could also increase false completions.

[Prospective plan](https://github.com/eugeneasib/whales2human/blob/233ea2c563fd6bbb10f09d4ea8a9fda0c971d195/experiments/robust-peaks/plan.md) ·
[Code](https://github.com/eugeneasib/whales2human/blob/579c412aece9d7ef5ca652e7c63c49ccb0ed432b/experiments/robust-peaks/run.py) ·
[Choice](https://github.com/eugeneasib/whales2human/blob/953709f36dccdff6827bdd5a8067c1a6a20e0c4b/experiments/robust-peaks/selection.txt) ·
[Control](https://github.com/eugeneasib/whales2human/blob/04c170765894b45d6638e3209bce97833cf7e39a/experiments/robust-peaks/control.txt) ·
[Primary comparison](https://github.com/eugeneasib/whales2human/blob/60a552b150dbc5800ccc4d4fc9b1d48c7d809986/experiments/robust-peaks/evaluation.txt) ·
[Reproduction and full tables](../../experiments/robust-peaks/README.md)

One complete four-channel window is available at decision time. H400
masks isolated spikes, whitens the signal and uses the largest signed
correlation from nine frequency and delay templates. It retains B's
competing-train removal, assignment and rejection rules. The absolute
floor is 4.00, also subject to the relative floor of 40% of the median.
An ambiguous assignment does not give a full label. A unique assignment
can still be wrong. For fixed correct assignments and timestamp errors
at most e, each difference of two gaps changes by at most 4e. If every
absolute difference between true gaps exceeds 4e, all six signs are
preserved. This bound says nothing about a wrong assignment.

In development (120 groups), each family had 39 weak pairs beyond the old
ceiling. All 39 lacked edge support at 4.25 and ten lacked it even at the
search cut. Of 47 missed burst pairs per family, 43 W2 and 42 P5 lacked
interior support at 4.25. H400 and H425 were the only two of five floors
with zero excess over the false-label and wrong-pair limits. Their
smallest gains were 13 and four pairs. We froze H400 before generating
the 400 test groups. Nothing was retuned.

## Paired test

[S4955M](../../SOURCES.md#s4955m), @eugeneasib (2026), repository MIT terms,
as used in [T-5172 at 25db07c](https://github.com/eugeneasib/whales2human/tree/25db07cbb8ec34af22ce25b141a72da41cf96865/experiments/signal-choice).
One simulated target, no competing source. Weak scales both endpoints
to 60%. Burst increases noise amplitude by 50% and adds six signed
spikes per channel. Both combines these changes. Solo has neither.
All 120 windows per group enter together. No exclusions. A correct pair
requires a full correct label and six correct signs in each direction.

The ceiling allows a separate choice among B, R and S for each direction
after seeing the truth. The shared choice and separate choice recovered
exactly the same set of correct pairs as B in every cell. This statement
concerns the pair sets only. The ceiling has no false-label rate.

Counts are per 400. Gains and losses refer to H400 versus the separate
ceiling. Each triplet gives change in percentage points and two 95% limits.

| Mode and family | D2 | Ceiling | H400 | Gained | Lost | Change vs ceiling | Change vs D2 |
|---|---:|---:|---:|---:|---:|---|---|
| solo/W2 | 317 | 366 | 387 | 21 | 0 | 5.25 / 3.25 / 7.5 | 17.5 / 14.25 / 20.75 |
| solo/P5 | 286 | 368 | 384 | 16 | 0 | 4 / 2.25 / 6 | 24.5 / 21 / 28 |
| weak/W2 | 263 | 264 | 299 | 36 | 1 | 8.75 / 6 / 11.5 | 9 / 5.5 / 12.5 |
| weak/P5 | 244 | 259 | 296 | 39 | 2 | 9.25 / 6.25 / 12.25 | 13 / 9.5 / 16.5 |
| burst/W2 | 202 | 234 | 267 | 37 | 4 | 8.25 / 5.25 / 11.25 | 16.25 / 12.25 / 20.25 |
| burst/P5 | 174 | 233 | 269 | 38 | 2 | 9 / 6.25 / 12 | 23.75 / 19.5 / 28.25 |
| both/W2 | 139 | 152 | 176 | 32 | 8 | 6 / 3 / 9.25 | 9.25 / 5.75 / 13 |
| both/P5 | 127 | 148 | 171 | 30 | 7 | 5.75 / 3 / 8.75 | 11 / 7.5 / 14.5 |

The primary statistic is the minimum of four paired differences (weak
and burst, each family). We recomputed that minimum in each of 10,000
shared group resamples stratified by target level. The worst gain over
the ceiling exceeded the five-point target and its lower limit exceeded
zero. Against D2 the same minimum was 9 points (5.5 to 12.5).
Cell-specific intervals are pointwise. The paired counts reflect reuse
of the same background across methods. Rows must not be pooled.

## Refusals and false completions

H400 passed all criteria in only two of eight cells, both solo.
Every perturbed cell missed the 360-pair minimum. In burst, 46 W2
and 39 P5 groups gave only one full label, above the limit of 20.
W2 had 286 forward and 294 reverse reports. This two-point difference
meets the directional limit even with 46 unilateral groups.

The first three counts are forward only, reverse only and both refused,
out of 400, with zero wrong full reports on complete targets. Partial
labels count as refusals. The omission counts are false complete labels
across 4,000 windows per cell. The last column is an exploratory paired
difference in omission rates, H400 minus B, in percentage points.

| Cell | F only | R only | Both refused | H refusals /800 | D2 omissions | B omissions | H omissions | Change vs B |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| solo/W2 | 5 | 3 | 5 | 18 | 17 | 3 | 13 | 0.25 / 0.1 / 0.425 |
| solo/P5 | 4 | 5 | 7 | 23 | 7 | 3 | 13 | 0.25 / 0.075 / 0.45 |
| weak/W2 | 1 | 0 | 100 | 201 | 15 | 5 | 12 | 0.175 / 0.05 / 0.325 |
| weak/P5 | 1 | 1 | 102 | 206 | 4 | 1 | 11 | 0.25 / 0.1 / 0.425 |
| burst/W2 | 19 | 27 | 87 | 220 | 57 | 46 | 18 | -0.7 / -1.125 / -0.275 |
| burst/P5 | 22 | 17 | 92 | 223 | 36 | 41 | 20 | -0.525 / -0.95 / -0.1 |
| both/W2 | 2 | 2 | 220 | 444 | 45 | 38 | 10 | -0.7 / -1.1 / -0.325 |
| both/P5 | 4 | 4 | 221 | 450 | 27 | 35 | 14 | -0.525 / -0.925 / -0.15 |

Omission errors fell in burst and rose in weak versus B. Each H400
position stayed at or below 5/800, against a limit of 16/800.
The one false swap was in weak W2 (1/800). No full labels occurred
on noise or endpoints alone (each 0/400 per mode). A zero count does
not establish zero risk.

## Which change helped?

Compare H400 with T (B peaks at 4.00), F (new peaks at 4.25) and M
(H400 without masking). Each pair of numbers shows gains / losses
for H400. [All counts and intervals](../../experiments/robust-peaks/ablation.txt)
include the negative controls.

| Cell | T pairs | vs T | F pairs | vs F | M pairs | vs M |
|---|---:|---|---:|---|---:|---|
| solo/W2 | 379 | 11 / 3 | 380 | 7 / 0 | 387 | 0 / 0 |
| solo/P5 | 374 | 10 / 0 | 377 | 7 / 0 | 384 | 0 / 0 |
| weak/W2 | 284 | 20 / 5 | 282 | 17 / 0 | 299 | 0 / 0 |
| weak/P5 | 278 | 24 / 6 | 280 | 16 / 0 | 296 | 0 / 0 |
| burst/W2 | 250 | 25 / 8 | 256 | 11 / 0 | 261 | 9 / 3 |
| burst/P5 | 253 | 23 / 7 | 252 | 17 / 0 | 266 | 8 / 5 |
| both/W2 | 164 | 23 / 11 | 159 | 17 / 0 | 175 | 8 / 7 |
| both/P5 | 162 | 21 / 12 | 155 | 16 / 0 | 172 | 6 / 7 |

Minimum primary improvements were 3.75 points versus T (1 to 4.75),
2.75 versus F (1.25 to 4) and zero versus M (−1 to 0). The new
peak list adds value at a matched absolute floor. The lower floor
also contributes. Masking made no change to the weak pair sets and
had a small uncertain benefit in burst. In combined P5 it lost one
more pair than it gained. These fixed diagnostics do not isolate
individual effects of the template bank and whitening.

## Where the new list still fails

Each row has 200 groups. Low and high are the two generator amplitude
strata, distinct from the weak-endpoint perturbation. The support
vectors for gained and lost pairs list counts in this order — neither
list, B only, H only, both. Support requires a peak at the reader's
absolute floor within four samples of **each** of the ten true stamps
before allocation. This is a diagnostic with access to the answer key.
It does not test which peaks were actually assigned.

| Level | Cell | Ceiling | H400 | Change and limits | Gained | Lost | Gain support | Loss support |
|---|---|---:|---:|---|---:|---:|---|---|
| low | solo/W2 | 166 | 187 | 10.5 / 6.5 / 15 | 21 | 0 | 1, 0, 20, 0 | 0, 0, 0, 0 |
| low | solo/P5 | 169 | 184 | 7.5 / 4 / 11.5 | 15 | 0 | 0, 0, 15, 0 | 0, 0, 0, 0 |
| low | weak/W2 | 69 | 101 | 16 / 10.5 / 21.5 | 33 | 1 | 1, 0, 32, 0 | 0, 1, 0, 0 |
| low | weak/P5 | 67 | 99 | 16 / 10.5 / 21.5 | 33 | 1 | 2, 0, 31, 0 | 0, 1, 0, 0 |
| low | burst/W2 | 37 | 68 | 15.5 / 10 / 21 | 34 | 3 | 4, 0, 30, 0 | 0, 3, 0, 0 |
| low | burst/P5 | 37 | 70 | 16.5 / 11.488 / 22 | 34 | 1 | 3, 0, 31, 0 | 0, 1, 0, 0 |
| low | both/W2 | 4 | 12 | 4 / 1 / 7 | 9 | 1 | 1, 0, 8, 0 | 1, 0, 0, 0 |
| low | both/P5 | 1 | 7 | 3 / 0.5 / 6 | 7 | 1 | 1, 0, 6, 0 | 1, 0, 0, 0 |
| high | solo/W2 | 200 | 200 | 0 / 0 / 0 | 0 | 0 | 0, 0, 0, 0 | 0, 0, 0, 0 |
| high | solo/P5 | 199 | 200 | 0.5 / 0 / 1.5 | 1 | 0 | 0, 0, 1, 0 | 0, 0, 0, 0 |
| high | weak/W2 | 195 | 198 | 1.5 / 0 / 3.5 | 3 | 0 | 0, 0, 2, 1 | 0, 0, 0, 0 |
| high | weak/P5 | 192 | 197 | 2.5 / 0 / 5 | 6 | 1 | 0, 0, 3, 3 | 0, 0, 0, 1 |
| high | burst/W2 | 197 | 199 | 1 / -1 / 3 | 3 | 1 | 0, 0, 2, 1 | 0, 0, 0, 1 |
| high | burst/P5 | 196 | 199 | 1.5 / -0.5 / 4 | 4 | 1 | 0, 0, 3, 1 | 0, 0, 0, 1 |
| high | both/W2 | 148 | 164 | 8 / 3 / 13.5 | 23 | 7 | 1, 0, 21, 1 | 1, 5, 0, 1 |
| high | both/P5 | 147 | 164 | 8.5 / 3.5 / 13.5 | 23 | 6 | 1, 0, 21, 1 | 1, 4, 0, 1 |

Under burst H400 recovered 68 and 70 pairs in the low stratum versus 199
and 199 in the high stratum. With both perturbations it recovered only
12 and 7 in the low stratum. For 187 low W2 and 192 low P5 groups
neither method succeeded in that combined condition. In every such
group neither list supported all ten stamps. The four-sample proxy can
also miss a successful assignment, as the gain columns show.

## Scope and next test

A second implementation checked all 480 implementation windows and
four shuffled windows in each development and test group (480 and
1,600 respectively). An independent counting program checked the
64 test tables, 48 paired comparisons and the six minima. Separate
programs checked 880 marginal rates with percentile limits and 16
level-specific tables. These are computational checks by Codex. External
replication of H400 remains open.

Reject H400 for general use. A future development test could require
coherent evidence at several candidate times before admitting a weak
edge. Reject that approach if paired coverage does not improve at the
same omission limits or unilateral reports still exceed 5%. It needs
new groups and a frozen rule. No inference about overlapping sources,
field sensitivity, individual callers, recipients or behavior follows.
