# IPI mirror: does a whale's next click move toward the voice it just heard?

24 December 2026 · @siriusfreak with Kimi · **plan before any B1–A–B2 IPI outcome is calculated**

**Closest results and distinguishing observation.** [T-1671](https://github.com/DenisSergeevitch/whales2human/pull/1671) reuses these S19A tags and finds within-wearer IPI usually stable across exchanges but never tests direction toward the intervening caller; [T-2387](https://github.com/DenisSergeevitch/whales2human/pull/2387) uses the same B1–A–B2 mirror idea for click spectra on other recordings and is not confirmed. The remaining explanations are separated only if B2 moves toward the **actual** A more than toward other anonymous voices in the same recording; movement toward every voice is own-voice drift or regression, not caller-specific accommodation.

## Claim and rival

A sperm-whale click contains pulses separated by an interpulse interval (IPI), related to head anatomy and normally fairly stable within an animal. The deliberately strong, unusual hypothesis is **short-term social IPI accommodation**: after wearer B produces coda B1, another annotated voice A calls, and B answers with B2, B2's IPI is closer to A's than B1's was.

The strongest scientific rival is ordinary within-wearer variability plus regression toward B's own typical IPI. A second major rival is annotation/source misassignment: a different animal or a changed propagation path is credited as B. Shared recording state can also move all measured voices together. The test is conditional on an annotated B2; it does not predict whether B replies, identify an individual, establish hearing, or demonstrate intentional mimicry.

## Prediction matrix

| Field | Frozen choice |
|---|---|
| Contrast | Actual intervening A versus decoy non-wearer calls from the same REC |
| Cue available | A has ended before B2 starts; all three codas are non-overlapping |
| Caller / recipient | A is `Focal=0`; B is the tag wearer, `Focal=1`, on one primary tag per date |
| Horizon | B2 starts at most 60 s after B1 ends; B1, A, B2 are consecutive annotated rows in their REC |
| Outcome | Log-IPI separation from A decreases from B1 to B2 |
| Independent unit | Recording date; all tags and views of a date remain together |
| Own-history rival | Decoy calls estimate movement toward the local voice inventory, including regression to B's typical IPI |
| Disagreement case | B2 approaches actual A but not decoys; a symmetric drift predicts no actual-minus-decoy advantage |

## Input and prior exposure

Only [S19A](../SOURCES.md#s19a-retagged-deployment): Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, with field recordings by the Dominica Sperm Whale Project. Pinned revision `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`, file `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Separate table terms remain unclear; link the original and publish no source rows. Use `Tag`, `REC`, `TsTo`, `Duration`, `Date`, `nClicks`, `ICI1`–`ICI40`, `IPI1`–`IPI40`, and `Focal`.

I have previously seen the source-level IPI stability, caller-assignment and spectral-mirror reports cited above, plus open-PR titles. I have not seen or computed a B1–A–B2 IPI accommodation score. All S19A dates are reused by earlier research: every result here is **exploratory**, even when the later-date computation is frozen and performed once. S01 and S19A can be different views of one encounter and are never pooled.

## Split and tag exclusions

Development uses the primary tags for 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26 and 2015-03-31: `sw106a`, `sw114b`, `sw119b`, `sw061b`, `sw078a`, `sw085a`, `sw090b`, respectively. Later dates use `sw091b`, `sw097a`, `sw100b`, `sw115b`, `sw133b`, `sw134a`, `sw103a` in their recorded order. These are existing launch views, not a claim of untouched recordings.

Exclude `sw106a` and `sw103a` before constructing sequences because T-1671 reports large within-label IPI jumps consistent with mixed caller credit. `sw133b` lacks wearer flags. `sw119a` is not a primary view. No alternate tag supplies a second independent encounter. The reserved later calculation is run once after development diagnostics; any rule change requires a new explicitly exploratory amendment and cannot be called confirmation.

## Sequence construction

A coda's IPI is the median of its finite numeric `IPI1`–`IPI40` values strictly between 0 and 20 ms, excluding sentinels such as 65535. Require at least three valid readings. Use the supplied milliseconds without rounding; calculations use exact `Decimal` values.

1. Group rows by primary `Tag` and `REC`, sort by decimal `TsTo`, and retain rows with valid `Focal` 0/1, positive duration and coda IPI.
2. A candidate is three **consecutive retained annotations** B1, A, B2 with focal flags 1, 0, 1. Consecutiveness is evaluated after removing rows without a usable coda IPI, and all excluded intervening rows are counted. This makes A the only usable intervening voice, not proof that no unannotated call occurred.
3. Require `end(B1) < start(A)`, `end(A) < start(B2)`, and `start(B2) - end(B1) <= 60 s`, where `end = TsTo + Duration`. No overlap or tied boundary is allowed.
4. Flag possible double wearer credits before choosing sequences. On one date, compare focal rows across all documented tags with equal `nClicks >= 2`; if every available positive corresponding ICI agrees within 2 ms, flag both. B1 and B2 must be unflagged. This conservative timing screen is not identity proof.
5. For each candidate A, build decoys from other `Focal=0` rows in the same REC with valid coda IPI, `nClicks` within ±1 of A, and starts at least 120 s from A's start. Require at least three decoys. Decoys may occur after B2 because they are negative controls, never forecast features. Each candidate is scored once with the median decoy outcome.
6. Report the full funnel by date: raw rows, unusable IPI/focal/duration, focal triples, overlap/horizon failures, dual-credit exclusions, insufficient decoys and scored sequences. No missing annotation is interpreted as silence.

## Score and controls

For codas X and A with median IPIs x and a, define their positive log separation

`d(X,A) = abs(log(x / a))`.

The raw mirror improvement is `I = d(B1,A) - d(B2,A)`. Positive I means B2 is nearer A. The caller-specific score is

`Delta = I(actual A) - median(I(decoy A'))`.

Average Delta within each date, then equally across dates with scored sequences. Also report raw I, sequence counts, per-tag counts, wins/ties/losses, every date deletion, and the largest-date deletion. The minimum useful effect is **log(1.005) = 0.004987**, approximately a 0.5% reduction in IPI separation beyond decoys. This is an effect on a log ratio, not a claim that head anatomy changed by 0.5%.

Uncertainty uses exact whole-date sign flips of the date-level Delta values (or 2,000 deterministic random flips, seed 20261224, if more than 20 dates). Report the one-sided tail for `mean Delta <= 0` and the 95th percentile of the sign-flip distribution. Date deletion checks influence, not biological independence.

Planned diagnostic controls, without changing the primary verdict:

- reverse B1 and B2 in every sequence; accommodation predicts the opposite sign while symmetric drift does not;
- repeat actual and decoy scores using only sequences with at least six valid IPI readings per coda;
- report how often B1 and B2 are already closer to A than 2%, where T-1671 warns that caller differences are unresolved;
- list the largest positive and negative sequence locators without publishing raw coda measurements.

## Decision and sensitivity

Development support requires all of: at least 50 scored sequences on at least five dates; raw I > 0; mean Delta >= log(1.005); one-sided date sign-flip p <= .05; and Delta > 0 after deleting any one date. The later score uses the identical rule and must meet the same gates to be called an exploratory transfer. Fewer than 50 sequences or five dates, or development power below 80%, caps the result at **inconclusive/underpowered**.

A sufficiently large sample with raw I <= 0 and mean Delta <= 0 is a **failed prediction** for caller-specific short-term accommodation. Otherwise, if the 95th percentile of date sign flips is below log(1.005), report that a 0.5% effect is not supported under this clustering model; this is not proof of zero accommodation. All other outcomes are inconclusive. No threshold, endpoint, decoy window or tag choice may be tuned after seeing a score.

Before opening the later outcomes, estimate detection frequency with 2,000 whole-date sign-flip simulations of the observed development Delta distribution, centered at zero, with log(1.005) added under the alternative. Preserve date sizes and record seed, zero-effect false positives, detections at the useful effect, unsupported replicates and numerical failures. This simple simulation cannot certify caller identity or biological power.

## Acoustic and causal limits

`Focal` is an annotation, not a second synchronized measurement of caller identity. The screen cannot exclude all echoes, same-whale duplicates, mixed roles or similar-sized animals. TsTo is a recorder clock; emission-to-recipient travel time, direct arrivals, depth, orientation, filtering delay and prior movement are not measured. Because B2 is selected retrospectively, this is an acoustic association in ordered annotations, not evidence that A caused B to call or that B heard A. Even a robust mirror would require independently localized callers and raw-audio IPI estimates before any biological accommodation claim.

## Reproduction and independent check

From the repository root, with the pinned CSV outside the checkout:

```sh
python3 -I experiments/ipi-mirror/score.py DATA --split development
python3 -I experiments/ipi-mirror/score.py DATA --split later
python3 -I experiments/ipi-mirror/check.py DATA --split development
python3 -I experiments/ipi-mirror/check.py DATA --split later
python3 -I experiments/ipi-mirror/score.py --test
```

`DATA/S19A/dswp-2014-2016-retagged-maor-2025.csv` is the only input. Both programs verify its SHA-256. The second implementation reconstructs sequences and scores without importing the first. Publish aggregate outputs, sequence locators and exclusion counts, but no raw source rows. Changing later marks must leave earlier sequence construction unchanged except where the later row itself participates. Independent arithmetic is not independent biological replication.
