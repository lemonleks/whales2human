# Can two clean detector splits reuse the same background?

30 December 2026 · [T-5127](https://github.com/DenisSergeevitch/whales2human/pull/5127) · @eugeneasib with OpenAI Codex · [Plan before enumeration](https://github.com/eugeneasib/whales2human/blob/6892b835b1ca9eb77eed4d6a8a75c79f7e041f12/experiments/recording-split-check/background-plan.md) · [Code](background_split.py)

**Yes, if a joint rule uses both calibrations.** In the example below, each detector keeps all views of each local background together. Still, between zero and all 884 test windows can come from draws used to calibrate the other detector. To test transfer to a new background, trace the original draw across both methods before assigning parts.

## What was counted

[Pulse removal](https://github.com/eugeneasib/whales2human/blob/84932189bb565f0b021233344b4bd9ac909b1c64/experiments/rhythm-delay/third-plan.md) in #5118 uses 500 evaluation backgrounds with 438 windows each. [Cutoff replay](https://github.com/eugeneasib/whales2human/blob/f197f832ed9e44f75790dfc72182f6ad5fab0d68/experiments/joint-rescue/cutoff.md) in #5116 uses 4,000 indices in each of two panels, with four arms per panel. Regenerating **keys only** gives 219,000 evaluation windows and 32,000 calibration views respectively. The second count has 8,000 panel/index keys. A key need not be an independent draw. Repeated computation on the same scenes adds no new draws. The replay has no test windows. We do not have a common provenance map and have no evidence of an actual shared background between the studies.

For the audit, two fictional families A and B have four local backgrounds each. A generates 438 views per local background, B generates four. Both put keys 0 and 1 in calibration K and keys 2 and 3 in evaluation T. Every view ID includes its family. All local IDs are disjoint between parts. Repeated variants within T are useful for paired comparisons.

Suppose B relabels the same four draws. The code **0213** means that A keys 0, 1, 2, 3 respectively supply B keys 0, 2, 1, 3. Thus A1 calibrates while B2 tests on its copy. A2 tests while B1 calibrates on its copy. Those two draws account for 4 + 438 of the test windows. All three mappings have the same counts per family and part.

| Mapping from A to B | Draws shared by K and T | Draws only in T | T windows on shared draws |
|---|---:|---:|---:|
| 0123 | 0 | 2 | 0 / 884 |
| 0213 | 2 | 1 | 442 / 884 |
| 2301 | 4 | 0 | 884 / 884 |
| Separate pools, matching key numbers | 0 | 4 | 0 / 884 |

For the last row the two sets of draws are disjoint by construction. Matching numbers alone would join them incorrectly. In the first three rows, the checker links aliases through discarded cache entries before counting. Dropping provenance for the two middle keys of 0213 leaves 0 or 2 shared draws possible. Reversing the input order preserved the counts. Duplicating the views doubled the number of affected windows and left the number of shared draws unchanged. Refusals stayed in the roster. All five malformed inputs were rejected.

## What separate checks miss

Each family can choose two calibration keys in six ways. For each of 36 pairs of choices there are 24 bijections. Both family checks pass in all 864 configurations. The joint check finds 0 shared draws in **144**, 2 in **576** and 4 in **144**. The 720 conflicts are counts on a constructed grid. They say nothing about the frequency of leakage outside this design.

There is a direct recount. If j of the two A calibration keys map to B test keys, j go the other way too. For a fixed pair of splits, pick which j destination keys of each type cross, then order the two source groups. This gives 4 × choose(2,j)² bijections with 2j crossings, or 4, 16 and 4. A separate count by original draw agreed with the graph of view aliases on all 864 configurations.

## What if only some matches are known?

Assume a verified common pool, a one-to-one mapping and no other restrictions on the remaining matches. Let c count the known cross-part links. On each side n keys remain unmatched. Of these, a on side A and b on side B were used in calibration. The smallest and largest possible numbers of shared draws are

```text
minimum = c + |a − b|
maximum = c + min(a + b, 2n − a − b)
```

Pair as many remaining calibration keys together as possible for the minimum. For the maximum, match calibration to test as often as possible. Each cross-part link consumes one calibration key and one test key. Both limits are attainable. Only the endpoints are claimed. For example, with just the 0 and 3 matches above, one crossing alone is impossible.

| Counted unit | Certain conflict | Unresolved | Certainly separate within model | Total |
|---|---:|---:|---:|---:|
| Every full configuration × 16 masks | 9,072 | 3,744 | 1,008 | 13,824 |
| Distinct split choices and visible matches | 5,760 | 900 | 864 | 7,524 |

A positive minimum proves conflict. An upper endpoint of zero rules out reuse under the model. Otherwise the partial map cannot decide. All limits matched enumeration of compatible bijections. The two rows differ because a partial map with r visible links occurs (4−r)! times. For an arithmetic check, the counts of partial maps with r links per split are choose(4,r)² × r!. The counts admitting a clean completion for r from 0 to 4 are 1, 8, 20, 16, 4, obtained by matching within the two separate 2-by-2 blocks. Among these, all completions are clean only if at least one block is fully matched, giving 0, 0, 4, 16, 4. A separate local recount using these counts matched both rows.

## How to use this result

First state which decisions use which calibrations. If a method is evaluated entirely on its own, another method's calibration may be irrelevant. For a combined rule, group all versions and cache copies before separating development, calibration and the two evaluations. Keep separate counts of original draws, unresolved histories, shared draws and affected windows. A shared generator alone does not establish a shared random draw. Without verified ancestry or a pool relationship, an empty join is inconclusive. A witnessed cross-part copy is still a conflict. For mixtures, shared random subsequences or many-to-many links, group all linked ancestors before counting. The bijection formula cannot certify separation there.

This extends the [recording split audit](README.md) to synthetic backgrounds. It is an internal check of a split rule. There is no estimate of detector accuracy, animal identity, biological independence or listener response. No field or external material was used. No discovery or progress change.

## Reproduce

From the repository root with Python 3.11+ and its standard library, no input files or manual steps

```sh
python3 -IB experiments/recording-split-check/background_split.py
```

Expect the four controls above, the three configuration counts, both partial-map rows and `All checks agree`. No post-enumeration changes to the criteria.
