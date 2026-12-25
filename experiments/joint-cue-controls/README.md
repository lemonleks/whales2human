# T-2728 · Which caller values can your control move?

[Result](../../theories/current/joint-cue-controls.md) · [Plan](plan.md) · [PR](https://github.com/DenisSergeevitch/whales2human/pull/2728)
· [Reply tempo](../../theories/current/shared-rhythm.md#does-the-cue-predict-reply-tempo)
· [Count and type](../../theories/current/coda-choice-summary.md)

## Reuse the check

Use [audit.py](audit.py) on the eligible **ordered** rows before
opening outcomes. Each needs a stable row ID, date tag, recording,
local role and stratum k. Provide the same rows in each fold and a
function `project(view, order)` returning the final numeric cue after
moving the caller values by index and combining them pointwise with
fixed history. The function may use training-only transforms. It must
not propagate changes to other rows. For simple cues it can return
`np.array([c["f"] for c in view])[order]`. See [check.py](check.py)
for a many-to-one example.

1. `inspect(rows, views, project)` returns two flags for **possible**
   crossings under S and R, a flag for a change in the actual cue under I
   in any fold, the exact probability of unchanged model inputs under I
   and the legal offsets. For a sequence of strata k, a cyclic shift is
   in both groups of index permutations exactly when it returns k to
   itself. For example, ABAB allows 0 and 2, AABB only 0.
2. Count the shifts preserving every projected cue in each sequence.
   Multiply the fractions across independently shifted sequences.
   This gives a lower bound on the inclusive exact tail of **any**
   deterministic statistic using only those cues and otherwise fixed
   inputs. Different cue vectors might tie too. Counting distinct
   outputs as equiprobable can fail after a many-to-one comparison.
3. If the bound exceeds the cutoff, even an ideal score cannot pass the
   exact test. Monte Carlo variation can obscure this. Otherwise check
   which dates and speakers actually contribute, verify the proposed
   invariance and simulate plausible alternatives. A small movable
   fraction alone is no power estimate. Linkage, eligibility, elapsed
   time and complete calling histories are outside this index check.

## Replay

From repository root, Python 3.12.16 and NumPy 2.3.5 here. Point D
at a writable directory outside the checkout. No downloaded code.
The two source tables are needed only for the field audit.

```sh
export OPENBLAS_NUM_THREADS=1
P=experiments/joint-cue-controls
python3 -I "$P/check.py"
python3 -I "$P/simulate.py" --cases > "$D/sim.tsv" 2> "$D/first.tsv"
python3 -I "$P/serial_exact.py"
python3 -I experiments/number-scope/make.py "$D/dialogues.csv" "$D/roles.csv" "$D/split.csv"
python3 -I "$P/audit.py" "$D/dialogues.csv" --full
python3 -I "$P/audit.py" "$D/split.csv" --split --full
python3 -I "$P/boundaries.py" "$D/dialogues.csv" "$D/split.csv"
```

Expect `OK`, then `# ordinary gates True True True pass` at the end of
sim.tsv. The optional first.tsv contains toy predictions only. Without
`--full` the audit skips the two 1,000-draw comparisons and the extra
tempo fit. No manual matching. Write outputs to unused paths.

- [S01](../../SOURCES.md#s01-dominica-dialogues) · save [Sharma et al. 2024](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) as dialogues.csv, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. DSWP collection and original labels by Gero and team, curated with Sharma and Project CETI. Article and matching [Zenodo release](https://doi.org/10.5281/zenodo.10817697) CC BY 4.0. GitHub table terms separate and unclear.
- [S19A](../../SOURCES.md#s19a-retagged-deployment) · save [Assayag, Gero, Paradise and Diamant's reannotation](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as roles.csv, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. DSWP, same recordings. Repository says Apache 2.0 and README says MIT. Separate table terms unclear. No redistribution.
- [T-2623](../number-scope/README.md) assigns conversation IDs by nearest marked time on the tag in four files. Eight matches exceed 2 ms. Treat this as a context sensitivity, including for the wearer. Derived split.csv SHA-256 `b7013c22dbb8baaf3d834ede29ca33bfa72933671dab76d5a277df52e5b1a1d2`. Only REC changes. Both versions are checked separately before calling the original reader.

## Which tests share this problem?

These are the twenty corrected builders in [T-2103](../reply_power.py)
after [T-240](../../theories/failed/final-slowdown.md). All share the
same seven development date groups, equal-date held-out scoring
(#251 has cases on six), two controls and 1/420 cutoff. S conditions
on date and k, R on REC and local role. k is caller count class
(≤3, 4, 5, 6–9, ≥10) except for #251/252/257/261 (recipient history),
#256 (clicks heard), #258 (also recent activity), and #262 (constant).
#261/262 relearn rarity, #251/257 combine caller and recipient values.

Gain is the original reduction in loss, with different targets and
units. S/R count indices that can cross a recording or role / stratum.
I counts **movable cue values** over cases. Dates count dates with any
movement. Max is the most such positions in one REC × role. Split
rebuilds development cases. Later uses the six original spent dates.

| Study | Gain | S / R | I | Dates | Max | Split I | Later I |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [#250](https://github.com/DenisSergeevitch/whales2human/pull/250) Length change | -0.00001385 | 511 / 332 | 159/515 | 7 | 10 | 232/493 | 104/149 |
| [#251](https://github.com/DenisSergeevitch/whales2human/pull/251) Direction | -0.00532157 | 141 / 104 | 6/149 | 2 | 2 | 9/145 | 6/33 |
| [#252](https://github.com/DenisSergeevitch/whales2human/pull/252) Count transition | -0.00065574 | 552 / 381 | 32/561 | 5 | 10 | 59/541 | 17/163 |
| [#253](https://github.com/DenisSergeevitch/whales2human/pull/253) Ending | +0.00091331 | 528 / 342 | 158/531 | 7 | 10 | 235/512 | 107/155 |
| [#254](https://github.com/DenisSergeevitch/whales2human/pull/254) Faster | -0.00074475 | 1665 / 1134 | 505/1670 | 7 | 17 | 695/1633 | 244/412 |
| [#255](https://github.com/DenisSergeevitch/whales2human/pull/255) Caller’s run | +0.00123829 | 1486 / 1031 | 427/1496 | 7 | 18 | 579/1394 | 201/331 |
| [#256](https://github.com/DenisSergeevitch/whales2human/pull/256) Interruption | -0.00030432 | 890 / 747 | 3/896 | 1 | 3 | 3/856 | 3/157 |
| [#257](https://github.com/DenisSergeevitch/whales2human/pull/257) Match | -0.00079994 | 552 / 381 | 30/561 | 5 | 10 | 53/541 | 17/163 |
| [#258](https://github.com/DenisSergeevitch/whales2human/pull/258) Quiet opening | -0.00011458 | 1407 / 1250 | 0/1429 | 0 | 0 | 2/1289 | 0/307 |
| [#259](https://github.com/DenisSergeevitch/whales2human/pull/259) First gap | -0.00057931 | 1642 / 1109 | 503/1646 | 7 | 17 | 693/1609 | 238/406 |
| [#260](https://github.com/DenisSergeevitch/whales2human/pull/260) Quick return | +0.00054338 | 644 / 408 | 200/647 | 7 | 9 | 288/628 | 136/183 |
| [#261](https://github.com/DenisSergeevitch/whales2human/pull/261) Rare answer | +0.00087551 | 552 / 381 | 39/561 | 5 | 10 | 66/541 | 17/163 |
| [#262](https://github.com/DenisSergeevitch/whales2human/pull/262) Rarity | -0.00068939 | 1670 / 0 | 1165/1670 | 7 | 269 | 931/1633 | 171/412 |
| [#263](https://github.com/DenisSergeevitch/whales2human/pull/263) Regular | -0.00046608 | 1642 / 1109 | 503/1646 | 7 | 17 | 693/1609 | 238/406 |
| [#264](https://github.com/DenisSergeevitch/whales2human/pull/264) Regular reply | -0.00010429 | 528 / 342 | 158/531 | 7 | 10 | 235/512 | 107/155 |
| [#265](https://github.com/DenisSergeevitch/whales2human/pull/265) Speedup | -0.00024394 | 1299 / 669 | 607/1307 | 7 | 25 | 841/1239 | 269/318 |
| [#267](https://github.com/DenisSergeevitch/whales2human/pull/267) Repeated type | -0.00126945 | 1486 / 1031 | 382/1496 | 7 | 18 | 517/1394 | 184/331 |
| [#268](https://github.com/DenisSergeevitch/whales2human/pull/268) Switch | -0.00113945 | 514 / 332 | 42/518 | 5 | 9 | 57/496 | 19/149 |
| [#269](https://github.com/DenisSergeevitch/whales2human/pull/269) Tempo | +0.01282153 | 556 / 364 | 166/559 | 7 | 10 | 246/539 | 114/163 |
| [#274](https://github.com/DenisSergeevitch/whales2human/pull/274) Duration | -0.02900942 | 556 / 364 | 166/559 | 7 | 10 | 246/539 | 114/163 |

All loss comparisons are descriptive. Rows overlap between studies.
Exact unchanged mass exceeds 1/420 for #251, #256 and #258 on
development, plus #252, #257, #261 and #268 on later dates. Same lists
after splitting. #267's gain sign change on rebuilding is already in
[T-2623](../number-scope/README.md). The 19/20 breadth result clears
the planned 11/20 threshold. No reclassification of the old tests.

## Influence

Losses below are baseline → cue. Omit removes the date **and refits**
the remaining folds. The older reports also gave averages dropping a
date after fitting. Local labels cannot support animal-level deletions.
The audit prints the largest movable group on each date. Group size
bounds leverage on counts only.

| Tag | #264 I | Loss | Omit gain | #269 I | Loss | Omit gain |
| --- | ---: | --- | ---: | ---: | --- | ---: |
| 106a | 7/26 | .04345 → .04332 | −.000076 | 7/26 | .50621 → .48027 | +.00864 |
| 114b | 9/9 | .00164 → .00112 | −.000207 | 9/9 | .03026 → .01750 | +.01271 |
| 119a | 2/5 | .00551 → .00562 | −.000147 | 6/8 | .27706 → .23631 | +.00755 |
| 061b | 40/311 | .02597 → .02835 | +.000714 | 44/336 | .14833 → .14291 | +.01392 |
| 078a | 31/46 | .01207 → .01162 | −.000169 | 31/46 | .07677 → .07575 | +.01560 |
| 085a | 42/88 | .01518 → .01481 | −.000680 | 42/88 | .20523 → .20428 | +.01603 |
| 090a | 27/46 | .00909 → .00880 | −.000104 | 27/46 | .08618 → .08326 | +.01466 |

Of 2,491 calls, #264/#269 exclude 41/7 for short or invalid series,
1,208/1,222 for overlaps, 564/569 without a listed reply in ten seconds
and 147/134 for reply or history validity. This does not establish
silence. The original S/R/I/C numerators out of 1,001 are 307/781/352/256
and 7/31/86/4. On split rosters they are 199/847/570/546 and
14/578/60/546. Adding recent tempo to #269 leaves +.000093 after
splitting. The 2 March tag accounts for all 19 and 20 lost cases.

**Post hoc.** Following the change from 4 to 546, [boundaries.py](boundaries.py)
extends the first 1,000 draws to 10,000. This crosses each fixed
#269 roster with each grouping by source row. Only group membership
for the draws changes across columns. Counts include the observed
assignment. Near the cutoff, 26/10,000 random exceedances give a
95% Wilson interval .00178–.00381 for the conditional tail.

| Frozen case table | Gain | Original C / R | Conversation C / R |
| --- | ---: | ---: | ---: |
| Original, 559 | +.012822 | 27 / 294 | 4,163 / 4,978 |
| Rebuilt, 539 | +.011783 | 128 / 832 | 5,436 / 5,915 |

## Why the example works for every assignment at four cues per recording

Use the [constructed calls](plan.md) with δ = 1/1024. At zero noise,
each held date's standardized cue/outcome correlation after a draw
is c. The fitted slope a is 48/49 times the mean correlation on the
other six dates. Standardized held loss is 1−2ac+a². The original has
loss (1/49)² on every date. Any reassignment of context signs except
global agreement or global reversal has a date with |c| ≤ 1/2 (loss
≥3/4) or a date disagreeing with the training sign (loss ≥1). No date
can beat the original. With noise each correlation changes by at most
3δ by expanding the product and dividing by 1+δ². Hence a changes by
at most 3δ and loss by at most 18δ. The mean loss gap remains at least
(3/4−1/49²)/7−36δ > 0, also beyond the tie tolerance in CV units.
The observed sign and all seven wins survive.

Thus **for every no-copy assignment**, even counting both global signs,
the exact S tail is at most 2/6¹⁴ (choose two positions of four in
each date × class). R is at most 2/2¹⁴ (choose parity in 14 sequences).
Both clear 1/420. Under full copying, I and C keep the context. Only
reproducing all residuals ties the perfect orientation, with probabilities
2⁻¹⁴ and 2⁻²⁸. These are full-group statements.

[check.py](check.py) verifies the tolerance and exact null rates.
For aligned contexts, reversing a two-observation cell costs four
units of cross product after scaling centered CVs by 8,192. Enumerating
all sorted counts of reversed cells on seven dates verifies that only
their total matters at tolerance 1e−12. Under C the number reversed
is Binomial(28, 1/2). Under I each recording either has one reversed
cell regardless of shift or switches between zero and two. The number
L of switchable recordings is Binomial(14, 1/2). Given L, the total
is 14−L + 2 Binomial(L, 1/2). Summing over the null gives support
probabilities .00031204 with I added and .00185958 with C added.
[serial_exact.py](serial_exact.py) gives the separate, **post hoc**
24-cue calculation by summing the joint distribution of the sum and
sum of squares of daily cross products.

## Checks and scope

- Independent Codex implementations used the same spent dates. A second
  index check found minimal periods instead of testing every shift.
  After sorting the checker's role-grouped output back by case index,
  all 46,492 case entries across 80 panels agreed on row, role,
  recording, raw f and S/R/I flags. All 80 unchanged masses agreed.
  An initial comparison by output line falsely flagged a role mismatch.
- For #264 and #269 a separate scorer rebuilt the cases from CSV without
  importing either study. All 12,332 inclusion or exclusion decisions,
  3,504 reply and history lookups and 2,777 eligible cases agreed in
  both sources and date panels. Baseline and cue predictions and losses
  agreed within 1.1e−14 using augmented least squares. The 30 s model
  agreed on 1,423 cases. All sixteen planned tail counts and eight
  extended comparisons agreed with a separate ridge implementation.
- A second simulation used integer cross products. All six exceedance
  counts per world agreed across 4,000 worlds. The first-world timeline
  checks in [simulate.py](simulate.py) compare the original case builder,
  all S and R orders and direct refits for observed and selected draws.
  The generator fixes eligibility by construction. A separate enumeration
  by sorted date multisets confirmed the exact serial rates.
- The [inventory](../../tools/encounter-register.md) accepts the listed
  S01 split. Its separate whole-inventory self-test at the plan base
  fails on five S06 keys missing from the register. No S06 inputs here.
  No encounter is reserved. See [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654)
  on repeated units and [#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595)
  on local caller numbers.
- [#1250](https://github.com/DenisSergeevitch/whales2human/pull/1250)
  addressed overlap, [#1763](https://github.com/DenisSergeevitch/whales2human/pull/1763)
  date wins under the separate controls, [#2602](https://github.com/DenisSergeevitch/whales2human/pull/2602)
  what shuffles preserve, [#2712](https://github.com/DenisSergeevitch/whales2human/pull/2712)
  changing shared tempo and [#2720](https://github.com/DenisSergeevitch/whales2human/pull/2720)
  feasibility of joint replies. Here the question is which **caller
  transformations** preserve both restrictions and whether those
  transformations can test anything on the available roster.
