# T-4751 · Mean ICI contrast between a-vowel and i-vowel Galapagos codas (S03)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Galapagos coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `11fa4806e4` · **PR:** [#4751](https://github.com/DenisSergeevitch/whales2human/pull/4751)

## Question
On `S03` Galapagos dates with `>= 3` `a`-vowel and `>= 3` `i`-vowel codas (`autovbycoda`), does mean within-coda ICI differ between `a`-vowel and `i`-vowel codas?

## Results
| Spec | Dates | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 15 | 266 | 0.0120 | [-0.0253, 0.0455] | 0.5371 | 10/15 |
| `G1` | 11 | 210 | 0.0200 | [-0.0080, 0.0460] | 0.1879 | 8/11 |
| `G2` | 15 | 266 | 0.0120 | [-0.0257, 0.0450] | 0.5410 | 10/15 |
| `G3` | 11 | 176 | 0.0156 | [-0.0102, 0.0415] | 0.2865 | 8/11 |
| `G4` | 14 | 223 | 0.0210 | [-0.0092, 0.0502] | 0.2205 | 11/14 |

## Interpretation & Scope
- `S03` (`s03_galapagos_2023.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`) is scored across recording dates with density (`G1`), low-mismatch (`G2`), and structural (`G3`/`G4`) guards with one extra filter in `score.py:85` (`len(icis) >= 2`, i.e., `>= 3` clicks) that was omitted from `plan.md:11` and `:15` (`266` codas, `+0.0120 s`, `p = 0.5371`). Disclosing the inclusive comparison (retaining `S03 codanum 685`, an `i`-labeled row with one positive interval on 15 February) gives `267` codas and `+0.0112 s` (`p = 0.5651`); the `NOT_SUPPORTED` verdict is unchanged.
- No discovery or translation check changed. This is a within-coda spectral/timing measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S03` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure spectral-peak vs. timing structure on new individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.041e-17).
```bash
D=$(mktemp -d)
python3 experiments/s03-vowel-a-vs-i-mean-ici/score.py --self-test
python3 experiments/s03-vowel-a-vs-i-mean-ici/score.py --data-dir "$DATA_DIR" --json-out "$D/s03-vowel-a-vs-i-mean-ici.json"
python3 experiments/s03-vowel-a-vs-i-mean-ici/check.py --data-dir "$DATA_DIR" --json-in "$D/s03-vowel-a-vs-i-mean-ici.json"
```
