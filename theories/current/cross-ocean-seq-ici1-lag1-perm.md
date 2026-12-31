# T-4161 · Permutation-referenced lag-1 opening interval (ICI1) persistence across four ocean catalogues (Exploratory)

- **Status:** **Exploratory descriptive pattern across four reused ocean catalogues** (Stage 2; permutation-referenced lag-1 persistence met `p < 0.01` & `U >= 6` with consistent sign in all four catalogues; zero listener or causation claim — adjacent rows can be the same caller)
- **PR:** [#4161](https://github.com/DenisSergeevitch/whales2human/pull/4161)
- **Frozen plan:** [`experiments/cross-ocean-seq-ici1-lag1-perm/plan.md`](../../experiments/cross-ocean-seq-ici1-lag1-perm/plan.md) (committed in `7bd4602f8` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/cross-ocean-seq-ici1-lag1-perm/score.py) · [`check.py`](../../experiments/cross-ocean-seq-ici1-lag1-perm/check.py) (`CHECK_PASS counts_exact=True`)
- **Datasets & earlier looks:** Reuses `S02` (Pacific), `S782M` (Mediterranean `clean`, excluding 33 `T-3340` duplicates), `S01` (Dominica), and `S03` (2023 Galápagos). Earlier looks: W01, W04, T-1852, T-2631, T-3340, T-4080–T-4084, T-4126–T-4130.

## Plain-language summary

Along the catalogue order within each recording date across four ocean catalogues (`S02`, `S782M` clean+deduped, `S01`, `S03`), does opening interval (`ICI1`) show positive lag-1 Spearman persistence above 200 within-date permutations? Excess lag-1 Spearman persistence above 200 within-date permutations: `S02` `0.3416` (`U=226`, `p=0.0001`), `S782M` `0.5250` (`U=80`, `p=0.0001`), `S01` `0.5768` (`U=91`, `p=0.0001`), `S03` `0.2181` (`U=23`, `p=0.0009`). Outcome: **`Exploratory`**.

## Observed results across ocean catalogues

| Catalogue | Dates | Lag-1 pairs | `mean_excess_rho` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`S02`** | 226 | 23772 | `0.3416` | `0.0001` | `208/226` | `[0.3106, 0.3736]` |
| **`S782M`** | 80 | 4660 | `0.5250` | `0.0001` | `80/80` | `[0.4748, 0.5725]` |
| **`S01`** | 91 | 8583 | `0.5768` | `0.0001` | `91/91` | `[0.5361, 0.6151]` |
| **`S03`** | 23 | 662 | `0.2181` | `0.0009` | `19/23` | `[0.1212, 0.3109]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Bout-level coda-type clustering (e.g., consecutive `1+1+3` codas).
- **Next decisive test:** Test lag-1 opening-interval persistence within fixed coda types and across distinct callers on new deployments.



**Interval range, ordering fallback, complete-date, and `S01` one-copy sensitivities:** Both `score.py` and `check.py` read all recorded intervals (`ICI1`–`ICI30`) and normalize `/` and `-` date separators in `S01` (`91` calendar dates, `8583` pairs, `S01 = 0.5768`, `p = 0.0001`). In `S02`, nonnumeric `coda_number` entries (e.g., `WatGal001`) fall back to file order, and the year-only date key `1992` groups `36` rows; restricting `S02` to complete dates gives `225` dates and `0.3393` (`p = 0.0001`). Keeping one copy per linked `S01` call in `tools/coda-pairs.csv` (`445` later-listed duplicate rows dropped) yields `S01 = 0.5778` across `8138` pairs (`91` dates, `p = 0.0001`). Because catalogue IDs and file order do not independently verify acoustic onset sequence, all findings are strictly bounded to catalogue adjacency.

## Pacific exact-type follow-up

[#5271](https://github.com/DenisSergeevitch/whales2human/pull/5271) by @SeiOkami with Codex used held survey blocks and 1,912 shared target rows to compare a template given the coda type with pooled and clan-specific neighbor corrections. The clan gain over pooled was +0.00284 in catalogue order and +0.00453 using linked seconds. Four blocks and one sufficiently covered clan left the comparison inconclusive. Type and clan can use acoustic information from the evaluation catalogue. A new comparison needs clock-checked, source-separated recordings from several independently assigned clans. [Evidence and replay](../../experiments/recheck-pacific-opening-gap-order/README.md).

## Reproduction

```bash
python3 -I experiments/cross-ocean-seq-ici1-lag1-perm/score.py --self-test
python3 -I experiments/cross-ocean-seq-ici1-lag1-perm/score.py --data-dir "$D" --json-out "$D/t4161.json"
python3 -I experiments/cross-ocean-seq-ici1-lag1-perm/check.py --data-dir "$D" --score-json "$D/t4161.json"
```
