# Plan: after a sound-verified clean beginning, do neighbours turn toward that bearing?

Written 31 December 2026, before any listener course around these beginnings is read. Owner @a-sido. Exploratory: `BLE2018-384` recordings already served [T-3944](../../theories/current/already-clicking.md), [T-4575](../../theories/current/clean-beginning-pace.md), [T-5073](../../theories/current/clean-beginning-depth.md), [T-4566](../../theories/failed/resident-turn-newcomer.md) and [T-4578](../../theories/current/resident-close-newcomer.md). `SAV2019-679` served [T-4957](../../theories/current/beginnings-savannah-later.md). No course, pace or depth is read in this step. **BLE2019-705** and **SAV2018-509** are out of scope while [#4579](https://github.com/DenisSergeevitch/whales2human/pull/4579) is open.

## Closest results, shared encounters, discriminating observation

Closest results: [T-3944](../../theories/current/already-clicking.md) gate C (`N (1 − d)² = 447` vs `910` needed; [even tell.txt](../turn-to-starter/results/even/tell.txt) on the **31 other deployments**), [T-3112](../../theories/failed/silent-neighbour.md) turn score and shift null, [T-4575](../../theories/current/clean-beginning-pace.md) and [T-5073](../../theories/current/clean-beginning-depth.md) (inconclusive, no turn), [T-4566](../../theories/failed/resident-turn-newcomer.md) (listed appearance, not clean start).

Shared recordings: `BLE2018-384`, November 2018 to November 2019; `SAV2019-679`, 12 November 2019 to 28 November 2020. One beginning calendar date overlaps Blake (`20191112`). Seven `SAV2019-679` beginning dates overlap `BLE2019-705` (other place, other recordings). No recording name is shared with `SAV2018-509`. See [SOURCES.md](../../SOURCES.md#which-recordings-overlap).

Observation that would distinguish explanations: a higher **turn-toward** score after **sound-verified clean** onsets than after **already-clicking** onsets, not explained by the listener's prior minute or by a time-shift null (cf. [T-3112](../../theories/failed/silent-neighbour.md#what-the-first-version-got-wrong)).

## Acoustic distinction, caller, recipient, behavior

| Field | Rule |
| --- | --- |
| Acoustic distinction | **Clean** = no faint train in the sound before the beginning ([T-3944](../../theories/current/already-clicking.md) search: score ≥ 3.6, off ≤ 5°). **Already-clicking** = faint train before (`faint_train_before` = `yes`). Not the failed table-only 18 dB / empty-minute rule (T-4957: 25 beginnings at `SAV2019-679`). |
| Prediction time | Second `begin` of the marked beginning; turn is scored from that instant. |
| Caller | Whale whose bearing in the minute before is closest to the beginning's `bearing` and within 6° (same beginner rule as [T-4575](../clean-beginning-pace/plan.md)). |
| Recipient | Another followed whale in the same recording, ≥ 15° from the beginning bearing, > 6° from the beginner bearing at minute `m − 1`. |
| Behavior | Horizontal **turn toward** the beginner's bearing in the **next minute** (course change, not pace or depth). |
| Horizon | Minutes `m − 1`, `m`, `m + 1` with `m = floor(begin / 60)`. |
| Unit | One listener vote per qualifying whale and beginning; cluster = one UTC calendar day per recorder. |
| Expected direction | Mean turn score **higher** after clean than after already-clicking beginnings. |

## Strongest rival

Shared hunt and post-hoc alignment: both whales already steer together; a clean onset adds no orientation beyond the prior minute. The time-shift null of T-3112 addresses alignment; stratification by angular masking (companion within 15° of the beginner, per [#4579](https://github.com/DenisSergeevitch/whales2human/pull/4579)) addresses beam overlap (`H_mask`).

## Who qualifies and abstention

### Recorders

`BLE2018-384` and `SAV2019-679` only. Drop days with `days.csv` `kind` = `other`; report without empty `kind`. Drop recordings with `fit` under 70 or empty.

### Clean arm (sound-based)

Same published rule as [T-3944](../../theories/current/already-clicking.md#how-to-use-it):

- `faint_train_before` = `no` (T-3944 search on pooled `begin.csv.gz` beginnings and `savannah-later/results/{odd,even}/beginnings.csv.gz` for Savannah).
- `after_noise` = `no` (hourly hum; `noisy_s` < 10 in `beside` tables).
- `loud` ≥ 18 dB.
- `clicks_before` ≤ 3 (mean direction; from `marks.csv` at Blake, from `savannah-later/results/around-mean.csv` at Savannah).
- `clicks_60_to_120` present and ≤ 3 (from `before120 − before60` in `begin.csv.gz`).

### Already-clicking arm

`faint_train_before` = `yes`, `after_noise` = `no`, `loud` ≥ 18. Same listeners and score, no extra table-only filter.

### Listener eligibility (planned; not scored in step 1)

Follow [T-3112](../../experiments/silent-neighbour/plan.md) placement rules adapted to beginnings: listener places at beginning time and ±60 s; bearing at the beginning ≥ 15° from beginner bearing; ≤ 60° elevation; places at ±60 s move ≥ 0.5°. **Abstain** if the recording ends before `m + 1`, places are missing, or the beginner cannot be assigned. Missing minutes are lost follow-up, not a score of zero.

## Score and comparison (planned methods only — not run in step 1)

Reuse [T-3112](../../theories/failed/silent-neighbour.md): **turn score** = course toward beginner after minus `0.3` × course before (development slope). **Shift null:** move all beginnings of a recording together by a random time (30 s to length − 30 s), 999 draws, two-sided p with +1 on both counts. **Contrast:** mean listener vote clean minus already-clicking, with week-left-out intervals over pooled recorder-weeks. Holm correction across pre-registered subgroups if any are scored later.

Subgroups recorded in the plan but not scored until the power gate passes: Blake only; Savannah only; without masking stratum (nearest other whale ≥ 15° off beginner bearing); odd/even T-3944 week halves at Blake.

## Split and dates already examined

All qualifying beginnings on both recorders are enumerated in step 1; no train/test split because step 1 is inventory only. If scoring opens later, **fit** any learned quantity on Blake odd weeks only (T-3944 rule-making weeks); score on Blake even weeks plus all Savannah weeks. Dates already used in prior listener work on these tables: full Blake 2018-11 through 2019-11; Savannah later 2019-11-12 through 2020-11-28. Dominica, Jacksonville, Hatteras and Gulf tracks are not used here.

## Power gate (frozen before inventory read)

From [gate.md](../turn-to-starter/gate.md) condition C for the turning test: **effective listener votes** `N (1 − d)²` with **floor 910**. The **447** in [even tell.txt](../turn-to-starter/results/even/tell.txt) was T-3944's forecast of effective votes on the **31 other deployments**, not a count of listeners beside the published clean list at Blake.

For **this** pooled clean-beginning inventory, freeze:

| Quantity | Value |
| --- | --- |
| Raw clean listener votes | Sum of `listeners` on rows passing the clean arm |
| Residual still-clicked share `d` | By beginner `loud`: 16% for 18–22 dB, 12% for ≥ 22 dB (even-week clean-bin rates in tell.txt) |
| Effective votes | `N × (1 − d)²` with listener-weighted `d` |
| Floor | **910** |
| Failure (step 1) | Effective votes `< 910` → **inconclusive**, no listener verdict, no turn read |

Run [`inventory.py`](inventory.py) before reading any course. Independent [`recount.py`](recount.py).

## Sensitivity (promised before scoring; no vote)

Join `begin.csv.gz` on `recorder`, `recording` and `begin` (second rounded to 0.01). Among **primary** clean rows, count those with empty `kind`. Recompute pooled listener votes after **dropping** clean rows with empty `kind` (the plan already drops `kind` = `other` at scoring; this sensitivity matches “report without empty `kind`”). Expected: 14 Blake and 11 Savannah clean rows empty; **97** beginnings, **141** raw votes, **104.8** effective. The **910** floor failure is unchanged.

## Input pins

| File | SHA-256 |
| --- | --- |
| `experiments/turn-to-starter/results/marks.csv` | `917958a3abb405f23b1df9bd96ca31a0e399636f89ddbced0296a758a053c9f9` |
| `experiments/turn-to-starter/begin.csv.gz` | `70d77ae82b96c4a3ce877bc2e21935e1f75f8c41b0e5a9806e8e788b4df58aa2` |
| `experiments/savannah-later/results/around-mean.csv` | `69be6bbfd43ccfe8eca0f1c32e6f6a4bfd8fcd01cf44949eeac1ae55050e337d` |
| `experiments/savannah-later/results/odd/beginnings.csv.gz` | (gate output; not hashed here) |
| `experiments/savannah-later/results/even/beginnings.csv.gz` | (gate output) |
| `experiments/savannah-later/results/odd/beside.csv.gz` | (noise flag) |
| `experiments/savannah-later/results/even/beside.csv.gz` | (noise flag) |

## What could this study detect?

T-3112's gate planted turns at 10% straight-to-target and asked for detection in ≥ 80 of 100 tries ([power.txt](../../experiments/silent-neighbour/results/power.txt)). [gate.md](../turn-to-starter/gate.md) ties **910** effective votes to **60** of 100 tries at a 10% planted turn rate, and **1,000** votes to **64** of 100. Step 1 only checks the **910** floor; it does not simulate turns.

## What step 1 does not do

- Read listener course, bearing places, turn scores, contrasts, or p values.
- Change `assets/progress.json` (no listener check passes).
- Rescore `BLE2019-705` or `SAV2018-509`.

## Amendment of 31 December 2026, after the step-1 inventory and before any turn is read

An earlier draft of this plan said LOG.md, SOURCES.md and DISCOVERY_REVIEWS.md would wait for a scored listener result. That was **wrong for this repository:** [AGENTS.md](../../AGENTS.md) requires those records on every pull request. Pull request [#5327](https://github.com/DenisSergeevitch/whales2human/pull/5327) adds them with “No discovery changed” and no progress-bar move. **The frozen floor (910), residual rates, clean filters and primary inventory outputs are unchanged.**

## Amendment of 1 January 2027, after maintainer review of #5327 and before any turn is read

**Line 7 versus the power gate (line 66).** The `447` beside `910` in line 7 is T-3944's forecast of effective votes on the **31 other deployments** ([even tell.txt](../turn-to-starter/results/even/tell.txt)), not Blake's listener count beside the published clean list. Line 66 states that distinction explicitly; line 7 is aligned here and is not changed numerically.

**Detection wording (former line 94).** [gate.md](../turn-to-starter/gate.md) says `N (1 − d)² = 910` corresponds to **60 of 100** tries at a 10% straight turn, and **1,000** clean listeners to **64 of 100**. The earlier “64 at 910” shorthand in this plan is withdrawn in favour of gate.md's pairing.

**Sensitivity.** Added the empty-`kind` join sensitivity above and in [`inventory.txt`](inventory.txt). Primary inventory rules are unchanged.