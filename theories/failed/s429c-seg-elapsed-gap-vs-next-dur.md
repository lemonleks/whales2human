# T-4815 · Elapsed time between qualifying deep segments vs. next-segment duration (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `00a192ed3a` · **PR:** [#4815](https://github.com/DenisSergeevitch/whales2human/pull/4815)

## Question
Across consecutive qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) within each tag in `S429C`, does elapsed time between qualifying deep segments (`t_next_first - t_prev_last`, not claimed as acoustic silence) correlate with the next segment's duration?

## Results
| Spec | Tags | Gap pairs | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 86 | 1024 | 0.0366 | [-0.0476, 0.1174] | 0.3725 | 51/86 |
| `G1` | 43 | 701 | -0.0475 | [-0.1525, 0.0534] | 0.3677 | 20/43 |
| `G2` | 78 | 841 | 0.0215 | [-0.0615, 0.1037] | 0.6064 | 42/78 |
| `G3` | 23 | 278 | 0.1267 | [0.0104, 0.2379] | 0.0507 | 19/23 |
| `G4` | 36 | 341 | 0.0909 | [-0.0400, 0.2173] | 0.1815 | 21/36 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Tag-dependence & implemented vs. frozen cutoff note: the `86` qualifying tags span `69` distinct deployment-day prefixes, so tags can share encounters or animals and treating them independently can overstate precision. In addition, the table above counts `1,024` consecutive-segment **gap pairs** because `score.py` requires `>= 6` pairs/tag (`>= 7` segments) in `P1` and `>= 10` pairs/tag (`>= 11` segments) in `G1`. Applying the frozen `plan.md` segment-count cutoff (`>= 6` segments/tag) yields `1,074` gap pairs across `96` tags (`P1 = 0.0255`, `p = 0.5501`), leaving the `NOT_SUPPORTED` verdict unchanged across all sensitivity checks. The frozen `plan.md` is preserved intact.
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.


## Frozen Segment-Count Cutoff Comparison (`>= 6` segments in `P1`/`G2`–`G4`, `>= 10` in `G1`)
While the primary table above reflects `score.py`'s implemented pair-count cutoff (`>= 6` gap pairs/tag, i.e., `>= 7` segments in `P1`/`G2`–`G4`; `>= 10` gap pairs/tag, i.e., `>= 11` segments in `G1`), applying the frozen `plan.md` segment-count cutoff (allowing tags with `5` gap pairs from `6` qualifying segments, without `spearman_rho`'s `len >= 6` guard) yields the following results (all keeping the `NOT_SUPPORTED` verdict):

| Spec | Tags | Gap pairs | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1074 | 0.0255 | [-0.0541, 0.1056] | 0.5501 | 55/96 |
| `G1` | 53 | 791 | -0.0137 | [-0.1103, 0.0840] | 0.7861 | 28/53 |
| `G2` | 87 | 886 | 0.0182 | [-0.0642, 0.0991] | 0.6728 | 46/87 |
| `G3` | 23 | 278 | 0.1267 | [0.0104, 0.2379] | 0.0507 | 19/23 |
| `G4` | 45 | 386 | 0.0461 | [-0.0834, 0.1791] | 0.4962 | 24/45 |


## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-elapsed-gap-vs-next-dur/score.py --self-test
python3 experiments/s429c-seg-elapsed-gap-vs-next-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-elapsed-gap-vs-next-dur.json"
python3 experiments/s429c-seg-elapsed-gap-vs-next-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-elapsed-gap-vs-next-dur.json"
```
