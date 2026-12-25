# T-2953 · Opening vs. Closing Gap Relative Variability Across Four Coda Archives (`S02`, `S782M`, `S01`, `S19A`)

- **PR:** [#2953](https://github.com/DenisSergeevitch/whales2human/pull/2953) (`@kviz781`)
- **Stage:** Stage 2 (within-coda motor-timing structure across 3 ocean archives + single-wearer tag control; zero listener claim)
- **Frozen plan:** [`experiments/cross-ocean-coda-opening-vs-closing-var/plan.md`](../../experiments/cross-ocean-coda-opening-vs-closing-var/plan.md) (committed and pushed at `e7a946fd9` before scoring)
- **Verdict:** **`PARTIAL_OR_MIXED`** — within matched `(date, group, coda_type, m)` cells (`n >= 10`, `m >= 4`), the closing gap is significantly *less* variable in relative timing than the opening gap (`v_bar = ln(SD(ln ICI_m) / SD(ln ICI_1)) < 0`) in both the Pacific (`S02`: `-0.2160`, `p_date = 0.0002`, 118 dates) and Eastern Caribbean (`S01`: `-0.1614`, `p_date = 0.0004`, 75 dates), with the same sign but non-significant in the smaller `clean` Mediterranean sample (`S782M`: `-0.1532`, `p_date = 0.2129`, 10 dates) and near zero on single-wearer Dominica tags (`S19A`: `-0.0315`, `p_date = 0.8633`, 13 dates). Crucially, the frozen architecture split (`G3`) shows the asymmetry is **absent in even codas** (`S02 +0.0339`, `p = 0.5359`; `S01 -0.0424`, `p = 0.3969`) and concentrated entirely in **uneven codas** (`S02 -0.4058`, `p = 0.0001`; `S01 -0.2612`, `p = 0.0001`).

## 1. Motivation and Scope

Under uniform multiplicative tempo scaling, the relative variability `SD(ln ICI_k)` is equal across gap positions (`v_c = ln(SD(ln ICI_m) / SD(ln ICI_1)) = 0`). Accumulating pacemaker drift or final-syllable rubato predicts `v_c > 0`, whereas opening-click jitter or asymmetric gap-length scaling in uneven rhythms predicts `v_c != 0`. We tested `v_c` across three ocean archives (`S02`, `S782M` `clean`, `S01`) and a single-wearer tag control (`S19A`).

## 2. Dataset Hygiene and Verification

- **Pinned SHA-256 verified inputs (never committed):** `pacific_coda_data.csv` (`S02`), `med.csv` (`S782M`, strictly `codacontam == 'clean'`), `DominicaCodas.csv` (`S01`, parsing both `DD/MM/YYYY` and `DD-MM-YYYY`), and `S19A.csv` (`S19A`, `Focal in {'1', '1.0'}`, modal tag date via `S01` `codaNUM2018`, excluding **both** copies of any cross-tag duplicate within `(date, m)` at `<= 0.002 s`).
- **Self-test & independent verification:**
  - `score.py --self-test`: equal jitter (`1.0x`) gave `v_bar = +0.0417` (`p_date = 0.2875`); planted `2.0x` closing jitter gave `v_bar = +0.6959` (vs `ln 2 = 0.6931`, `p_date = 0.0001`).
  - Independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verified all 20 dataset × guard counts and `v_bar` values to `max abs diff = 5.551e-17 < 1e-9`.

## 3. Frozen Results (Seed `20261224`)

### Primary (`P1`: `ln(SD(ln ICI_m) / SD(ln ICI_1))`, `m >= 4`, `n >= 10`)

| Dataset | Dates | Cells | Codas | `v_bar` | Pos / Total Dates | `p_date` | 95% Date Bootstrap CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`S02` (Pacific)** | 118 | 331 | 10,117 | **`-0.2160`** | 41 / 118 | **`0.0002`** | `[-0.3250, -0.1120]` |
| **`S782M` (Med `clean`)** | 10 | 17 | 276 | `-0.1532` | 4 / 10 | `0.2129` | `[-0.3690, +0.0381]` |
| **`S01` (Dominica)** | 75 | 140 | 6,259 | **`-0.1614`** | 23 / 75 | **`0.0004`** | `[-0.2425, -0.0801]` |
| `S19A` (Single-wearer) | 13 | 27 | 1,010 | `-0.0315` | 4 / 13 | `0.8633` | `[-0.3612, +0.3311]` |

### Frozen Guards (`G1` `min_ICI > 50 ms`, `G2` `IQR`, `G3` Even vs. Uneven)

| Guard | `S02` `v_bar` (`p_date`, dates) | `S782M` `v_bar` (`p_date`, dates) | `S01` `v_bar` (`p_date`, dates) | `S19A` `v_bar` (`p_date`, dates) |
| --- | --- | --- | --- | --- |
| `G1` (`min_ICI > 50 ms`) | `-0.2334` (`0.0002`, 104 d) | `+0.0613` (`0.6250`, 5 d) | `-0.1439` (`0.0007`, 75 d) | `-0.0454` (`0.7996`, 13 d) |
| `G2` (`IQR` ratio) | `-0.2495` (`0.0002`, 118 d) | `-0.3627` (`0.0586`, 10 d) | `-0.0672` (`0.2221`, 75 d) | `-0.0764` (`0.7256`, 13 d) |
| **`G3` (`even`, ratio `<= 1.5`)** | **`+0.0339`** (`0.5359`, 64 d) | `+0.3033` (`0.5000`, 2 d) | **`-0.0424`** (`0.3969`, 48 d) | `-0.2769` (`0.2500`, 7 d) |
| **`G3` (`uneven`, ratio `> 1.5`)** | **`-0.4058`** (`0.0001`, 70 d) | `-0.2109` (`0.0977`, 9 d) | **`-0.2612`** (`0.0001`, 52 d) | `+0.0024` (`0.9902`, 10 d) |

### Post-Hoc Uneven Split by Closing vs. Opening Gap Length (Added 2026-12-25 After Review)

*Chosen after seeing the frozen results above.* Splitting uneven cells (`G3_uneven`) by whether the median closing gap exceeds the median opening gap (`closing > opening`) or is shorter (`closing < opening`):

| Dataset | Subset | Dates | Cells | Codas | `v_bar` | `p_date` | 95% Date Bootstrap CI |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `S02` | `closing > opening` | 67 | 156 | 3,318 | `-0.4381` | `0.0001` | `[-0.6036, -0.2812]` |
| `S02` | `closing < opening` | 12 | 14 | 300 | `+0.0138` | `0.9453` | `[-0.3553, +0.3932]` |
| `S782M` | `closing > opening` | 9 | 14 | 235 | `-0.2109` | `0.0977` | `[-0.4266, -0.0199]` |
| `S01` | `closing > opening` | 5 | 6 | 82 | `-0.4094` | `0.1875` | `[-0.7538, -0.0133]` |
| `S01` | `closing < opening` | 52 | 70 | 4,071 | `-0.2428` | `0.0003` | `[-0.3494, -0.1359]` |
| `S01` | `1+1+3` only (`closing < opening`) | 48 | 51 | 3,489 | `-0.3048` | `0.0001` | `[-0.4093, -0.1858]` |
| `S19A` | `closing < opening` | 10 | 18 | 808 | `-0.0044` | `0.9727` | `[-0.3661, +0.3728]` |
| `S19A` | `1+1+3` only (`closing < opening`) | 10 | 14 | 746 | `+0.0191` | `0.9668` | `[-0.4229, +0.5576]` |

## 4. Interpretation and Next Evidence Needed

1. **No universal opening-vs-closing asymmetry in even codas:** Across `64` Pacific dates (`6,499` codas) and `48` Dominica dates (`2,106` codas), regular (`even`) codas show near-zero opening-vs-closing relative variability difference (`+0.0339` and `-0.0424`, both `p > 0.39`), arguing against a universal pacemaker-drift or onset-jitter law.
2. **A fixed timing floor fits `S02` but is contradicted by `S01`, leaving the cause open:** In `S02`, `156/170` uneven cells are end-lengthened (`closing > opening`: `-0.4381`, `p = 0.0001`) while front-lengthened cells are near zero (`+0.0138`, `12` dates), consistent with a longer gap having lower relative variability. However, **`S01` contradicts a simple additive timing floor**: `70/76` uneven cells (`4,071/4,153` codas) have a **shorter** closing gap (`closing < opening`), where an additive floor would predict a *positive* log-ratio, yet `S01` is strongly negative (`-0.2428`, `p = 0.0003`; `1+1+3` alone `-0.3048`, `p = 0.0001`, 51 cells). Moreover, single-wearer `S19A` is also dominated by `1+1+3` (`14/19` uneven cells) yet gives near zero (`+0.0191`, `p = 0.9668`, CI `[-0.4229, +0.5576]`), disagreeing with `S01`'s `-0.3048` (though its wide CI spans `-0.30`).
3. **What would settle this:** Independent localized single-caller recordings (`>= 15` dates per class) separating `closing > opening` vs. `closing < opening` uneven coda types to determine why Dominica `1+1+3` shows lower relative closing-gap variability in `S01` but not in `S19A` tag wearers, and to separate gap-length effects from coda-type-specific timing control.
