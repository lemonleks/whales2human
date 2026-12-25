# T-2957 · Linear Ramp vs. Curved Contour Variance Share in Within-Coda Timing Residuals (`S02`, `S782M`, `S01`, `S19A`)

- **PR:** [#2957](https://github.com/DenisSergeevitch/whales2human/pull/2957) (`@kviz781`)
- **Stage:** Stage 2 (within-coda motor-timing contour decomposition across 3 ocean archives + single-wearer tag control; zero listener claim)
- **Frozen plan:** [`experiments/cross-ocean-coda-linear-vs-curved-contour/plan.md`](../../experiments/cross-ocean-coda-linear-vs-curved-contour/plan.md) (committed and pushed at `e835aea07` before scoring)
- **Verdict:** **`LINEAR_RAMP_DOMINANT`** — after removing each `(date, group, coda_type, m)` cell's rhythm template and each coda's global multiplicative tempo, individual sperm whale codas show `+0.078` to `+0.107` excess variance share (above the equal-variance permutation baseline `1/(m-1)`) on the monotonic linear basis across all `3/3` ocean archives (`S02 +0.0948`, `p = 0.0001`; `S782M` `clean` `+0.1069`, `p = 0.0098`; `S01 +0.0782`, `p = 0.0001`) and the overlapping single-wearer Dominica tag subset (`S19A +0.0834`, `p = 0.0244`), whereas the orthogonal **quadratic contour** (`G2_quad`) shows **no positive excess** and a **deficit in `S01`** (`-0.0254`, `p = 0.0154`). Post hoc review checks narrow the mechanism: in uneven 5-click `S01`/`S19A` codas (`1+1+3`), a two-block step `(-1, -1, +1, +1)/2` beats the linear ramp (`+0.145` vs. `+0.094`), and between-neighbor differences erase the uneven ramp (`+0.012`), leaving even codas as the clearest support for a single-coda linear tilt.

## 1. Motivation and Scope

Open PR [#2955](https://github.com/DenisSergeevitch/whales2human/pull/2955) (still open) showed universally positive adjacent-gap residual correlation inside single codas across three oceans and single-wearer tags. Here we decompose double-centered within-coda log-gap residuals `R_{i,k}` onto the exact orthonormal **linear ramp** (`u_k`) and **quadratic arch/U-curve** (`v_k`) basis vectors in the `(m-1)`-dimensional zero-sum subspace, comparing each variance share against its exact permutation expectation `1 / (m - 1)`.

## 2. Dataset Hygiene and Verification

- **Pinned SHA-256 verified inputs (never committed; all four tables were previously used in earlier studies):** `pacific_coda_data.csv` (`S02`), `med.csv` (`S782M`, strictly `codacontam == 'clean'`), `DominicaCodas.csv` (`S01`, parsing both `DD/MM/YYYY` and `DD-MM-YYYY`), and `S19A.csv` (`S19A`, `Focal in {'1', '1.0'}`, modal tag date via `S01` `codaNUM2018`, excluding **both** copies of cross-tag duplicates within `(date, m)` at `<= 0.002 s`). Note that `998` of the `1,010` scored `S19A` codas are also among the scored `S01` codas, so `S19A` is an overlapping single-wearer subset rather than an independent fourth archive (`16,652` codas across the three ocean archives `S02` + `S782M` + `S01`).
- **Self-test & independent verification:**
  - `score.py --self-test`: exchangeable null gave `lin = +0.0002` (`p = 0.9859`), `quad = +0.0005` (`p = 0.9574`); planted linear ramp gave `lin = +0.3884` (`p = 0.0001`); planted quadratic arch gave `quad = +0.3711` (`p = 0.0001`).
  - Independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verified all 24 dataset × metric counts and means to `max abs diff = 5.690e-16 < 1e-9`.

## 3. Frozen Results (Seed `20261224`)

### Primary (`P1_lin`: `R^2_lin - 1/(m-1)`, `m >= 4`, `n >= 10`) vs. Orthogonal Quadratic (`G2_quad`: `R^2_quad - 1/(m-1)`)

| Dataset | Dates | Cells | Codas | **`P1_lin`** (pos dates, `p_date`, 95% CI) | **`G2_quad`** (pos dates, `p_date`, 95% CI) |
| --- | ---: | ---: | ---: | --- | --- |
| **`S02` (Pacific)** | 118 | 331 | 10,117 | **`+0.0948`** (98/118, `0.0001`, `[+0.0781, +0.1118]`) | `-0.0095` (54/118, `0.1340`, `[-0.0210, +0.0034]`) |
| **`S782M` (Med `clean`)** | 10 | 17 | 276 | **`+0.1069`** (9/10, `0.0098`, `[+0.0544, +0.1580]`) | `+0.0122` (5/10, `0.5332`, `[-0.0225, +0.0488]`) |
| **`S01` (Dominica)** | 75 | 140 | 6,259 | **`+0.0782`** (59/75, `0.0001`, `[+0.0560, +0.1008]`) | `-0.0254` (28/75, `0.0154`, `[-0.0458, -0.0056]`) |
| **`S19A` (Single-wearer)** | 13 | 27 | 1,010 | **`+0.0834`** (11/13, `0.0244`, `[+0.0166, +0.1480]`) | `+0.0100` (7/13, `0.7593`, `[-0.0483, +0.0750]`) |

### Linear-Ramp Guards (`G1` `>50 ms`, `G3` Even vs. Uneven, `G4` `m >= 5`)

| Guard | `S02` (`p_date`, dates) | `S782M` (`p_date`, dates) | `S01` (`p_date`, dates) | `S19A` (`p_date`, dates) |
| --- | --- | --- | --- | --- |
| **`G1` (`min_ICI > 50 ms`)** | **`+0.0930`** (`0.0001`, 104 d) | `+0.0902` (`0.2500`, 5 d) | **`+0.0729`** (`0.0001`, 75 d) | **`+0.0842`** (`0.0247`, 13 d) |
| **`G3` (`even`, ratio `<= 1.5`)** | **`+0.1096`** (`0.0001`, 64 d) | `+0.0796` (`1.0000`, 2 d) | **`+0.0761`** (`0.0001`, 48 d) | **`+0.1070`** (`0.0156`, 7 d) |
| **`G3` (`uneven`, ratio `> 1.5`)** | **`+0.0913`** (`0.0001`, 70 d) | **`+0.1027`** (`0.0234`, 9 d) | **`+0.0913`** (`0.0001`, 52 d) | `+0.0662` (`0.0820`, 10 d) |
| **`G4` (`m >= 5`, `>= 6` clicks)** | **`+0.1067`** (`0.0001`, 91 d) | `+0.1591` (`0.1250`, 4 d) | **`+0.0897`** (`0.0225`, 11 d) | `+0.0870` (`1.0000`, 1 d) |

### Post-Hoc Rival Checks (Added 2026-12-25 After Review by `@DenisSergeevitch` and `@solucas1`)

*Chosen after seeing the frozen results above (5-click / 4-gap cells):*

1. **Two-block step rival `(-1, -1, +1, +1)/2` vs. linear ramp:**
   - In uneven `S01` codas (mostly `1+1+3`), the step carries `+0.145` excess vs. `+0.094` for the linear ramp (step minus ramp `+0.051`, 95% CI `[+0.032, +0.069]`); similarly in uneven `S19A` (`+0.142` vs. `+0.066`, diff `+0.077`).
   - In **even** codas, the linear ramp beats the step (`S01`: `+0.080` vs. `+0.045`, diff `-0.035`; `S02`: `+0.090` vs. `+0.048`, diff `-0.042`).
2. **Between-neighbor differences (testing whether the tilt is drawn anew in each coda vs. shared across neighboring codas):**
   - `S01` even stays `+0.058` (`[+0.033, +0.082]`) and `S19A` even stays `+0.121` (`[+0.042, +0.208]`).
   - `S01` uneven drops to `+0.012` (`[-0.014, +0.038]`, `p = 0.39`) and `S19A` uneven to `-0.035`; `S02` drops roughly by half (`+0.034` even, `+0.044` uneven).
3. **Unequal-variance baseline limit:** `1 / (m - 1)` is the exact noise floor only when all gap positions share equal variance. Independent gap noise with each gap's empirical variance yields ~`+0.01` to `+0.05` excess on the linear basis; the observed linear excess remains above that floor in all archives, but the true excess over independent-gap noise is smaller than the raw `val_bar` printed above.

## 4. Interpretation and Limits

1. **Linear projection exceeds `1/(m-1)` across all three oceans, with key caveats (zero listener claim):** Across `16,652` codas in three ocean archives (`S02`, `S782M` `clean`, `S01`) and the overlapping `S19A` subset (`998/1,010` codas in `S01`), the linear basis carries `+0.078` to `+0.107` excess above `1/(m-1)` (and stays above the `+0.01` to `+0.05` unequal-variance independent-noise baseline), while `G2_quad` shows **no positive excess** and a statistically significant **deficit in `S01`** (`-0.0254`, `p = 0.0154`, CI `[-0.0458, -0.0056]`). Note that `S782M` does not reach significance under `G1` (`>50 ms`, 5 d, `p = 0.2500`) or `G4` (`m >= 5`, 4 d, `p = 0.1250`).
2. **Narrowed motor-production reading:** The shape and time-scale differ between even and uneven codas. In uneven Dominica `1+1+3` codas, the signal is better described by a two-block step (long-vs-short ratio shared across neighboring codas) than a continuous single-coda linear ramp. For a coda-by-coda linear tilt degree of freedom, **even codas** (especially `S01` and `S19A` even) provide the clearest support.
3. **Next evidence needed:** Test on raw-waveform single-caller deployments (separating even from uneven architectures) whether single-coda linear tilts in even codas track instantaneous dive/pitch/air-sac pressure changes during vocalization.
