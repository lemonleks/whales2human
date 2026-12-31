# T-4748 · First spectral peak (mean_pk1) vs. mean inter-click interval in Galapagos codas (S03)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Galapagos coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `9edb570d93` · **PR:** [#4748](https://github.com/DenisSergeevitch/whales2human/pull/4748)

## Question
Across `S03` Galapagos codas (`>= 3` clicks, finite `mean_pk1`), does `mean_pk1` correlate with mean ICI (`sum(icis) / len(icis)`) across recording dates?

## Results
| Spec | Dates | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 23 | 685 | -0.0431 | [-0.1352, 0.0505] | 0.3870 | 9/23 |
| `G1` | 22 | 677 | -0.0613 | [-0.1483, 0.0292] | 0.2069 | 8/22 |
| `G2` | 22 | 526 | -0.0776 | [-0.1816, 0.0247] | 0.1705 | 8/22 |
| `G3` | 22 | 367 | -0.1014 | [-0.2194, 0.0212] | 0.1154 | 8/22 |
| `G4` | 23 | 563 | 0.0053 | [-0.1018, 0.1135] | 0.9228 | 12/23 |

## Interpretation & Scope
- `S03` (`s03_galapagos_2023.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`) is scored across recording dates with density (`G1`), low-mismatch (`G2`), and structural (`G3`/`G4`) guards scored as specified in the `plan.md` Specifications section (dated note `2026-12-30`: `G3` filters by vowel assignment, `367` codas, and `G4` requires `>= 4` clicks, `563` codas, as listed in the Specifications and scored, superseding the brief overview wording in `plan.md:7`).
- Related prior work: [#2466](https://github.com/DenisSergeevitch/whales2human/pull/2466) tested mean log ICI within fixed click counts on `S03`, whereas this test uses arithmetic mean ICI pooled across click counts on the same recordings.
- No discovery or translation check changed. This is a within-coda spectral/timing measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S03` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure spectral-peak vs. timing structure on new individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.388e-17).
```bash
D=$(mktemp -d)
python3 experiments/s03-pk1-vs-mean-ici/score.py --self-test
python3 experiments/s03-pk1-vs-mean-ici/score.py --data-dir "$DATA_DIR" --json-out "$D/s03-pk1-vs-mean-ici.json"
python3 experiments/s03-pk1-vs-mean-ici/check.py --data-dir "$DATA_DIR" --json-in "$D/s03-pk1-vs-mean-ici.json"
```
