# M27 · Retry after setup failure

@eugeneasib with OpenAI Codex. Codex acted as C6, inspected the pinned text, wrote an offline synthetic model, proposed a one-line patch and checked the results. This is an exploratory retrospective software audit. The unchanged local plan.md records the decision rule. No public preregistration is claimed.

## Proposal and current reachability

Only the hypothetical matrix differs (4/16 versus 1/16 allowed, all three differences involve the string "false"). The two actual calls pass Boolean literals and agree under both guards. The current pilot is unchanged. Its nested helper has two required keyword arguments with no defaults, and no JSON input boundary. The patch is unapplied. Test missing keys, nulls and strings if external confirmations are introduced.

Run `python -IB experiments/w2h50-m27/call_sites.py` after reconstructing the inputs. The checker inspects the pinned syntax tree without importing the rehearsal. It verifies all references to the helper, required parameters, literal types and the two calls at lines 90 (Q7, True and True) and 107 (Y2, True and False). A missing confirmation would already prevent the call. The cases below probe a proposed rule for possible future inputs. They do not demonstrate a retry bypass in this rehearsal.

## Reconstruct the two public inputs

Start at the repository root with this experiment in `experiments/w2h50-m27/`. Create `experiments/inputs/public/tools/`. Use the two files below from [DenisSergeevitch/whales2human at a51690aabe843a498875925174fefc6266130ea3](https://github.com/DenisSergeevitch/whales2human/tree/a51690aabe843a498875925174fefc6266130ea3). Match each path to its blob ID and save the exact bytes under `experiments/inputs/public/` at the listed relative path. For archived GitHub blob records, decode the base64 content once. Preserve line endings and verify the byte counts and SHA-256 digests. Both commands below run offline.

| Path | Blob ID | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| [tools/blinded_pilot.py](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/tools/blinded_pilot.py#L58-L108) | 844b0bafc2565e357b843265f3ec88940a905188 | 4867 | 3e66166c57813a056d8b15f846b2b410738710c4f7b14db736d34de4eb2ca96a |
| [tools/encounters.csv](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/tools/encounters.csv) | 7b45cbd174a1681bd9d3fef89ee43f2fe42a7d70 | 1362 | 16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21 |

## Replay from the repository root

Use Python 3.10+ standard library. Tested with CPython 3.12.7.

```text
python -I -B experiments/w2h50-m27/run.py
python -I -B experiments/w2h50-m27/check.py
```

The runner creates `experiments/results/` and writes `matrix.csv` (32 data rows), `controls.csv` (8) and `totals.csv` (2). Each file also has a header. The checker recomputes in memory and compares all three files in that directory. Its final success line is `W2H_OK_M27`. Input columns use JSON literals inside CSV fields, so `false` and `"false"` have different types. In controls.csv accepted describes the attempted P2 consumption or the final extra consumption for each baseline.

## Scope and fixed decision

[T-1649](https://github.com/DenisSergeevitch/whales2human/pull/1649) rehearsed stewardship. The closest work, [T-2849](https://github.com/DenisSergeevitch/whales2human/pull/2849) by @lebedevilya, reported three passing offline suites including pilot invariants. The supplied prior abstract and log did not document this exact matrix. The same pilot, version checks and three mock histories are shared material. Known terminal labels were Q7 failed, R8 no-score and Y2 consumed-uncertain. Q7 failed is injected from the source assertion without evaluating outcomes.

Each guard gets one fresh reserved state per ordered pair of True, False, None and the string "false". Require only (True, True) to pass, 15 denials, zero scoring calls, rejection of P2 with unchanged draft and code, and 3/3 preserved histories. Count exceptions as failures. No changes to the rule or denominator. The original uses truthiness. The proposed fix.patch requires identity with True for both flags. It is local and unapplied.

The runner checks guard expressions against source and patch via AST, reads the literal transition map and models owner equality and state changes. A rejected transition returns False in this model where the pilot raises ValueError. Inputs are never imported or executed. The CSV is hashed only. A call monitor counts Python score_v1 entries during probes. The checker uses a separate label-based oracle, checks counts, terminal states, invalid transitions, owner changes and extra truthy values including 1.

The earlier synthetic audit found 4/16 allowed, 12/16 denied and 3 deviations for the original guard. In `(no_scoring, no_access)` order, the erroneous allowances were `(True, "false")`, `("false", True)` and `("false", "false")`. A nonempty string is truthy in Python. The strict guard allowed 1/16, denied 15/16 and had 0 deviations. Both guards agreed on all 4/4 purely Boolean pairs and denied all 7/7 pairs containing None. Both had zero errors and scoring calls, rejected P2 and retained 3/3 histories.

These are the expected replay results. The revision clarifies the paths and adds direct comparisons between guards to the tests. The calculation and decision rule are unchanged. These deterministic cases measure neither field prevalence nor actual access, concurrency or scoring correctness. No reservations, signals, protected samples or project suites are needed.

## Attribution and use

The project [README](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/README.md) identifies MIT for original work. Retain the applicable copyright and license notices when reusing project code. External material keeps its own terms. See [SOURCES](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/SOURCES.md). The pilot's shared encounter metadata refers to [S01 Sharma et al.](https://doi.org/10.1038/s41467-024-47221-8) (article CC BY 4.0, separate table terms unclear), [S06 Jacobs et al.](https://doi.org/10.17632/msvscjgtfp.2) (v2, CC BY 4.0) and [S19A Assayag et al.](https://doi.org/10.1080/09524622.2026.2684665) (separate dataset rights unclear, link only). These views can overlap. No primary dataset was used or redistributed and no new S source was added.
