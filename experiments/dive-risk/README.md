# T-2863 · Test the list of forecasts as well as their inputs

[Results](../../theories/current/dive-risk.md) · [fixed plan](plan.md) ·
[PR](https://github.com/DenisSergeevitch/whales2human/pull/2863) · @weals-theater

## Reuse the check

1. Name the last observed sample. Save a key for each forecast, its features,
   outcome, inclusion reason and both models' log probabilities. Keep distinct
   partners in the key when the original score used them.
2. At an unresolved boundary, copy the observed record through that sample.
   Give it two complete continuations on opposite sides of the future decision.
   Give **both** enough follow-up. Run the original row selector twice.
   Compare keys before comparing predictions. See `issue` and `witness` in
   [historical.py](historical.py). One disappearing key disproves the claim
   that eligibility is fully determined by that prefix. Agreement on these
   paths alone cannot certify all other paths.
3. Count lost or gained rows. For each original row take
   log₂(P_with(observed) / P_without(observed)). Sum it by membership class
   with the **original** weights and predictions. Show gains and losses.
   Changing the outcome in a constructed suffix gives no new empirical score.
4. For a prospective comparison, emit keys in a forward pass and only then
   join outcomes. [risk.py](risk.py) takes one contiguous, finite, 1 Hz depth
   array in metres positive down. `issue` can emit t = len(z), the next
   tick just beyond a prefix. Keep t < len(z) for archived records.
   `targets` returns missing labels for insufficient follow-up. Split at gaps,
   reset and keep the original time index for joins. Never train on a
   second tag from the test encounter.

The test suits clocks which backdate a state after a later threshold.
Future outcomes and conditional evaluation are legitimate. They need an
explicit denominator. A hazard among all observable opportunities and
a score between two eventually completed dives use different denominators.

## Replay

Run from the repository root, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0,
pandas 2.2.3. The small check needs only NumPy and SciPy. For the two
archive runs set D to your external input directory. Use a POSIX system
with temporary space for an unpacked Gulf cache. No model training writes
to the repository. Use Python with assertions enabled.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I experiments/dive-risk/check.py
C="$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/dive-risk/historical.py "$D" "$C"
python3 -I experiments/dive-risk/reissue.py "$D" "$C"
```

Expect `clock OK`, then 17/500 surface and 470/500 selected alarms under
no surface association. Historical A and B give .1894928 and .0046080 bits
per event. The signed share in A is .385238. The reissue prints 8,269
scored ticks and gains [−.108864, .267287, .060065, .327353] in order
D, H, conditional contribution, joint. It checks every deletion by
refitting. Scores below and on the result page are rounded.

### Inputs and credits

Use the [A](../next-move/inputs.sha256) and [B](../next-move-again/inputs.sha256)
SHA-256 manifests. Each historical panel checks its own MAT files
and CSV. The reissue checks all 23 MATs and CSV, then checks the ZIP when
reading Gulf pressure. Frozen A weights
[model.json](../next-move/model.json) and held B weights
[frozen-held.json](../next-move-again/frozen-held.json) are from
[base b0a77070](https://github.com/DenisSergeevitch/whales2human/tree/b0a7707034a45e5b70009126d512564daf532780/experiments).
Use the original [deployment inventory](../behaviour-labels/deployments.csv)
(SHA-256 a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee).

* [S06](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs, Shane
  Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter
  and Peter Teglberg Madsen, [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2)
  (2024), CC BY 4.0. Unpack the 23 manifest pressure MATs in `S06/`. Use p and fs.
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
  Dataset reuse terms unclear. Link only. No raw data included.

### Counts and sensitivity

* A has 5,857 ordered pair opportunities. Missing companion coverage removes
  533, including nine positive rows. All 16 pairs retain at least one event.
  The remaining 5,324 rows have 65 event credits and 5,133 distinct wearer
  ticks with 61 distinct departures. The pair-weighted denominator reproduces
  T-1577. B has 4,110 rows and 41 events on nine tags. 115b lacks a qualifying
  rest. Of 88 B cue ticks 32 are pending. Three of the 41 events start at t.
  The historical scripts apply the published gap repairs before extracting rows.
* As in the [encounter register](../../tools/encounter-register.md), all views
  of a date stay together. No unlisted deployment is claimed as a fresh test.
  For the reissue 061c has no local table. 103a and 133b lack a usable focal
  ID. Linking dates before filtering leaves eight possible components, seven
  with scores. 115b gives no ticks. Identity uncertainty can still join groups.
  A and B share possible wearers. The Gulf is separate pressure data used
  before, including training T-1577. Split four interruptions on 4405963.
* To isolate trimming, use the old unpaired schedule on native local seconds
  for the same 22 candidates, keeping 078c before 16346 throughout. The
  9,111 ticks fall to 7,783 with attachment windows and the split on 091a.
  The forward clock shares 7,041 with the latter and issues 8,334, including
  65 withheld for follow-up on 090a, 090b and 103a. Among 8,269 scored ticks,
  864 meet the wet criterion. There were no training failures. Only 21 tags
  on 13 dates score. Overlapping windows are repeated decisions.
* Fit on pooled training ticks. For evaluation, average within tag, date and
  connected group successively. H and D denote bin outcomes. Score log₂
  probabilities of H and, on H, D given H. Their sum is the three-way score.
  The binary score uses P(H)P(D given H). Scores stay paired on the same keys.
  The following are changes in bits per 1,000 ticks.

| Refit or control | D | Three outcomes |
|---|---:|---:|
| A trained separately | −.496 | +.162 |
| B trained separately | +.006 | −.033 |
| Pooled model evaluated on A / B | −.204 / −.021 | +.511 / +.153 |
| Date holdout only | −.129 | +.420 |
| Starts, recent cue only | −.108 | +.335 |
| Starts, both windows | −.107 | +.327 |
| Non-focal only, 7,459 ticks | −.037 | −.029 |
| Drop 078c and 091a | −.093 | +.315 |
| Drop previous maximum | −.077 | +.348 |
| Drop earlier count | −.096 | +.378 |
| Half rotation | +.198 | +.231 |

The first reading of “starts” changed only the recent indicator. Changing
the older window too affected 31 ticks, shown after review. The non-focal
restriction applies to both recent and earlier activity by excluding any
other label in the 300 s history. End times use the local sum of TsTo
and Duration, with windows clipped to the segment. **Post hoc**, using
the six [proposed releases](https://github.com/yesetsissenov/whales2human/blob/58d5108f9c0e78db03634713bfd1e92b828dd5b8/experiments/behaviour-labels/deployments-2.csv)
leaves the printed pooled result unchanged. With 199 additional circular
rotations of the recent indicator on issued ticks (seed 2863, same random
fraction per date, rounded down per tag), 146 reach the observed binary
gain and 16 reach the joint gain. Rotating across breaks in eligibility
preserves cue counts and cyclic order, but can disrupt wetness and proximity
to earlier calls. These are timing diagnostics without exchangeability claims.

## What could this study detect?

One deterministic accounting rule, with no p-value. All other contrasts
are diagnostics without a second route to success. There is no family
of biological significance tests or claim about a missing response.

Under the [constructed worlds](plan.md) a lower observed D rate after the
cue in at least 10 of 12 groups triggers an alarm. Each cell is alarms
per 500 panels and a 95% Clopper–Pearson interval for the simulation rate.

| Multiplier on surface crossing odds | Surface + retrospectively shallow | Surface only |
|---|---:|---:|
| 1 | 470 (91.55–95.92%) | 17 (1.99–5.39%) |
| .5 | 500 (99.26–100%) | 254 (46.32–55.26%) |
| .25 | 500 (99.26–100%) | 445 (85.92–91.61%) |
| 1 without pending rows | 31 (4.25–8.69%) | 31 (4.25–8.69%) |

With no surface effect, both underlying surface rates are .03. In the
mixture, ratios of expected counts are 1.5/137.5 and 13.5/487.5. The
cue identifies a state where a crossing cannot begin. **Post hoc**, even
including *every* submerged tick without future filtering gives 499/500
alarms (98.89–99.99%). This rules out attributing the artificial association
solely to knowledge of the future.

**Calibration after scoring.** Fair signs would give .01929. Sparse unequal
arms violate that reference. Summing over the surface cue and event counts
in [check.py](check.py) gives .04178 for the null and .90874 with the
strong plant. Requiring 11 groups would give .00820 and .69594. We retained
the original cutoff. These are operating characteristics of an illustrative
sign rule, not false positive rates for the original regressions.

## Independent checks

OpenAI Codex agents worked separately from the frozen text. One reconstructed
the historical analysis from the pressure files without using the fitted
forecast code, another used an independent optimizer and event extraction for
the forward clock, and a third rebuilt the depth comparison. They delivered
private keyed outputs before inspecting this implementation. The lead replay
used the original historical functions and a separate forward pass. We
compared predictions before rounding.

* All 9,434 historical keys, outcomes, cues and pending flags matched.
  Probability differences were below 3 × 10⁻¹⁶. Unpaired A and the 533
  excluded rows agreed. The T-1667 local indices need the record origin
  added before comparison with common seconds.
* All 8,334 issued keys and the 65 follow-up exclusions matched. Feature
  differences were below 10⁻¹⁵ and probability differences below 3 × 10⁻¹⁵.
  All 7,433 depth scores and 29 exclusions matched by key, including one
  Gulf reach at exactly +600. Depth predictions differed by less than
  10⁻¹¹ m, probabilities by less than 2 × 10⁻¹³.
* A second simulation generated binomial counts instead of tick arrays and
  consumed random numbers in a different order. Null alarms were 466 and
  16, strong plant 500 and 458. Direct probability summation agreed on
  the surface rates. Independent implementations check arithmetic on
  shared recordings. They do not add encounters.

The [result page](../../theories/current/dive-risk.md) identifies post hoc
deletions and the extra running-mean rival. No external files or private
per-tick predictions are needed for the small constructed test.
